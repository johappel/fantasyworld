"""Geordnete und prüfbare Ablage bestätigter Änderungen."""

import json
import sqlite3
from hashlib import sha256


class JournalError(Exception):
    """Der Lauf oder eine bestätigte Änderung ist ungültig."""


class Conflict(JournalError):
    """Der Auftrag widerspricht einer bereits bestätigten Änderung."""


def _tables(db: sqlite3.Connection) -> None:
    db.execute("""
        CREATE TABLE IF NOT EXISTS journal_runs (
            id TEXT NOT NULL PRIMARY KEY,
            body TEXT NOT NULL,
            sequence INTEGER NOT NULL,
            head TEXT NOT NULL
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS journal_steps (
            run TEXT NOT NULL REFERENCES journal_runs(id) ON DELETE CASCADE,
            sequence INTEGER NOT NULL,
            request_id TEXT NOT NULL,
            body TEXT NOT NULL,
            head TEXT NOT NULL,
            PRIMARY KEY (run, sequence),
            UNIQUE (run, request_id)
        )
    """)


def _encode(value) -> str:
    def check(item):
        if type(item) is dict:
            if any(type(key) is not str for key in item):
                raise JournalError("JSON-Objektschlüssel müssen Text sein.")
            for child in item.values():
                check(child)
        elif type(item) is list:
            for child in item:
                check(child)
        elif item is not None and type(item) not in (str, bool, int, float):
            raise JournalError("Der Wert ist kein JSON-Wert.")

    try:
        check(value)
        return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (ValueError, RecursionError) as error:
        raise JournalError("Der Wert ist kein speicherbarer JSON-Wert.") from error


def _decode(body: str) -> dict:
    try:
        value = json.loads(body)
    except (ValueError, TypeError, RecursionError) as error:
        raise JournalError("Der gespeicherte Eintrag ist ungültig.") from error
    if type(value) is not dict or _encode(value) != body:
        raise JournalError("Der gespeicherte Eintrag ist ungültig.")
    return value


def _digest(body: str) -> str:
    return sha256(body.encode("ascii")).hexdigest()


def _is_text(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_minute(value) -> bool:
    return type(value) is int and value >= 0


def _apply(state: dict, event: dict, past: set[str]) -> None:
    if type(event) is not dict or event.keys() != {"id", "minute", "place", "causes", "changes"}:
        raise JournalError("Der Ereignisaufbau ist ungültig.")
    if not _is_text(event["id"]) or event["id"] in past or not _is_text(event["place"]):
        raise JournalError("Die Kennung oder der Ort des Ereignisses ist ungültig.")
    if not _is_minute(event["minute"]) or event["minute"] < state["minute"]:
        raise JournalError("Die Zeitfolge des Ereignisses ist ungültig.")
    causes = event["causes"]
    if type(causes) is not list or not causes or any(not _is_text(cause) or cause not in past for cause in causes):
        raise JournalError("Das Ereignis braucht belegte Ursachen.")
    changes = event["changes"]
    if type(changes) is not list:
        raise JournalError("Die Änderungen müssen als Liste vorliegen.")
    changed = set()
    for change in changes:
        if type(change) is not dict or change.keys() != {"key", "before", "after"}:
            raise JournalError("Der Änderungsaufbau ist ungültig.")
        key = change["key"]
        if not _is_text(key) or key == "minute" or key in changed or key not in state:
            raise JournalError("Das Ziel der Änderung ist ungültig.")
        if _encode(state[key]) != _encode(change["before"]):
            raise JournalError("Der Vorzustand der Änderung stimmt nicht überein.")
        changed.add(key)
    for change in changes:
        state[change["key"]] = change["after"]
    state["minute"] = event["minute"]
    past.add(event["id"])


def _initial(run_id: str, origin: dict, initial: dict) -> dict:
    if not _is_text(run_id) or type(origin) is not dict:
        raise JournalError("Die Herkunft oder Kennung des Laufs ist ungültig.")
    if type(initial) is not dict or not _is_minute(initial.get("minute")):
        raise JournalError("Der Lauf braucht eine bestätigte Anfangsminute.")
    return {"run": run_id, "version": 1, "origin": origin, "initial": initial}


def create(db: sqlite3.Connection, run_id: str, origin: dict, initial: dict) -> dict:
    body = _encode(_initial(run_id, origin, initial))
    _tables(db)
    saved = db.execute(
        "INSERT INTO journal_runs VALUES (?, ?, 0, ?) ON CONFLICT(id) DO NOTHING",
        (run_id, body, _digest(body)),
    )
    if not saved.rowcount:
        raise Conflict("Die Laufkennung ist bereits belegt.")
    return load(db, run_id)


def _load(db: sqlite3.Connection, run_id: str, request_id: str | None = None) -> dict:
    row = db.execute("SELECT body, sequence, head FROM journal_runs WHERE id = ?", (run_id,)).fetchone()
    if row is None:
        raise JournalError("Der Lauf fehlt.")
    body, last_sequence, last_head = row
    header = _decode(body)
    if _encode(_initial(run_id, header.get("origin"), header.get("initial"))) != body:
        raise JournalError("Der Laufkopf stimmt nicht überein.")
    head = _digest(body)
    initial = header["initial"]
    state = initial.copy()
    steps = []
    past = {"seed"}
    prior_result = None
    for sequence, (stored_sequence, order, body, digest) in enumerate(db.execute(
        "SELECT sequence, request_id, body, head FROM journal_steps WHERE run = ? ORDER BY sequence", (run_id,)
    ), start=1):
        step = _decode(body)
        event = step.get("event")
        expected = {"run": run_id, "sequence": sequence, "previous": head, "request_id": order, "event": event}
        if stored_sequence != sequence or not _is_text(order) or _encode(expected) != body or _digest(body) != digest:
            raise JournalError("Die Prüfkette der bestätigten Schritte ist unterbrochen.")
        _apply(state, event, past)
        head = digest
        steps.append({**step, "head": head})
        if order == request_id:
            prior_result = {"origin": header["origin"], "initial": initial, "state": state.copy(),
                            "steps": steps.copy(), "head": head}
    if last_sequence != len(steps) or last_head != head:
        raise JournalError("Der bestätigte Endstand stimmt nicht überein.")
    return {"origin": header["origin"], "initial": initial, "state": state, "steps": steps, "head": head,
            "prior_result": prior_result}


def load(db: sqlite3.Connection, run_id: str) -> dict:
    _tables(db)
    result = _load(db, run_id)
    del result["prior_result"]
    return result


def append(db: sqlite3.Connection, run_id: str, expected_head: str, request_id: str, event: dict) -> dict:
    if not _is_text(request_id):
        raise JournalError("Die Auftragskennung fehlt.")
    event_body = _encode(event)
    _tables(db)
    result = _load(db, run_id, request_id)
    prior_result = result.pop("prior_result")
    if prior_result is not None:
        if _encode(prior_result["steps"][-1]["event"]) != event_body:
            raise Conflict("Der Auftrag ist mit anderem Inhalt bestätigt.")
        return prior_result
    if expected_head != result["head"]:
        raise Conflict("Der erwartete Vorgänger ist veraltet.")
    event = _decode(event_body)
    steps = result["steps"]
    past = {"seed", *(step["event"]["id"] for step in steps)}
    _apply(result["state"], event, past)
    sequence = len(steps) + 1
    step = {"run": run_id, "sequence": sequence, "previous": expected_head, "request_id": request_id, "event": event}
    body = _encode(step)
    head = _digest(body)
    db.execute("INSERT INTO journal_steps VALUES (?, ?, ?, ?, ?)", (run_id, sequence, request_id, body, head))
    db.execute("UPDATE journal_runs SET sequence = ?, head = ? WHERE id = ?", (sequence, head, run_id))
    steps.append({**step, "head": head})
    result["head"] = head
    return result


def ids(db: sqlite3.Connection) -> list[str]:
    _tables(db)
    return [run_id for run_id, in db.execute("SELECT id FROM journal_runs ORDER BY id")]


def discard(db: sqlite3.Connection, run_id: str) -> None:
    _tables(db)
    db.execute("DELETE FROM journal_steps WHERE run = ?", (run_id,))
    db.execute("DELETE FROM journal_runs WHERE id = ?", (run_id,))
