"""Lokale Ablage für bestätigte Varianten bis zum Prolog."""

import json
import sqlite3
from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from hashlib import sha256
from pathlib import Path
from typing import Annotated, Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from server import journal

Role = Literal["jona", "hannah", "custom"]
Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
VariantId = Annotated[str, Field(pattern=r"^[0-9a-f]{32}$")]
RequestId = Annotated[str, Field(min_length=1, max_length=128)]


class Character(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, strict=True, frozen=True)

    role: Role
    name: str = Field(max_length=80)
    age: int
    occupation: str = Field(max_length=120)
    background: str = Field(default="", max_length=1000)
    status: Literal["fixed", "open", "expand"]
    profile: Literal["youth", "adult"]
    limits: str = Field(default="", max_length=1000)
    traits: str = Field(default="", max_length=1000)
    skills: str = Field(default="", max_length=1000)
    relationships: str = Field(default="", max_length=1000)
    address: str = Field(default="", max_length=80)
    romance: bool = False


class Variant(BaseModel):
    id: str
    title: str
    character: Character
    opening: str


class PublicCharacter(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    id: Literal["jona", "hannah"]
    name: str
    age: int
    occupation: str
    facts: list[str]


class WorkSnapshot(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    version: Literal[1]
    title: str = Field(min_length=1)
    setting: str
    preview: str
    characters: list[PublicCharacter]
    openings: dict[Role, Annotated[str, Field(min_length=1)]]


class Seed(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    version: Literal[1]
    id: VariantId
    request_id: RequestId
    work_digest: Digest
    character: Character
    opening: str
    diff: list[object] = Field(max_length=0)


class LibraryError(Exception):
    """Die Ablage ist vorübergehend unzugänglich oder beschädigt."""


class StartConflict(Exception):
    """Der Startauftrag ist bereits einem anderen Entwurf zugeordnet."""


class UnknownVariant(Exception):
    """Die angeforderte Regalvariante fehlt."""


def encode(model: BaseModel) -> str:
    return json.dumps(model.model_dump(), ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def checksum(payload: str) -> str:
    return sha256(payload.encode("utf-8")).hexdigest()


_SELECT = """
    SELECT variants.request_id, variants.id, variants.work_digest, variants.seed, variants.digest, works.snapshot
    FROM variants LEFT JOIN works ON works.digest = variants.work_digest
"""


class Library:
    def __init__(self, path: Path, work: WorkSnapshot):
        self.path = path
        self.snapshot = encode(work)
        self.work_digest = checksum(self.snapshot)
        self.work = work

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with closing(sqlite3.connect(self.path, timeout=5)) as db, db:
                db.row_factory = sqlite3.Row
                db.execute("PRAGMA foreign_keys = ON")
                # Der Schreibzugriff wird vor der Idempotenzprüfung reserviert.
                db.execute("BEGIN IMMEDIATE")
                version = db.execute("PRAGMA user_version").fetchone()[0]
                if version == 0 and not db.execute("SELECT 1 FROM sqlite_schema LIMIT 1").fetchone():
                    db.execute("CREATE TABLE works (digest TEXT NOT NULL PRIMARY KEY, snapshot TEXT NOT NULL)")
                    db.execute("""
                        CREATE TABLE variants (
                            request_id TEXT NOT NULL PRIMARY KEY,
                            id TEXT NOT NULL UNIQUE,
                            work_digest TEXT NOT NULL REFERENCES works(digest),
                            seed TEXT NOT NULL,
                            digest TEXT NOT NULL
                        )
                    """)
                    db.execute("PRAGMA user_version = 1")
                elif version != 1:
                    raise LibraryError
                yield db
        except (OSError, sqlite3.Error, ValueError) as error:
            raise LibraryError from error

    def start(
        self, request_id: str, character: Character, validate: Callable[[], None],
        created: Callable[[sqlite3.Connection, Variant], None] | None = None,
    ) -> Variant:
        with self.transaction() as db:
            previous = db.execute(_SELECT + " WHERE request_id = ?", (request_id,)).fetchone()
            if previous is not None:
                variant = self.restore(previous)
                if variant.character != character:
                    raise StartConflict
                return variant

            validate()
            self.load_variants(db)
            db.execute(
                "INSERT INTO works (digest, snapshot) VALUES (?, ?) ON CONFLICT(digest) DO NOTHING",
                (self.work_digest, self.snapshot),
            )
            seed = Seed(
                version=1, id=uuid4().hex, request_id=request_id, work_digest=self.work_digest,
                character=character, opening=self.work.openings[character.role], diff=[],
            )
            payload = encode(seed)
            db.execute(
                "INSERT INTO variants (request_id, id, work_digest, seed, digest) VALUES (?, ?, ?, ?, ?)",
                (request_id, seed.id, self.work_digest, payload, checksum(payload)),
            )
            saved = db.execute(_SELECT + " WHERE request_id = ?", (request_id,)).fetchone()
            variant = self.restore(saved)
            # Nur beim erstmaligen Anlegen, in derselben Transaktion.
            if created:
                created(db, variant)
            return variant

    def variants(self) -> list[Variant]:
        with self.transaction() as db:
            return self.load_variants(db)

    def load_variants(self, db: sqlite3.Connection) -> list[Variant]:
        return [self.restore(row) for row in db.execute(_SELECT + " ORDER BY variants.rowid")]

    def load_journal(self, variant_id: str) -> dict | None:
        with self.transaction() as db:
            return self._variant_journal(db, variant_id)[2]

    def play_snapshot(self, db: sqlite3.Connection, variant_id: str) -> tuple[Variant, str, dict, dict | None]:
        row = db.execute(_SELECT + " WHERE variants.id = ?", (variant_id,)).fetchone()
        if row is None:
            raise UnknownVariant
        variant = self.restore(row)
        run_id, origin, current = self._variant_journal(db, variant_id)
        return variant, run_id, origin, current

    def append_journal(
        self, variant_id: str, expected_head: str | None, request_id: str, event: dict, *,
        initial: dict | None = None,
    ) -> dict:
        with self.transaction() as db:
            run_id, origin, current = self._variant_journal(db, variant_id)
            if current is None:
                if expected_head is not None:
                    raise journal.Conflict("Für die Variante ist noch kein Lauf bestätigt.")
                if initial is None:
                    raise journal.JournalError("Der erste Schritt braucht einen bestätigten Anfangszustand.")
                expected_head = journal.create(db, run_id, origin, initial)["head"]
            elif expected_head is None:
                if not current["steps"] or current["steps"][0]["request_id"] != request_id:
                    raise journal.Conflict("Für die Variante ist bereits ein Lauf bestätigt.")
                if initial is None or json.dumps(initial, sort_keys=True) != json.dumps(current["initial"], sort_keys=True):
                    raise journal.Conflict("Der Startauftrag hat einen abweichenden Anfangszustand.")
                expected_head = current["steps"][0]["previous"]
            elif initial is not None:
                raise journal.Conflict("Der Anfangszustand der Variante ist bereits bestätigt.")
            return journal.append(db, run_id, expected_head, request_id, event)

    def _variant_journal(self, db: sqlite3.Connection, variant_id: str) -> tuple[str, dict, dict | None]:
        row = db.execute(_SELECT + " WHERE variants.id = ?", (variant_id,)).fetchone()
        self.restore(row)
        origin = {
            "seed": variant_id,
            "edition": 1,
            "checksum": row["digest"],
            "work_digest": row["work_digest"],
            "save": 1,
            "schema": 1,
            "rules": 1,
        }
        run_id = f"j1-variant:{variant_id}"
        if run_id not in journal.ids(db):
            return run_id, origin, None
        current = journal.load(db, run_id)
        if current["origin"] != origin or not current["steps"]:
            raise journal.JournalError("Der bestätigte Lauf passt nicht zum aufbewahrten Seed.")
        return run_id, origin, current

    @staticmethod
    def restore(row: sqlite3.Row | None) -> Variant:
        if row is None:
            raise LibraryError
        snapshot, payload = row["snapshot"], row["seed"]
        if not isinstance(snapshot, str) or not isinstance(payload, str):
            raise LibraryError
        if checksum(snapshot) != row["work_digest"] or checksum(payload) != row["digest"]:
            raise LibraryError

        work = WorkSnapshot.model_validate_json(snapshot)
        seed = Seed.model_validate_json(payload)
        if (
            encode(work) != snapshot or encode(seed) != payload
            or seed.id != row["id"] or seed.request_id != row["request_id"]
            or seed.work_digest != row["work_digest"]
            or work.openings.get(seed.character.role) != seed.opening
        ):
            raise LibraryError
        return Variant(id=seed.id, title=work.title, character=seed.character, opening=seed.opening)
