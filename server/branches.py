"""Versionierte Belege für isolierte Testzweige der J1-Chatprobe."""

import json
from dataclasses import asdict, dataclass
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, ConfigDict

from server import journal
from server.library import Digest, Library, LibraryError, RequestId, VariantId, checksum

Perspective = Literal["jona", "hannah"]
PREFIX = "j1-test:"
SOURCE_VERSION = "J1-Chatprobe-2026-12-16-v1"


@dataclass(frozen=True)
class Evidence:
    id: str
    time: str
    place: str
    label: str
    jona: str
    hannah: str = ""


EVIDENCE = (
    Evidence("C1", "6:42 Uhr", "Wohnung", "Nachricht zur Probe",
             "In der Wohnung erhältst du Hannahs Nachricht zu „Anker in der Zeit“ "
             "und zum schwarzen Kabel. Die Wiener Erinnerung ist ungelesen.",
             "Du schreibst Jona zu „Anker in der Zeit“ und zum schwarzen Kabel."),
    Evidence("C2", "gegen 7 Uhr", "Krämergasse", "Weg durch die Gasse",
             "Auf dem Weg über die Bäckerei hörst du die vertraute Wendung von „Von guten Mächten“. "
             "In der Buchhandlung brennt Licht. Emil zeigt dir einen Plan ohne die Krämergasse."),
    Evidence("C3", "bis 7:08 Uhr", "Vor der Buchhandlung", "Gespräch vor dem Laden",
             "Emil sagt auf deine Nachfrage, dass Lotte seit Sonntag vermisst wird. "
             "Frau Hesse berichtet von Licht, Musik und dem Abtransport des Flügels."),
    Evidence("C4", "ab 7:09 Uhr", "Buchhandlung", "Geschäftsbuch und Foto",
             "Du begleitest Emil in den Laden und siehst das Geschäftsbuch und ein mit 1908 beschriftetes Foto. "
             "Du sprichst Elisabeth auf die Beerdigung an. Emil erkennt Lotte auf dem Foto."),
    Evidence("C5", "bis 7:17 Uhr", "Buchhandlung", "Bitte um Prüfung des Flügels",
             "Elisabeth bittet dich auf Nachfrage, den Flügel zu prüfen. Du zeigst Hannahs Notenfoto. "
             "Elisabeth erzählt von Margaretes Verschwinden und nennt Walter Reimers als letzten Zeugen."),
    Evidence("C6a", "im Telefonat bis 7:21 Uhr", "Buchhandlung", "Anruf und Widmung",
             "Du rufst Hannah an. Sie liest dir die Widmung vor und erzählt von Walters Warnung.",
             "Jona ruft aus der Krämergasse an. Du liest ihm die Widmung vor und erzählst von Walters Warnung."),
    Evidence("C6b", "7:21 Uhr", "Buchhandlung", "Hannahs Frage",
             "Hannah fragt dich am Telefon, was los ist.",
             "Du fragst Jona am Telefon, was los ist."),
    Evidence("C6c", "7:21 Uhr · unmittelbar nach C6b", "Buchhandlung", "Elisabeths Bitte",
             "Elisabeth bittet dich leise um das Telefon. Du hältst es noch in der Hand. "
             "Bis zum Termin bleiben neun Minuten. Der Weg dauert ungefähr zehn."),
)
INITIAL_RECAP = {
    "jona": (
        "Um 7:30 Uhr hast du einen Termin in der Musikschule am Wall. "
        "Bis Freitag kannst du der Wiener Klaviermanufaktur antworten."
    ),
    "hannah": "",
}
TITLES = (
    "Wer ist zurückgekommen?", "Wer spielt den letzten Ton?", "Welches Jahr steht vor der Tür?",
    "Wer quittiert die Rückgabe?", "Was kann bleiben?", "An welche Adresse schreiben wir?",
)
EPISODES = [
    {"id": f"E{index}", "title": title, "available": index == 1, "reason": (
        None if index == 1 else "Hier liegt nur ein Autorenplan vor. Belegte Chronik und bestätigte Entscheidungen fehlen."
    )}
    for index, title in enumerate(TITLES, start=1)
]
CUTS = {
    f"{evidence.id}-{side}": {
        "id": f"{evidence.id}-{side}",
        "label": f"{preposition} {evidence.id} · {evidence.label} · {evidence.time}",
        "time": evidence.time,
        "count": index + offset,
    }
    for index, evidence in enumerate(EVIDENCE)
    for side, preposition, offset in (("before", "Vor", 0), ("after", "Nach", 1))
}

# Das Journal verlangt eine technische Minute. Ungefähre Angaben werden nicht
# umgerechnet. Bis zum nächsten exakten Beleg bleibt der letzte Anker stehen.
CLOCK_ANCHORS = {1: 6 * 60 + 42, 7: 7 * 60 + 21}
CLOCK_NOTE = "Technische Testannahme: Das Journal zählt ab dem letzten exakt belegten Zeitanker. Maßgeblich sind Belegreihenfolge und Zeitangaben am Schnitt."
SOURCE_DIGEST = checksum(json.dumps({
    "evidence": [asdict(item) for item in EVIDENCE],
    "initial_recap": INITIAL_RECAP,
    "cuts": CUTS,
    "clock_anchors": CLOCK_ANCHORS,
}, ensure_ascii=False, sort_keys=True))


class BranchStart(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cut: str
    perspective: Perspective


class BranchAdvance(BaseModel):
    model_config = ConfigDict(extra="forbid")
    head: Digest
    request_id: RequestId


def _state(count: int) -> dict:
    state = {
        "minute": 0,
        "belege": [],
        "gespraech": None,
        "offene_bitten": [],
        "empfang_elisabeth": None,
        "termin": "keine Änderung belegt",
    }
    for index, evidence in enumerate(EVIDENCE[:count], start=1):
        state["minute"] = CLOCK_ANCHORS.get(index, state["minute"])
        state["belege"].append(evidence.id)
        if evidence.id == "C6a":
            state["gespraech"] = "Telefonat Jona und Hannah"
        if evidence.id == "C6b":
            state["offene_bitten"].append("Hannah fragt Jona nach der Lage.")
        if evidence.id == "C6c":
            state["offene_bitten"].append("Elisabeth bittet Jona um das Telefon.")
            state["empfang_elisabeth"] = "Jona gehört, Hannah ungeklärt"
    return state


def _event(index: int, first_index: int) -> dict:
    item = EVIDENCE[index]
    before, after = _state(index), _state(index + 1)
    return {
        "id": item.id,
        "place": item.place,
        "minute": after["minute"],
        "causes": ["seed" if index == first_index else EVIDENCE[index - 1].id],
        "changes": [
            {"key": key, "before": value, "after": after[key]}
            for key, value in before.items() if key != "minute" and value != after[key]
        ],
    }


def _origin(cut: str, perspective: Perspective) -> dict:
    return {
        "kind": "author-test",
        "source": SOURCE_VERSION,
        "plan": "J1 · Das Haus · Staffel I",
        "source_digest": SOURCE_DIGEST,
        "clock_note": CLOCK_NOTE,
        "cut": cut,
        "perspective": perspective,
    }


def _without_count(cut: str) -> dict:
    return {key: value for key, value in CUTS[cut].items() if key != "count"}


def _branch(branch_id: str, result: dict, *, summary: bool = False) -> dict:
    cut, perspective = result["origin"].get("cut"), result["origin"].get("perspective")
    if cut not in CUTS or perspective not in INITIAL_RECAP or result["origin"] != _origin(cut, perspective):
        raise LibraryError("Die belegte Fassung dieses Testzweigs fehlt.")
    first_index = CUTS[cut]["count"]
    count = first_index + len(result["steps"])
    if (
        count > len(EVIDENCE)
        or result["initial"] != _state(first_index)
        or result["state"] != _state(count)
        or any(step["event"] != _event(index, first_index)
               for index, step in enumerate(result["steps"], start=first_index))
    ):
        raise LibraryError("Der Testzweig entspricht nicht der belegten Chronik.")

    position = cut if count == first_index else f"{EVIDENCE[count - 1].id}-after"
    shown_position = _without_count(position)
    evidence_id, side = position.split("-")
    shown_evidence = next(item for item in EVIDENCE if item.id == evidence_id)
    if side == "before" or not getattr(shown_evidence, perspective):
        preposition = "Vor" if side == "before" else "Nach"
        shown_position["label"] = f"{preposition} {shown_evidence.id} · {shown_evidence.time}"
    branch = {
        "id": branch_id, "cut": cut, "perspective": perspective, "head": result["head"],
        "position": shown_position,
    }
    if summary:
        return branch

    recap = []
    if INITIAL_RECAP[perspective]:
        recap.append({"text": INITIAL_RECAP[perspective], "source": "docs/jona-spieltest.md · bestätigter Bogen und Chronik"})
    for item in EVIDENCE[:count]:
        text = getattr(item, perspective)
        if text:
            recap.append({"text": text, "source": f"docs/jona-datenmodell.md · {item.id} / docs/jona-spieltest.md · Chronik"})
    next_item = EVIDENCE[count] if count < len(EVIDENCE) else None
    branch.update({
        "next": {"id": next_item.id, "label": f"Beleg {next_item.id}", "time": next_item.time} if next_item else None,
        "recap": recap,
        "source_version": SOURCE_VERSION,
        "clock_note": CLOCK_NOTE,
    })
    return branch


def author_branches(library: Library, require_preview) -> APIRouter:
    router = APIRouter(prefix="/api/author", dependencies=[Depends(require_preview)])

    def read_run(db, run_id):
        try:
            return journal.load(db, run_id)
        except journal.JournalError as error:
            raise LibraryError from error

    def load(db, branch_id):
        run_id = PREFIX + branch_id
        if run_id not in journal.ids(db):
            raise HTTPException(404, "Dieser Testzweig fehlt.")
        return read_run(db, run_id)

    def start(db, cut, perspective):
        branch_id = uuid4().hex
        result = journal.create(db, PREFIX + branch_id, _origin(cut, perspective), _state(CUTS[cut]["count"]))
        return _branch(branch_id, result)

    @router.get("/cuts")
    def list_cuts():
        with library.transaction() as db:
            branches = []
            for run_id in journal.ids(db):
                if run_id.startswith(PREFIX):
                    branch_id = run_id.removeprefix(PREFIX)
                    branches.append(_branch(branch_id, read_run(db, run_id), summary=True))
        return {
            "episodes": EPISODES,
            "cuts": [_without_count(cut) for cut in CUTS],
            "perspectives": [{"id": "jona", "label": "Jona"}, {"id": "hannah", "label": "Hannah"}],
            "branches": branches,
        }

    @router.post("/branches")
    def create_branch(body: BranchStart):
        if body.cut not in CUTS:
            raise HTTPException(422, "Wähle einen belegten Schnitt aus Episode E1.")
        with library.transaction() as db:
            return start(db, body.cut, body.perspective)

    @router.get("/branches/{branch_id}")
    def load_branch(branch_id: VariantId):
        with library.transaction() as db:
            return _branch(branch_id, load(db, branch_id))

    @router.post("/branches/{branch_id}/advance")
    def advance_branch(branch_id: VariantId, body: BranchAdvance):
        with library.transaction() as db:
            result = load(db, branch_id)
            branch = _branch(branch_id, result)
            steps = result["steps"]
            first_index = CUTS[branch["cut"]]["count"]
            prior = next((step for step in steps if step["request_id"] == body.request_id), None)
            if prior is not None:
                if body.head != prior["previous"]:
                    raise HTTPException(409, "Dieser Auftrag gehört zu einem anderen Ausgangsstand.")
                event_index = first_index + prior["sequence"] - 1
            else:
                if body.head != result["head"]:
                    raise HTTPException(409, "Der Testzweig wurde inzwischen fortgesetzt.")
                event_index = first_index + len(steps)
            if event_index == len(EVIDENCE):
                raise HTTPException(409, "Die belegte Chatprobe endet hier.")
            try:
                saved = journal.append(db, PREFIX + branch_id, body.head, body.request_id, _event(event_index, first_index))
            except journal.Conflict as error:
                raise HTTPException(409, str(error)) from error
            except journal.JournalError as error:
                raise LibraryError from error
            return _branch(branch_id, saved)

    @router.post("/branches/{branch_id}/restart")
    def restart_branch(branch_id: VariantId):
        with library.transaction() as db:
            branch = _branch(branch_id, load(db, branch_id))
            return start(db, branch["cut"], branch["perspective"])

    @router.delete("/branches/{branch_id}", status_code=204)
    def discard_branch(branch_id: VariantId):
        with library.transaction() as db:
            if PREFIX + branch_id not in journal.ids(db):
                raise HTTPException(404, "Dieser Testzweig fehlt.")
            journal.discard(db, PREFIX + branch_id)
        return Response(status_code=204, headers={"Cache-Control": "no-store"})

    return router
