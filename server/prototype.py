"""Stufe A für eine lokale Einzelperson. Keine Verbindung zu Spielständen I–III."""

import json
import os
from pathlib import Path
from secrets import compare_digest
from threading import Lock
from typing import Literal
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

WEB = Path(__file__).resolve().parents[1] / "web"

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


class Character(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, strict=True, frozen=True)

    role: Literal["jona", "hannah", "custom"]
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


class Draft(Character):
    request_id: str = Field(min_length=1, max_length=128)


class Variant(BaseModel):
    id: str
    character: Character
    opening: str


def check(draft: Draft):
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
        if any(name == person["name"].casefold() for person in CAST.values()):
            errors.append("Diese Figur gibt es schon. Übernimm sie oder wähle einen anderen Namen.")
    elif any(getattr(draft, key) != CAST[draft.role][key] for key in ("name", "age", "occupation")):
        errors.append("Name, Alter und Beruf der übernommenen Figur sind im Werk festgelegt.")
    return {
        "valid": not errors,
        "errors": errors,
        "notes": [
            "Die Prüfung umfasst Pflichtfelder, Rollenbindung und den Status der Vorgeschichte. "
            "Freitexte werden nicht inhaltlich geprüft. Die Lesetexte sind vorbereitet."
        ],
    }


def require_preview(request: Request, response: Response):
    expected = os.getenv("FANTASY_PREVIEW_CODE", "").strip()
    supplied = request.headers.get("X-Preview-Code", "")
    if not expected or not compare_digest(supplied.encode(), expected.encode()):
        raise HTTPException(403, "Die lokale Freigabe fehlt oder der Code stimmt nicht.")
    response.headers["Cache-Control"] = "no-store"


def create_app():
    app = FastAPI(openapi_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])
    starts: dict[str, Variant] = {}
    lock = Lock()

    @app.exception_handler(RequestValidationError)
    async def invalid_input(request: Request, error: RequestValidationError):
        # FastAPI würde andernfalls den beanstandeten Freitext mit zurückgeben.
        return JSONResponse({"detail": "Bitte prüfe die Angaben im Charakterbogen."}, status_code=422)

    @app.get("/")
    def index():
        return FileResponse(WEB / "prototype.html")

    @app.get("/prototype.css")
    def stylesheet():
        return FileResponse(WEB / "prototype.css", media_type="text/css")

    @app.get("/prototype.js")
    def script():
        return FileResponse(WEB / "prototype.js", media_type="text/javascript")

    @app.get("/favicon.ico")
    def favicon():
        return Response(status_code=204)

    @app.get("/api/work")
    def work():
        return {
            "title": "Die vergessenen Wege",
            "setting": "Niedersachsen · November 2026",
            "preview": (
                "Dienstagmorgen in der Krämergasse. Gegenüber der Bäckerei brennt zum ersten "
                "Mal seit Elisabeth Winters Beerdigung wieder Licht in ihrer Buchhandlung. "
                "Vor der Tür steht ein Junge mit einem Stadtplan. Warum fehlt ausgerechnet "
                "die Straße, in der er steht?"
            ),
            "characters": list(CAST.values()),
        }

    app.post("/api/check")(check)

    @app.post("/api/start")
    def start(draft: Draft) -> Variant:
        result = check(draft)
        if not result["valid"]:
            raise HTTPException(422, " ".join(result["errors"]))
        character = Character(**draft.model_dump(exclude={"request_id"}))
        # Auch zwei gleichzeitig eintreffende Wiederholungen erzeugen nur eine Variante.
        with lock:
            previous = starts.get(draft.request_id)
            if previous:
                if previous.character != character:
                    raise HTTPException(409, "Dieser Startauftrag gehört zu einem anderen Entwurf.")
                return previous
            variant = Variant(id=uuid4().hex, character=character, opening=OPENINGS[draft.role])
            starts[draft.request_id] = variant
            return variant

    @app.get("/api/variants")
    def variants(response: Response) -> list[Variant]:
        response.headers["Cache-Control"] = "no-store"
        with lock:
            return list(starts.values())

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
                    "Keine Messung. Die lokale Vorschau ruft kein Modell auf."
                )},
            ],
        }

    return app


app = create_app()
