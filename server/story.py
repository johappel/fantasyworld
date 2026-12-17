"""Erzählmodus für neue Spielstände, mit und ohne vorbereiteten Bogen (ADR 0010).

Ort, Uhr, Anwesenheit, Wege, Besitz und Ereignisfolge entscheidet dieses Modul anhand der
Daten in server/data/. Das externe Modell deutet Eingaben, erzählt und schlägt vor.
Jeder bestätigte Zug ist genau ein Journalschritt und damit später ein Verzweigungspunkt.
"""
import json
import re
import sqlite3
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field, model_validator

from server import journal, openrouter
from server.library import Digest, Library, RequestId, Variant, VariantId
from server.play import PLACES, WALKS, check_head, receipts, time_label

PLAY_VERSION = 2
EDITION = "jona-e1.v1"
OPEN_EDITION = "offen.v1"


def _load(edition: str) -> dict:
    return json.loads((Path(__file__).with_name("data") / f"{edition}.json").read_text(encoding="utf-8"))


DATA = _load(EDITION)
OPEN = _load(OPEN_EDITION)


def data_for(role: str) -> dict:
    """Jona folgt dem Bogen von Episode 1. Alle anderen Einstiege sind offen."""
    if role == "jona":
        return DATA
    entry = OPEN["einstiege"][role]
    return {**OPEN, **entry, "orte": {**OPEN["orte"], **entry.get("orte", {})}}


CHOICES = ("erster", "zweiter", "dritter")


def _object(properties: dict) -> dict:
    return {"type": "object", "properties": properties, "required": list(properties), "additionalProperties": False}


_TEXT = {"type": "string"}
CHOICE_SCHEMA = _object({key: _TEXT for key in CHOICES})
NARRATION_SCHEMA = _object({
    "erzaehltext": _TEXT,
    "neue_fakten": {"type": "array", "items": _TEXT},
    "vorschlaege": CHOICE_SCHEMA,
})
OPENING_SCHEMA = _object({"vorschlaege": CHOICE_SCHEMA})
READING_SCHEMA = _object({"ziel": _TEXT, "handlung": _TEXT, "dauer_minuten": {"type": "integer"}})
OPEN_READING_SCHEMA = _object({**READING_SCHEMA["properties"], "begleiter": _TEXT})


class StoryTurn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, strict=True)
    request_id: RequestId
    expected_head: Digest | None
    text: str = Field(default="", max_length=2000)
    proceed: bool = False

    @model_validator(mode="after")
    def one_move(self):
        if bool(self.text) == self.proceed:
            raise ValueError("Ein Zug ist entweder eine Eingabe oder „Erzähl weiter“.")
        return self


# --- Ablage ---------------------------------------------------------------------------

def mark(db: sqlite3.Connection, variant: Variant) -> None:
    """Kennzeichnet einen neu angelegten Start. Ältere Varianten bleiben ohne Eintrag."""
    _table(db)
    edition = EDITION if variant.character.role == "jona" else OPEN_EDITION
    db.execute("INSERT INTO story_runs VALUES (?, ?, NULL)", (variant.id, edition))


def _table(db: sqlite3.Connection) -> None:
    db.execute("""
        CREATE TABLE IF NOT EXISTS story_runs (
            variant TEXT NOT NULL PRIMARY KEY REFERENCES variants(id),
            edition TEXT NOT NULL,
            opening TEXT
        )
    """)


def marker(db: sqlite3.Connection, variant_id: str) -> sqlite3.Row | None:
    _table(db)
    return db.execute("SELECT edition, opening FROM story_runs WHERE variant = ?", (variant_id,)).fetchone()


# --- Regeln ---------------------------------------------------------------------------

def clock(value: str, start: str = DATA["start"]) -> int:
    """Minute seit dem Einstieg."""
    def absolute(text):
        hours, minutes = text.split(":")
        return int(hours) * 60 + int(minutes)

    return absolute(value) - absolute(start)


def begins(data: dict, event: dict) -> int:
    """Frühester Zeitpunkt eines Ereignisses."""
    return clock(event["at"], data["start"]) if "at" in event else 0


def distance(data: dict, origin: str, target: str) -> int:
    """Kürzeste Wegzeit über die bekannten Ortsverbindungen der Geschichte."""
    best = {origin: 0}
    open_places = [origin]
    while open_places:
        place = min(open_places, key=best.get)
        open_places.remove(place)
        for neighbour, minutes in WALKS[place].items():
            if neighbour in data["orte"] and best[place] + minutes < best.get(neighbour, 10**6):
                best[neighbour] = best[place] + minutes
                open_places.append(neighbour)
    return best[target]


def initial_state(data: dict) -> dict:
    return {
        "minute": 0, "play_version": PLAY_VERSION, "place": data["place"],
        "positions": {key: person["place"] for key, person in data["personen"].items()},
        "items": {key: item["place"] for key, item in data["dinge"].items()},
        "done": [], "known": [], "facts": [], "fixed": [], "flags": [],
        "suggestions": [], "ended": False, "turn": None,
    }


def ready(state: dict, event: dict) -> bool:
    done = state["done"]
    return (
        event["id"] not in done
        and all(key in done for key in event.get("nach", []))
        and not any(key in done for key in event.get("entfaellt_nach", []))
    )


def place_of(state: dict, event: dict) -> str | None:
    if "mit" in event:
        return state["positions"][event["mit"]]
    return event.get("place")


def possible(data: dict, state: dict, place: str) -> list[dict]:
    """Handlungen, die an diesem Ort jetzt spielbar sind."""
    return [
        event for event in data["ereignisse"]
        if "handlung" in event and ready(state, event)
        and (event.get("ueberall") or place_of(state, event) == place)
        and ("nimmt" not in event or state["items"][event["nimmt"]] == place)
    ]


def next_event(data: dict, state: dict) -> dict | None:
    return next((event for event in data["ereignisse"] if not event.get("optional") and ready(state, event)), None)


class Outcome:
    """Was in einem Zug geschieht: Stoff für den Erzähler und wörtliche Sätze des Programms."""

    def __init__(self):
        self.happens: list[str] = []
        self.facts: list[str] = []
        self.lines: list[str] = []
        self.events: list[str] = []


def fire(state: dict, event: dict, outcome: Outcome) -> None:
    state["done"].append(event["id"])
    outcome.events.append(event["id"])
    outcome.happens.append(event["geschieht"])
    outcome.facts += event["wahrnehmbar"]
    outcome.lines += event["saetze"] + event.get("saetze_an_ort", {}).get(state["place"], [])
    state["known"] += [key for key in event.get("bekannt", []) if key not in state["known"]]
    state["positions"].update(event.get("bewegt", {}))
    if "nimmt" in event:
        state["items"][event["nimmt"]] = "jona"
    state["ended"] = state["ended"] or event.get("ende", False)


def arrive(data: dict, state: dict, outcome: Outcome) -> None:
    for event in data["ereignisse"]:
        if event.get("bei_ankunft") and place_of(state, event) == state["place"] and ready(state, event):
            # Vor seiner Zeit hat das Ereignis noch nicht begonnen.
            state["minute"] = max(state["minute"], begins(data, event))
            fire(state, event, outcome)


def world(data: dict, state: dict, outcome: Outcome) -> None:
    """Lässt fällige Weltereignisse eintreten, mit oder ohne Jona."""
    for event in data["weltereignisse"]:
        if event["id"] not in state["flags"] and state["minute"] >= begins(data, event):
            state["flags"].append(event["id"])
            if state["positions"][event["person"]] == event["from"]:
                state["positions"][event["person"]] = event["to"]
                if state["place"] in event["gesehen"]:
                    outcome.happens.append(event["gesehen"][state["place"]])


def move_to(data: dict, state: dict, target: str, outcome: Outcome) -> None:
    """Geht den Weg. Liegt unterwegs etwas Neues, endet der Zug dort."""
    via = data["durchgang"].get(f"{state['place']}>{target}")
    halted = via and any(
        event.get("bei_ankunft") and event.get("place") == via and ready(state, event)
        for event in data["ereignisse"]
    )
    place = via if halted else target
    state["minute"] += distance(data, state["place"], place)
    state["place"] = place
    if halted:
        outcome.happens.append(f"Du bist unterwegs: {data['orte'][target]} Auf dem Weg hält dich etwas auf.")
    else:
        outcome.happens.append(f"Du gehst. Jetzt bist du hier: {data['orte'][target]}")
    arrive(data, state, outcome)


def proceed_open(data: dict, state: dict, outcome: Outcome) -> None:
    """Ohne Bogen vergeht Zeit am selben Ort. Die Spielfigur wird weder bewegt noch festgelegt."""
    event = next(iter(possible(data, state, state["place"])), None)
    if event:
        fire(state, event, outcome)
    else:
        outcome.happens.append("Etwas Neues geschieht hier, ohne Zutun der Spielfigur.")
    state["minute"] += 3


def proceed(data: dict, state: dict, outcome: Outcome) -> None:
    """„Erzähl weiter“: das nächste Ereignis des Bogens tritt ein."""
    event = next_event(data, state)
    if event is None:
        state["ended"] = True
        return
    appointment = data["termin"]
    if state["place"] == appointment["place"] and state["minute"] < clock(appointment["until"]):
        state["minute"] = clock(appointment["until"])
        outcome.happens.append("Du bringst deinen Termin in der Musikschule hinter dich.")
    target = place_of(state, event)
    arrival = state["minute"] + distance(data, state["place"], target)
    state["minute"] = max(arrival, begins(data, event))
    world(data, state, outcome)
    target = place_of(state, event)
    if state["place"] != target:
        outcome.happens.append(f"Du machst dich auf den Weg. Jetzt bist du hier: {data['orte'][target]}")
        state["place"] = target
    arrive(data, state, outcome)
    if event["id"] not in state["done"]:
        fire(state, event, outcome)
    state["minute"] += event["minutes"]


def act(data: dict, state: dict, reading: dict, outcome: Outcome) -> None:
    """Freie Eingabe: erst der Weg, dann höchstens eine Handlung am erreichten Ort."""
    moved = reading["ziel"] in data["orte"] and reading["ziel"] != state["place"]
    if moved:
        companion = reading.get("begleiter")
        along = data["personen"].get(companion, {}).get("folgt") and state["positions"][companion] == state["place"]
        move_to(data, state, reading["ziel"], outcome)
        if along:
            state["positions"][companion] = state["place"]
            outcome.happens.append(f"{present(data, state)[companion]} kommt mit.")
    event = next((item for item in possible(data, state, state["place"]) if item["id"] == reading["handlung"]), None)
    if event:
        state["minute"] = max(state["minute"], begins(data, event))
        fire(state, event, outcome)
        state["minute"] += event["minutes"]
    elif reading["dauer_minuten"]:
        state["minute"] += reading["dauer_minuten"]
        outcome.happens.append("Die Zeit vergeht, während du wartest.")
    elif not moved:
        state["minute"] += 2
        outcome.happens.append("Du tust, was deine Eingabe beschreibt. Daraus ergibt sich noch nichts Neues.")


def overdue(data: dict, state: dict, outcome: Outcome) -> None:
    for event in data["ereignisse"]:
        if event["id"] in state["done"] or "due" not in event or state["minute"] < clock(event["due"], data["start"]):
            continue
        if state["place"] == place_of(state, event):
            fire(state, event, outcome)
        else:
            state["done"].append(event["id"])
            outcome.events.append(event["id"])
            outcome.lines += event["verpasst"]
            state["ended"] = state["ended"] or event.get("ende", False)
        if state["ended"]:
            return


def appointment_notice(data: dict, state: dict, outcome: Outcome) -> None:
    appointment = data.get("termin")
    if not appointment:
        return
    flags = state["flags"]
    if state["place"] == appointment["place"]:
        if state["minute"] <= clock(appointment["at"]) and "termin_erreicht" not in flags:
            flags.append("termin_erreicht")
        return
    if "termin_erreicht" in flags or "termin_verpasst" in flags:
        return
    if state["minute"] >= clock(appointment["at"]):
        flags.append("termin_verpasst")
        outcome.lines.insert(0, appointment["verpasst"])
        return
    way = distance(data, state["place"], appointment["place"])
    if "termin_gewarnt" not in flags and clock(appointment["at"]) - state["minute"] - way <= appointment["warnung_ab"]:
        flags.append("termin_gewarnt")
        outcome.lines.append(appointment["warnung"].format(minutes=way))


def resolve(data: dict, before: dict, reading: dict | None) -> tuple[dict, Outcome]:
    """Bestimmt den Folgezustand. reading ist None bei „Erzähl weiter“."""
    state = json.loads(json.dumps(before))
    outcome = Outcome()
    if reading is not None:
        act(data, state, reading, outcome)
    elif data["edition"] == OPEN_EDITION:
        proceed_open(data, state, outcome)
    else:
        proceed(data, state, outcome)
    world(data, state, outcome)
    if not state["ended"]:
        overdue(data, state, outcome)
    if not state["ended"]:
        appointment_notice(data, state, outcome)
    state["facts"] += [fact for fact in outcome.facts if fact not in state["facts"]]
    state["facts"] += [line for line in outcome.lines if line not in state["facts"]]
    return state, outcome


# --- Modellkontext --------------------------------------------------------------------

def present(data: dict, state: dict) -> dict:
    return {
        key: person["name"] if key in state["known"] or "unbekannt" not in person else person["unbekannt"]
        for key, person in data["personen"].items()
        if state["positions"][key] == state["place"]
    }


def ways(data: dict, state: dict) -> list[dict]:
    return [{"id": key, "name": PLACES[key]} for key in data["orte"] if key != state["place"]]


def after_options(data: dict, state: dict) -> list[str]:
    return [event["handlung"] for event in possible(data, state, state["place"])] + [
        f"gehen: {way['name']}" for way in ways(data, state)
    ]


def wishes(variant: Variant) -> dict:
    character = variant.character
    result = {"profil": "Jugendliche" if character.profile == "youth" else "Erwachsene",
              "romantik": character.romance}
    for key, label in [("limits", "grenzen"), ("address", "anrede"), ("traits", "eigenschaften"),
                       ("skills", "faehigkeiten"), ("relationships", "beziehungen"),
                       ("background", "vorgeschichte")]:
        if getattr(character, key):
            result[label] = getattr(character, key)
    return result


def situation(variant: Variant, state: dict) -> dict:
    character = variant.character
    data = data_for(character.role)
    extra = {}
    if data["edition"] == OPEN_EDITION:
        # Nur Angaben zu Anwesenden und Erreichbaren. Die eigene Sicht der Spielfigur steht in "wissen".
        here = present(data, state)
        extra = {
            "eroeffnungsszene": variant.opening,
            "figur": {"name": character.name, "alter": character.age, "beruf": character.occupation},
            "figuren": {label: data["personen"][key]["weiss"] for key, label in here.items()},
            "erreichbar": {name: data["fern"][key] for key, name in data["kontakte"].items()},
        }
    return {
        **extra,
        "wissen": data["wissen"],
        "ort": data["orte"][state["place"]],
        "uhrzeit": time_label(character.role, state["minute"]),
        "anwesend": list(present(data, state).values()),
        "besitz": {
            item["name"]: "bei dir" if state["items"][key] == "jona"
            else f"liegt hier: {PLACES[state['items'][key]]}" + ("" if state["items"][key] == state["place"]
                                                                else ", du hast es nicht bei dir")
            for key, item in data["dinge"].items()
        },
        "feststehend": data["konstanten"] + state["fixed"],
        "moeglich_danach": after_options(data, state),
        "erzaehlwunsch": wishes(variant),
    }


def history(current: dict | None) -> list[dict]:
    turns = []
    for step in current["steps"] if current else []:
        turns += [change["after"] for change in step["event"]["changes"] if change["key"] == "turn"]
    return turns


def recent(current: dict | None) -> list[dict]:
    return [{"eingabe": turn["input"] or "Erzähl weiter", "erzaehltext": turn["text"]} for turn in history(current)[-5:]]


def valid_choices(data: dict) -> list[str]:
    choices = data["vorschlaege"]
    if set(choices) != set(CHOICES):
        raise ValueError("nicht genau drei Vorschläge")
    texts = [choices[key].strip() for key in CHOICES]
    if not all(texts) or len({text.casefold() for text in texts}) != 3 or any(len(text) > 200 for text in texts):
        raise ValueError("leere, doppelte oder überlange Vorschläge")
    return texts


def valid_narration(data: dict) -> dict:
    text = data["erzaehltext"].strip()
    facts = data["neue_fakten"]
    if not text or len(text) > 3000 or not all(isinstance(fact, str) for fact in facts):
        raise ValueError("unbrauchbarer Erzähltext")
    return {
        "text": text,
        "facts": [fact.strip() for fact in facts[:3] if fact.strip() and len(fact) <= 200],
        "suggestions": valid_choices(data),
    }


def valid_reading(data: dict) -> dict:
    if not isinstance(data["ziel"], str) or not isinstance(data["handlung"], str):
        raise ValueError("unbrauchbare Deutung")
    if type(data["dauer_minuten"]) is not int:
        raise ValueError("unbrauchbare Dauer")
    # Eine lange Wartezeit wird gekappt, damit unterwegs fällige Ereignisse spürbar bleiben.
    return {**data, "dauer_minuten": max(0, min(data["dauer_minuten"], 240))}


def interpret(data: dict, state: dict, text: str, current: dict | None, opening: str) -> dict:
    places = [state["place"]] + [way["id"] for way in ways(data, state)]
    actions = {event["id"]: event for place in places for event in possible(data, state, place)}
    open_entry = data["edition"] == OPEN_EDITION
    turns = history(current)
    return openrouter.complete("deutung_offen.v1.txt" if open_entry else "deutung.v1.txt", {
        "eingabe": text,
        "ort": data["orte"][state["place"]],
        "anwesend": [{"id": key, "name": name} for key, name in present(data, state).items()]
        if open_entry else list(present(data, state).values()),
        "letzter_erzaehltext": turns[-1]["text"] if turns else opening,
        "wege": ways(data, state),
        "handlungen": [{"id": key, "beschreibung": event["handlung"]} for key, event in actions.items()],
    }, OPEN_READING_SCHEMA if open_entry else READING_SCHEMA, valid_reading)


def words(text: str) -> str:
    return " ".join(re.findall(r"\w+", text.casefold()))


def without_repeats(text: str, lines: list[str]) -> str:
    """Entfernt Sätze, die das Modell aus den wörtlichen Sätzen des Programms vorweggenommen hat."""
    fixed = f" {words(' '.join(lines))} "
    paragraphs = []
    for paragraph in text.split("\n"):
        kept = [
            sentence for sentence in re.split(r"(?<=[.!?])\s+|(?<=[.!?]“)\s+", paragraph)
            # Kurze Sätze dürfen zufällig übereinstimmen.
            if len(words(sentence).split()) < 3 or f" {words(sentence)} " not in fixed
        ]
        if "".join(kept).strip():
            paragraphs.append(" ".join(kept))
    return "\n\n".join(paragraphs)


def narrate(variant: Variant, before: dict, turn: StoryTurn, current: dict | None) -> dict:
    """Deutet, wendet die Regeln an und erzählt. Schreibt nichts."""
    data = data_for(variant.character.role)
    reading = None if turn.proceed else interpret(data, before, turn.text, current, variant.opening)
    state, outcome = resolve(data, before, reading)
    prompt = "erzaehler_offen.v1.txt" if data["edition"] == OPEN_EDITION else "erzaehler.v1.txt"
    narration = openrouter.complete(prompt, {
        **situation(variant, state),
        "wahrnehmbar": outcome.facts,
        "folgt_woertlich": outcome.lines,
        "bereits_erfahren": [f for f in before["facts"] if f not in outcome.facts and f not in outcome.lines],
        "geschieht": " ".join(outcome.happens),
        "verlauf": recent(current),
        "zug": {"art": "erzaehl_weiter" if turn.proceed else "eingabe", "eingabe": turn.text},
        "abschluss": state["ended"],
    }, NARRATION_SCHEMA, valid_narration)
    state["fixed"] = (state["fixed"] + [f for f in narration["facts"] if f not in state["fixed"]])[-20:]
    state["suggestions"] = [] if state["ended"] else narration["suggestions"]
    state["turn"] = {
        "input": turn.text, "proceed": turn.proceed, "events": outcome.events,
        "text": "\n\n".join(filter(None, [without_repeats(narration["text"], outcome.lines), *outcome.lines])),
        "request_id": turn.request_id,
    }
    return state


# --- Schnittstelle --------------------------------------------------------------------

def view(variant: Variant, current: dict | None, opening_choices: str | None) -> dict:
    role = variant.character.role
    data = data_for(role)
    state = current["state"] if current else initial_state(data)
    turns = []
    for step in current["steps"] if current else []:
        for change in step["event"]["changes"]:
            if change["key"] == "turn":
                turns.append({
                    "input": change["after"]["input"], "text": change["after"]["text"],
                    "time_label": time_label(role, step["event"]["minute"]),
                })
    suggestions = state["suggestions"] if current else json.loads(opening_choices or "[]")
    return {
        "mode": "story",
        "status": "ende" if state["ended"] else "bestaetigt" if current else "bereit",
        "head": current["head"] if current else None,
        "scene": PLACES[state["place"]],
        "time_label": time_label(role, state["minute"]),
        "elapsed_minutes": state["minute"],
        "visible_figures": [{"id": "person", "name": name} for name in present(data, state).values()],
        "available_contacts": [{"id": key, "name": name} for key, name in data["kontakte"].items()],
        "suggestions": suggestions,
        "chronicle": turns,
        "notice": openrouter.MISSING_KEY if openrouter.key_missing() else None,
    }


def load_view(library: Library, db: sqlite3.Connection, variant_id: str) -> dict | None:
    """Die Ansicht eines Erzählstands, sonst None für Spielstände der bisherigen Fassung."""
    variant, _, _, current = library.play_snapshot(db, variant_id)
    row = marker(db, variant_id)
    return view(variant, current, row["opening"]) if row else None


def story_router(library: Library) -> APIRouter:
    router = APIRouter(prefix="/api/variants")

    def snapshot(db, variant_id):
        variant, run_id, origin, current = library.play_snapshot(db, variant_id)
        row = marker(db, variant_id)
        if row is None or row["edition"] != data_for(variant.character.role)["edition"] or origin["work_digest"] != library.work_digest:
            raise HTTPException(409, "Für diesen Spielstand gilt eine andere Fassung.")
        receipts(db)
        return variant, run_id, origin, current, row

    def replay(db, variant_id, turn, digest) -> bool:
        row = db.execute(
            "SELECT digest FROM play_receipts WHERE variant = ? AND request_id = ?", (variant_id, turn.request_id),
        ).fetchone()
        if row and row["digest"] != digest:
            raise HTTPException(409, "Diese Auftragskennung gehört bereits zu einem anderen Zug.")
        return bool(row)

    @router.post("/{variant_id}/story")
    def move(variant_id: VariantId, turn: StoryTurn, response: Response):
        response.headers["Cache-Control"] = "no-store"
        digest = sha256(turn.model_dump_json().encode()).hexdigest()
        with library.transaction() as db:
            variant, _, _, current, row = snapshot(db, variant_id)
            # Ein wiederholt zugestellter Zug ist bereits bestätigt und bekommt den aktuellen Stand.
            if replay(db, variant_id, turn, digest):
                return view(variant, current, row["opening"])
            check_head(current, turn.expected_head)
        before = current["state"] if current else initial_state(data_for(variant.character.role))
        if before["ended"]:
            raise HTTPException(409, "Die erste Episode ist abgeschlossen.")

        # Kein Datenbankschloss während der langsamen Modellaufrufe.
        after = narrate(variant, before, turn, current)

        with library.transaction() as db:
            variant, run_id, origin, current, row = snapshot(db, variant_id)
            if replay(db, variant_id, turn, digest):
                return view(variant, current, row["opening"])
            check_head(current, turn.expected_head)
            cause = current["steps"][-1]["event"]["id"] if current else "seed"
            head = current["head"] if current else journal.create(db, run_id, origin, before)["head"]
            current = journal.append(db, run_id, head, turn.request_id, {
                "id": uuid4().hex, "minute": after["minute"], "place": after["place"], "causes": [cause],
                "changes": [
                    {"key": key, "before": value, "after": after[key]}
                    for key, value in before.items() if key != "minute" and value != after[key]
                ],
            })
            db.execute(
                "INSERT INTO play_receipts VALUES (?, ?, ?, ?, ?, NULL, NULL)",
                (variant_id, turn.request_id, digest, current["head"], "{}"),
            )
            return view(variant, current, row["opening"])

    @router.post("/{variant_id}/story/suggestions")
    def opening_suggestions(variant_id: VariantId, response: Response):
        """Vorschläge zur Eröffnung. Sie verbrauchen keine Zeit und stehen nicht im Journal."""
        response.headers["Cache-Control"] = "no-store"
        with library.transaction() as db:
            variant, _, _, current, row = snapshot(db, variant_id)
        if current or row["opening"]:
            return view(variant, current, row["opening"])
        choices = openrouter.complete("vorschlaege.v1.txt", {
            **situation(variant, initial_state(data_for(variant.character.role))), "eroeffnungsszene": variant.opening,
        }, OPENING_SCHEMA, valid_choices)
        with library.transaction() as db:
            db.execute(
                "UPDATE story_runs SET opening = ? WHERE variant = ? AND opening IS NULL",
                (json.dumps(choices, ensure_ascii=False), variant_id),
            )
            variant, _, _, current, row = snapshot(db, variant_id)
            return view(variant, current, row["opening"])

    return router
