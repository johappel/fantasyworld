"""Lokale Bibliothek und freies Spiel für eine Einzelperson."""

import json
import os
from pathlib import Path
from secrets import compare_digest

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from server.branches import author_branches
from server import journal, openrouter, story
from server.library import Character, Library, LibraryError, RequestId, StartConflict, UnknownVariant, Variant, WorkSnapshot
from server.play import ModelUnavailable, play_router

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
DOCS = ROOT / "docs"

# Feste Liste der Autorendokumente. Anfragen können keine Pfade vorgeben.
AUTHOR_DOCUMENTS = (
    ("jona-autorenplan", "Autorenplan · Welt und Auflösungen"),
    ("jona-staffel", "Staffel I · Episoden E1 bis E6"),
    ("jona-figuren", "Figurenbuch"),
    ("jona-spieltest", "Spieltest · Chronik und Rückblick"),
    ("jona-datenmodell", "Datenmodell und Schnitte"),
)

WORK = {
    "title": "Die vergessenen Wege",
    "setting": "Niedersachsen · November 2026",
    "preview": (
        "Dienstagmorgen in der Krämergasse. Gegenüber der Bäckerei brennt zum ersten "
        "Mal seit Elisabeth Winters Beerdigung wieder Licht in ihrer Buchhandlung. "
        "Vor der Tür steht ein Junge mit einem Stadtplan. Warum fehlt ausgerechnet "
        "die Straße, in der er steht?"
    ),
}

# Nur öffentliche Angaben. Persönliche Erinnerungen stehen erst im jeweiligen Einstieg.
CAST = {
    "jona": {
        "id": "jona", "name": "Jona Bergmann", "age": 34,
        "occupation": "Klavierstimmer und Klavierbauer",
        "facts": ["Seit acht Jahren selbstständig", "Spielt Klavier und Keyboard in der Kirchenband"],
    },
    "hannah": {
        "id": "hannah", "name": "Hannah Reimers", "age": 32,
        "occupation": "Musiklehrerin und Bandleiterin",
        "facts": ["Leitet die Kirchenband", "Kennt Jona vom gemeinsamen Musizieren"],
    },
}

# Vorbereitete Lesetexte für die Startvorschau, keine Reaktion auf Spielereingaben.
OPENINGS = {
    "jona": (
        "Dienstag, 6:42 Uhr. In deiner Küche über der Fahrradwerkstatt vibriert "
        "das Handy. Hannah schreibt wegen „Anker in der Zeit“. Und ob du das schwarze "
        "Kabel noch hast.\n\nUm halb acht musst du in der Musikschule am Wall sein. "
        "Bis Freitag hast du Zeit, der Klaviermanufaktur in Wien zu antworten. "
        "Von dem Angebot hast du noch niemandem erzählt."
    ),
    "hannah": (
        "Dienstagmorgen. Zwischen den Stimmen für die nächste Bandprobe liegt ein "
        "Blatt mit einer handgeschriebenen Widmung. Die Noten hast du vor dir, "
        "Walters Warnung noch im Ohr. Warum er dich gewarnt hat, weißt du bis heute "
        "nicht.\n\nMorgen ist Probe. Seit fünf Jahren spielt Jona in deiner Band "
        "Klavier und Keyboard. Ob du das Stück mit ihm einstudierst, ist noch offen."
    ),
    "custom": (
        "Dienstagmorgen, kurz vor sieben. In der Krämergasse riecht es nach warmem "
        "Brot. Hinter der Scheibe der Bäckerei dreht sich ein Schlüssel im Schloss."
        "\n\nGegenüber, vor der beleuchteten Buchhandlung, hält ein Junge einen "
        "Stadtplan mit beiden Händen fest. Er schaut zum Straßenschild hinauf und "
        "dann zu dir. „Kannst du mir mal zeigen, wo wir sind?“"
    ),
}


class Draft(Character):
    request_id: RequestId


def check(draft: Draft, cast: dict):
    errors = []
    if not draft.name or not draft.occupation:
        errors.append("Bitte gib einen Namen und einen Beruf oder Alltag an.")
    if not 1 <= draft.age <= 120:
        errors.append("Das Alter muss zwischen 1 und 120 Jahren liegen.")
    if draft.status == "open" and draft.background:
        errors.append("Entferne die Vorgeschichte oder ändere ihren Status.")
    if draft.status == "fixed" and not draft.background:
        errors.append("Trage die festgelegte Vorgeschichte ein oder lass sie offen.")
    if draft.role == "custom":
        name = " ".join(draft.name.casefold().split())
        if any(name == person["name"].casefold() for person in cast.values()):
            errors.append("Diese Figur gibt es schon. Übernimm sie oder wähle einen anderen Namen.")
    elif any(getattr(draft, key) != cast[draft.role][key] for key in ("name", "age", "occupation")):
        errors.append("Name, Alter und Beruf der übernommenen Figur sind im Werk festgelegt.")
    return {
        "valid": not errors,
        "errors": errors,
        "notes": [
            "Die Prüfung umfasst Pflichtfelder, Rollenbindung und den Status der Vorgeschichte. "
            "Freitexte werden nicht inhaltlich geprüft. Die Prologe sind vorbereitet. "
            "Erzählt wird mit einem externen Modell: Deine Eingaben, der jüngste Verlauf "
            "und deine Angaben aus dem Bogen gehen an OpenRouter."
        ],
    }


def require_preview(request: Request, response: Response):
    expected = os.getenv("FANTASY_PREVIEW_CODE", "").strip()
    supplied = request.headers.get("X-Preview-Code", "")
    # Ohne konfigurierten Code sind die Bereiche für den lokalen Betrieb offen.
    if expected and not compare_digest(supplied.encode(), expected.encode()):
        raise HTTPException(403, "Die lokale Freigabe fehlt oder der Code stimmt nicht.")
    response.headers["Cache-Control"] = "no-store"


def create_app(db_path: Path):
    app = FastAPI(openapi_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])
    snapshot = WorkSnapshot(version=1, **WORK, characters=list(CAST.values()), openings=OPENINGS)
    cast = {person.id: person.model_dump() for person in snapshot.characters}
    library = Library(db_path, snapshot)
    app.include_router(author_branches(library, require_preview))
    app.include_router(play_router(library, lambda db, key: story.load_view(library, db, key)))
    app.include_router(story.story_router(library))

    @app.exception_handler(UnknownVariant)
    async def unknown_variant(request: Request, error: UnknownVariant):
        return JSONResponse({"detail": "Diese Regalvariante fehlt."}, status_code=404)

    @app.exception_handler(ModelUnavailable)
    async def unavailable_model(request: Request, error: ModelUnavailable):
        return JSONResponse(
            {"detail": "Das lokale Modell ist gerade nicht verfügbar. Dein Spielstand ist unverändert."},
            status_code=503, headers={"Cache-Control": "no-store"},
        )

    @app.exception_handler(openrouter.Unavailable)
    async def unavailable_narrator(request: Request, error: openrouter.Unavailable):
        return JSONResponse(
            {"detail": str(error)}, status_code=503, headers={"Cache-Control": "no-store"},
        )

    @app.exception_handler(journal.JournalError)
    async def unavailable_journal(request: Request, error: journal.JournalError):
        return JSONResponse(
            {"detail": "Die bestätigte Chronik konnte nicht geprüft oder gespeichert werden."},
            status_code=503, headers={"Cache-Control": "no-store"},
        )

    @app.exception_handler(RequestValidationError)
    async def invalid_input(request: Request, error: RequestValidationError):
        # FastAPI würde andernfalls den beanstandeten Freitext mit zurückgeben.
        if request.url.path.endswith(("/play", "/story")):
            return JSONResponse({"detail": "Bitte prüfe die Angaben zum Spielzug."}, status_code=422)
        return JSONResponse({"detail": "Bitte prüfe die Angaben im Charakterbogen."}, status_code=422)

    @app.exception_handler(LibraryError)
    async def unavailable_library(request: Request, error: LibraryError):
        return JSONResponse(
            {"detail": "Die lokale Bibliothek konnte nicht gelesen oder gespeichert werden."},
            status_code=503,
            headers={"Cache-Control": "no-store"},
        )

    @app.get("/")
    def index():
        return FileResponse(WEB / "prototype.html")

    @app.get("/prototype.css")
    def stylesheet():
        return FileResponse(WEB / "prototype.css", media_type="text/css")

    @app.get("/prototype.js")
    def script():
        return FileResponse(WEB / "prototype.js", media_type="text/javascript")

    @app.get("/author-docs.js")
    def author_docs_script():
        return FileResponse(WEB / "author-docs.js", media_type="text/javascript")

    @app.get("/favicon.ico")
    def favicon():
        return Response(status_code=204)

    @app.get("/api/work")
    def work():
        return snapshot.model_dump(exclude={"version", "openings"})

    @app.post("/api/check")
    def check_character(draft: Draft):
        return check(draft, cast)

    @app.post("/api/start")
    def start(draft: Draft, response: Response) -> Variant:
        def validate():
            result = check(draft, cast)
            if not result["valid"]:
                raise HTTPException(422, " ".join(result["errors"]))

        character = Character(**draft.model_dump(exclude={"request_id"}))
        response.headers["Cache-Control"] = "no-store"
        try:
            return library.start(draft.request_id, character, validate, story.mark)
        except StartConflict as error:
            raise HTTPException(409, "Dieser Startauftrag gehört zu einem anderen Entwurf.") from error

    @app.get("/api/variants")
    def variants(response: Response) -> list[Variant]:
        response.headers["Cache-Control"] = "no-store"
        return library.variants()

    @app.get("/api/author", dependencies=[Depends(require_preview)])
    def author():
        return {
            "title": "Autorenentwurf J1 · Beispieldaten",
            "sections": [
                {"title": "Welt · Das Archiv der Wege", "text": (
                    "Die Archivarin deutet ausbleibende Antworten als Beleg, dass eine Straße "
                    "entbehrlich ist. Jeder eingezogene Weg unterbricht weitere Briefwechsel."
                )},
                {"title": "Staffel I · Das Haus", "text": (
                    "Nach Elisabeths Tod bleiben Empfangsbestätigungen aus. Die Rückkehrfrist "
                    "für die Buchhandlung endet am Samstag um 18 Uhr. Der Eintrag ist an der "
                    "Innenseite der Schwelle lesbar."
                )},
                {"title": "Episode 1 · Wer ist zurückgekommen?", "text": (
                    "Der Plan ohne Krämergasse ist ein Hinweis. Eine unabhängige Karte kann "
                    "die Gasse noch zeigen. Ob die Spielfigur beides vergleicht, bleibt offen."
                )},
            ],
        }

    @app.get("/api/author/documents", dependencies=[Depends(require_preview)])
    def author_documents():
        try:
            return [
                {"id": name, "label": label, "text": (DOCS / f"{name}.md").read_text(encoding="utf-8")}
                for name, label in AUTHOR_DOCUMENTS
            ]
        except (OSError, UnicodeError) as error:
            raise HTTPException(503, "Die Autorendokumente konnten nicht gelesen werden.") from error

    @app.get("/api/developer", dependencies=[Depends(require_preview)])
    def developer():
        return {
            "title": "Diagnose · Beispieldaten aus der Chatprobe",
            "sections": [
                {"title": "Text · Dienstag, 7:21 Uhr", "text": (
                    "„Elisabeth bittet dich leise um das Telefon.“ Beispiel aus Jonas Sicht "
                    "in Episode 1, unabhängig von den gestarteten Varianten."
                )},
                {"title": "Objekt · J1 / C6c", "text": json.dumps({
                    "id": "C6c",
                    "werk": "J1",
                    "ort": "Buchhandlung",
                    "zeit": "07:21",
                    "quelle": "Elisabeth bittet um das Telefon",
                    "empfang": {"Jona": "gehört", "Hannah": "ungeklärt"},
                    "sicht_freigegeben": ["Jona"],
                }, ensure_ascii=False, indent=2)},
                {"title": "Kostenrechnung · Rechenbeispiel", "text": (
                    "Fiktiver Tarif je Million Tokens. 2.000 Eingabetokens × 1 USD / 1 Mio. "
                    "+ 500 Ausgabetokens × 4 USD / 1 Mio. = 0,004 USD. "
                    "Keine Messung. Die vorbereitete Werkvorschau und die Prologe rufen kein Modell auf. "
                    "Neue Geschichten erzählt ein Modell über OpenRouter, ältere Spielstände nutzen Ollama."
                )},
            ],
        }

    return app


app = create_app(ROOT / "var" / "library-v1.sqlite3")
