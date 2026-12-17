"""Freies Spiel in einer Regalvariante. Das Modell liefert Vorschläge, das Journal bestätigt."""
import json
import re
from hashlib import sha256
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field

from server import journal, local_model
from server.library import Digest, Library, RequestId, UnknownVariant, Variant, VariantId


PLAY_VERSION = 1
PLACES = {
    "wohnung": "Jonas Wohnung",
    "notenplatz": "Hannahs Notenplatz",
    "gasse": "Krämergasse",
    "buchhandlung": "Buchhandlung",
    "musikschule": "Musikschule am Wall",
}
ARRIVALS = {
    "wohnung": "Du bist wieder in der Wohnung über der Fahrradwerkstatt.",
    "notenplatz": "Du bist wieder bei deinen Noten.",
    "gasse": "Du kommst in die Krämergasse. Gegenüber der Bäckerei brennt Licht in der Buchhandlung.",
    "buchhandlung": "Du trittst über die Schwelle in die Buchhandlung.",
    "musikschule": "Du stehst an der Musikschule am Wall.",
}
# Die Ortsverbindungen bezeichnen beobachtbare Wege, keine vorgegebenen Zugoptionen.
WALKS = {
    "wohnung": {"gasse": 15, "musikschule": 25},
    "notenplatz": {"gasse": 15, "musikschule": 20},
    "gasse": {"buchhandlung": 1, "musikschule": 10, "wohnung": 15, "notenplatz": 15},
    "buchhandlung": {"gasse": 1},
    "musikschule": {"gasse": 10, "wohnung": 25, "notenplatz": 20},
}
PEOPLE = {
    "jona": "Jona Bergmann", "hannah": "Hannah Reimers", "emil": "Emil",
    "elisabeth": "Elisabeth Winter", "hesse": "Frau Hesse",
}
FIGURE_SOURCES = {
    "jona": ["Jona spielt in Hannahs Kirchenband Klavier und Keyboard."],
    "hannah": [
        "Hannah leitet die Kirchenband und kennt Jona vom gemeinsamen Musizieren.",
        "Hannah hat die Noten vor sich. Walter warnte sie. Den Grund kennt sie nicht.",
        "Sie hat Jona wegen des schwarzen Kabels und des Stücks Anker in der Zeit geschrieben.",
    ],
    "emil": [
        "Emil sucht seine Schwester Lotte, die seit Sonntag vermisst wird.",
        "Er hält einen Stadtplan, auf dem die Krämergasse fehlt.",
    ],
    "elisabeth": [
        "Elisabeth kennt die Buchhandlung, ihre Briefe, ihr Erwachen und Lottes Besuch.",
        "Sie will Lotte helfen. Persönliche Briefe gibt sie nur mit Erlaubnis weiter.",
    ],
    "hesse": ["Frau Hesse ist in der Bäckerei gegenüber der Buchhandlung."],
}
FIGURE_LINES = {
    "jona": ["Spiel den Schluss noch einmal. Ich möchte hören, was in der Pause passiert."],
    "hannah": [
        "Hast du das schwarze Kabel noch?",
        "Die Noten liegen vor mir. Walter hat mich gewarnt. Ich weiß bis heute nicht, warum.",
        "Wer mitspielt, muss wissen, wofür.",
    ],
    "emil": [
        "Meine Schwester Lotte wird seit Sonntag vermisst.",
        "Kannst du mir mal zeigen, wo wir sind?",
    ],
    "elisabeth": ["Den Umschlag dürfen Sie sehen. Der Brief gehört meiner Schwester."],
    "hesse": ["Ich kann von meiner Kasse aus die Tür sehen."],
}
UNINTRODUCED = {"emil": "Junge mit dem Stadtplan", "hesse": "Frau in der Bäckerei", "elisabeth": "Frau in der Buchhandlung"}
INTRODUCTIONS = {"emil": "junge-plan", "hesse": "baeckerei-person", "elisabeth": "laden-person"}
THRESHOLD_TEXT = "An der Innenseite der Schwelle steht die Rückkehrfrist: Samstag, 18 Uhr."
OPENING_PLACES = {"jona": "wohnung", "hannah": "notenplatz", "custom": "gasse"}
OPENING_MESSAGES = {
    "jona": {
        "hannah": "Hannah schreibt wegen „Anker in der Zeit“ und fragt, ob du das schwarze Kabel noch hast.",
    },
}
REPLIES = {
    "acknowledge": "Ich habe dich gehört.",
    "decline": "Darauf lasse ich mich nicht ein.",
    "open": "Das lasse ich erst einmal offen.",
    "accept": "Darüber können wir sprechen.",
    "condition": "Ich brauche noch eine konkrete Absprache.",
}
MINUTES_PER_UNIT = {"minutes": 1, "hours": 60, "days": 1440, "weeks": 10080}
ATTEMPTS = {
    "sound": "Du hörst deinen eigenen Laut.",
    "sketch": "Du beginnst, die sichtbaren Umrisse zu skizzieren.",
    "gesture": "Du setzt zu der Geste an. In deiner Umgebung zeichnet sich noch keine Antwort ab.",
}
QUOTED = re.compile(r'„([^“]+)“|»([^«]+)«|“([^”]+)”|"([^"]+)"|‚([^‘]+)‘')


class Turn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, strict=True)
    request_id: RequestId
    expected_head: Digest | None
    text: str = Field(min_length=1, max_length=2000)
    confirm_contact: str | None = Field(default=None, pattern=r"^[a-f0-9]{32}$")
    confirm_time: str | None = Field(default=None, pattern=r"^[a-f0-9]{32}$")
    confirm_agreement: str | None = Field(default=None, pattern=r"^[a-f0-9]{32}$")


class Intent(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    kind: Literal[
        "speak", "listen", "wait", "inspect", "travel", "clarify", "refuse",
        "confirm_proposal", "propose_contact", "invite", "attempt",
    ]
    target: str | None = None
    utterance: str | None = None
    speech_form: Literal["direct", "indirect"] | None = None
    quantity: int | None = Field(default=None, ge=1, le=43200)
    unit: Literal["minutes", "hours", "days", "weeks"] | None = None
    contact_name: str | None = Field(default=None, max_length=80)
    question: str | None = None
    channel: Literal["here", "phone", "message"] | None = None
    purpose: Literal["meet_here", "contact_here", "contact_phone"] | None = None
    attempt_mode: Literal["sound", "sketch", "gesture"] | None = None


def initial_state(variant: Variant) -> dict:
    role = variant.character.role
    return {
        "minute": 0, "play_version": PLAY_VERSION, "place": OPENING_PLACES[role],
        "contacts": {}, "knowledge": {}, "player_knowledge": [],
        "relationships": {}, "agreements": {}, "introduced": [],
        "proposal": None, "known_threshold": False, "last_attempt": None, "last_refusal": None,
        "positions": {"emil": "gasse", "elisabeth": "buchhandlung", "hesse": "gasse"},
        "plan": {
            "emil_search": "offen", "appointment": "offen" if role == "jona" else "entfällt",
            "threshold": "offen",
        },
        "turn": None,
    }


def current_state(variant: Variant, current: dict | None) -> dict:
    if current is None:
        return initial_state(variant)
    if current["initial"].get("play_version") != PLAY_VERSION:
        raise HTTPException(409, "Dieser vorhandene Spielstand braucht seine bisherige Fassung.")
    return current["state"]


def local_figures(state: dict, role: str) -> dict:
    figures = {
        key: PEOPLE[key] if key in state["introduced"] else UNINTRODUCED[key]
        for key, place in state["positions"].items()
        if place == state["place"]
    }
    figures.update({
        key: contact["name"] for key, contact in state["contacts"].items()
        if contact["place"] == state["place"]
    })
    figures.pop(role, None)
    return figures


def channels(state: dict, role: str) -> dict:
    # Die bestehenden Bandkontakte erlauben einen Anruf, keine stillen Mithörer.
    phone = {"jona": "hannah", "hannah": "jona"}.get(role)
    available = {phone: PEOPLE[phone]} if phone else {}
    available.update({
        key: contact["name"] for key, contact in state["contacts"].items() if contact.get("phone")
    })
    return available


def message_senders(role: str) -> dict:
    return {target: PEOPLE[target] for target in OPENING_MESSAGES.get(role, {})}


def time_label(role: str, minute: int) -> str:
    if role == "jona":
        days, offset = divmod(6 * 60 + 42 + minute, 1440)
        hour, rest = divmod(offset, 60)
        return f"Tag {days + 1} · {hour:02}:{rest:02} Uhr"
    return f"Seit dem Einstieg · {duration_label(minute)}"


def duration_label(duration: int) -> str:
    parts = []
    for divisor, one, many in [(1440, "Tag", "Tage"), (60, "Stunde", "Stunden"), (1, "Minute", "Minuten")]:
        quantity, duration = divmod(duration, divisor)
        if quantity:
            parts.append(f"{quantity} {one if quantity == 1 else many}")
    return ", ".join(parts) or "0 Minuten"


def named(items: dict) -> list:
    return [{"id": key, "name": name} for key, name in items.items()]


def visible(state: dict, role: str) -> dict:
    return {
        INTRODUCTIONS.get(key, key): name
        for key, name in local_figures(state, role).items()
    }


def view(variant: Variant, current: dict | None, result: dict | None = None) -> dict:
    state = current_state(variant, current)
    role = variant.character.role
    confirmed = state["turn"] or {"status": "bereit", "text": variant.opening}
    if result:
        confirmed = result
    chronicle = []
    for step in current["steps"] if current else []:
        turn = next((change["after"] for change in step["event"]["changes"] if change["key"] == "turn"), None)
        if turn is None:
            continue
        chronicle.append({
            "text": turn["text"], "input": turn["input"],
            "time_label": time_label(role, step["event"]["minute"]),
        })
    return {
        **{key: value for key, value in confirmed.items() if key != "request_id"},
        "head": current["head"] if current else None,
        "scene": PLACES[state["place"]],
        "visible_figures": named(visible(state, role)),
        "available_contacts": named(channels(state, role)),
        "message_contacts": named(message_senders(role)),
        "elapsed_minutes": state["minute"], "time_label": time_label(role, state["minute"]),
        "chronicle": chronicle,
    }


def recent_statements(statements: list[dict]) -> list[dict]:
    # Ganze Aussagen behalten ihren Sinn, etwa eine Verneinung am Satzende.
    # Das Budget gilt für den serialisierten Verlauf, nicht für die Chronik.
    selected = []
    budget = 1000
    for statement in reversed(statements[-8:]):
        size = len(json.dumps(statement, ensure_ascii=False).encode("utf-8")) + 2
        if size <= budget:
            selected.append(statement)
            budget -= size
    return selected[::-1]


def context(variant: Variant, state: dict) -> dict:
    role = variant.character.role
    reachable = dict(WALKS[state["place"]])
    if role != "jona":
        reachable.pop("wohnung", None)
    if role != "hannah":
        reachable.pop("notenplatz", None)
    places = {key: PLACES[key] for key in reachable}
    if state["place"] == "buchhandlung":
        places["schwelle"] = "Innenseite der Schwelle"
    available = channels(state, role)
    proposal = state["proposal"]
    attempt = state["last_attempt"]
    proposal_utterance = proposal["utterance"] if proposal else ""
    if len(proposal_utterance.encode("utf-8")) > 600:
        proposal_utterance = ""
    return {
        "scene": PLACES[state["place"]],
        "scene_id": state["place"],
        "visible_figures": named(visible(state, role)),
        "places": named(places),
        "contacts": named(available),
        "message_threads": [
            {"id": target, "name": PEOPLE[target], "opening_message": summary}
            for target, summary in OPENING_MESSAGES.get(role, {}).items()
        ],
        "open_proposal": {
            "target": proposal["observable_target"],
            "recipient": proposal["recipient"],
            "utterance": proposal_utterance,
        } if proposal else None,
        "observations": [
            state["turn"]["text"] if state["turn"] else variant.opening,
            *([THRESHOLD_TEXT] if state["known_threshold"] else []),
        ],
        "heard_statements": recent_statements(state["player_knowledge"]),
        "last_attempt": attempt["observed"] if attempt and attempt["place"] == state["place"] else None,
    }


def speaker_label(variant: Variant, target: str, remote: bool) -> str:
    if remote and target in {"jona", "hannah"}:
        return variant.character.name
    return "die anrufende Person" if remote else "die Person vor dir"


def figure_context(variant: Variant, state: dict, target: str, intent: Intent) -> dict:
    own = state["knowledge"].get(target, [])
    remote = intent.channel in {"phone", "message"}
    return {
        "figure": PEOPLE.get(target) or state["contacts"][target]["name"],
        "scene": {"phone": "Telefon", "message": "Schriftliche Nachricht"}.get(intent.channel, PLACES[state["place"]]),
        "received": True,
        "source_facts": FIGURE_SOURCES.get(target, []),
        "available_lines": FIGURE_LINES.get(target, []),
        "own_heard_statements": recent_statements(own),
        "relationship": state["relationships"].get(target, 0),
        "speaker": speaker_label(variant, target, remote),
        "readiness": "Kann über eine offene Absprache sprechen, ohne bereits etwas zu versprechen."
        if intent.kind == "invite" else "Kann antworten oder Abstand halten.",
        "allowed_responses": list(REPLIES) if intent.kind == "invite" else ["acknowledge", "decline", "open"],
    }


def clarify(text: str = "Was genau möchtest du hier versuchen?") -> dict:
    return {"status": "klaerung", "text": text}


def pending(turn: Turn, kind: str, text: str) -> dict:
    statuses = {"contact": "kontakt_bestaetigen", "time": "schutz", "agreement": "absprache_bestaetigen"}
    return {
        "status": statuses[kind],
        f"{kind}_token": uuid4().hex,
        "pending_input": turn.text,
        "text": text,
    }


def contact(variant: Variant, state: dict, intent: Intent, turn: Turn) -> tuple[dict, int]:
    name = " ".join((intent.contact_name or "").split())
    used = {*PEOPLE.values(), variant.character.name}
    folded = name.casefold()
    existing_id = next((
        key for key, info in state["contacts"].items() if info["name"].casefold() == folded
    ), None)
    existing = state["contacts"].get(existing_id)
    if (
        not name or folded not in turn.text.casefold()
        or not any(char.isalpha() for char in name)
        or any(not (char.isalpha() or char in " -'’") for char in name)
        or folded in PEOPLE
        or any(folded == value.casefold() or folded == value.split(" ")[0].casefold() for value in used)
    ):
        return clarify("Welchen neuen Kontakt möchtest du mit Namen festlegen?"), 0
    if existing:
        name = existing["name"]
        place_already_known = intent.purpose == "contact_here" and existing["place"] is not None
        phone_already_known = intent.purpose == "contact_phone" and existing.get("phone")
        if intent.purpose is None or place_already_known or phone_already_known:
            return clarify(f"{name} gehört bereits zu deinen Kontakten. Welche neue Verbindung möchtest du festlegen?"), 0
    if turn.confirm_contact is None:
        message = f"Soll {name} als eigener Kontakt festgelegt werden?"
        if intent.purpose == "contact_here":
            message = f"Soll {name} als eigener Kontakt festgelegt werden und hier anwesend sein?"
        if intent.purpose == "contact_phone":
            message = f"Soll {name} als eigener Kontakt festgelegt werden und für einen späteren Anruf erreichbar sein?"
        return pending(turn, "contact", message), 0
    place = state["place"] if intent.purpose == "contact_here" else (existing or {}).get("place")
    phone = intent.purpose == "contact_phone" or (existing or {}).get("phone", False)
    state["contacts"][existing_id or f"kontakt-{uuid4().hex}"] = {"name": name, "place": place, "phone": phone}
    message = f"{name} gehört jetzt zu deinen Kontakten."
    if intent.purpose == "contact_here":
        message = f"{name} gehört jetzt zu deinen Kontakten und ist hier."
    if intent.purpose == "contact_phone":
        message = f"{name} gehört jetzt zu deinen Kontakten. Du kannst {name} anrufen."
    return {"status": "bestaetigt", "text": message}, 0


def converse(variant: Variant, state: dict, intent: Intent, text: str) -> tuple[dict, int]:
    role = variant.character.role
    written = intent.channel == "message"
    remote = intent.channel in {"phone", "message"}
    recipients = {
        "phone": channels(state, role), "message": message_senders(role),
    }.get(intent.channel, visible(state, role))
    if intent.target not in recipients:
        return clarify("Wen möchtest du erreichen und auf welchem Weg?"), 0
    target = next((key for key, alias in INTRODUCTIONS.items() if alias == intent.target), intent.target)
    spoken = (intent.utterance or "").strip()
    quotes = [next(part for part in match if part) for match in QUOTED.findall(text)]
    if not spoken or spoken not in text or (quotes and not any(spoken in quote for quote in quotes)):
        return clarify("Was möchtest du deinem Gegenüber genau mitteilen?"), 0
    # Aussagen werden als Aussagen mit Quelle abgelegt. Modellparaphrasen erzeugen kein Wissen.
    response = local_model.react(
        spoken, {
            "kind": intent.kind, "utterance": spoken, "purpose": intent.purpose,
            "speech_form": intent.speech_form or "direct",
        },
        figure_context(variant, state, target, intent),
        output_limits={
            "profile": variant.character.profile, "limits": variant.character.limits,
            "romance": variant.character.romance,
        },
    )
    if response is None or response.get("response") not in REPLIES:
        raise ModelUnavailable
    choice = response["response"]
    name = recipients[intent.target]
    heard = state["knowledge"].setdefault(target, [])
    speaker = speaker_label(variant, target, remote)
    statement = {"speaker": speaker, "utterance": spoken, "minute": state["minute"] + int(written)}
    if intent.speech_form == "indirect":
        statement["speech_form"] = "indirect"
    if written:
        statement["channel"] = "message"
    heard.append(statement)
    del heard[:-16]
    relation = state["relationships"].get(target, 0)
    if response.get("tone") == "warm":
        state["relationships"][target] = min(5, relation + 1)
    if response.get("tone") == "guarded":
        state["relationships"][target] = max(-5, relation - 1)

    if intent.kind == "invite" and choice == "accept":
        state["proposal"] = {
            "target": target, "recipient": name, "utterance": spoken, "channel": intent.channel,
            "meet_here": intent.purpose == "meet_here" and not remote,
            "place": state["place"], "observable_target": intent.target,
        }
        return {
            "status": "bestaetigt",
            "text": f"{name} ist zu einer Absprache bereit. Du kannst dein Angebot noch bestätigen oder zurückziehen.",
        }, 1
    if intent.kind == "refuse" and (state["proposal"] or {}).get("target") == target:
        state["proposal"] = None
    line = response.get("dialogue")
    if choice in {"acknowledge", "open"} and line:
        if response.get("introduced") is True and target in INTRODUCTIONS and target not in state["introduced"]:
            state["introduced"].append(target)
        statement = {"from": name, "utterance": line}
        if written:
            statement["channel"] = "message"
        if statement not in state["player_knowledge"]:
            state["player_knowledge"].append(statement)
            del state["player_knowledge"][:-24]
    elif written:
        return {"status": "bestaetigt", "text": f"Du schreibst {name}. Eine Antwort steht noch aus."}, 1
    else:
        line = REPLIES[choice]
    label = f"{name} schreibt" if written else name
    return {"status": "bestaetigt", "text": f"{label}: „{line}“"}, 1


def resolve_proposal(variant: Variant, state: dict, intent: Intent, turn: Turn) -> tuple[dict, int]:
    proposal = state["proposal"]
    if not proposal or (intent.target and intent.target != proposal["observable_target"]):
        return clarify("Welche offene Absprache möchtest du bestätigen?"), 0
    target = proposal["target"]
    role = variant.character.role
    available = {
        "phone": channels(state, role), "message": message_senders(role),
    }.get(proposal["channel"], local_figures(state, role))
    if target not in available:
        return clarify("Das Gegenüber ist gerade nicht erreichbar. Wie möchtest du die Zusage übermitteln?"), 0
    if proposal["meet_here"] and proposal["place"] != state["place"]:
        return clarify("Die offene Absprache betrifft den früheren Ort. Was möchtest du jetzt vereinbaren?"), 0
    if not turn.confirm_agreement:
        message = f"Möchtest du dein Angebot verbindlich bestätigen? Du hast angeboten: „{proposal['utterance']}“"
        return pending(turn, "agreement", message), 0
    # Bestätigt wird die Absprache selbst. Ihre Erfüllung bleibt ein eigener Vorgang.
    state["agreements"][target] = {**proposal, "minute": state["minute"]}
    state["proposal"] = None
    heard = state["knowledge"].setdefault(target, [])
    heard.append({
        "speaker": speaker_label(variant, target, proposal["channel"] in {"phone", "message"}),
        "confirmed_proposal": proposal["utterance"], "minute": state["minute"],
        **({"channel": "message"} if proposal["channel"] == "message" else {}),
    })
    del heard[:-16]
    return {"status": "bestaetigt", "text": "Du bestätigst die Absprache."}, 0


def act(variant: Variant, state: dict, intent: Intent, turn: Turn) -> tuple[dict, int]:
    kind = intent.kind
    if kind == "clarify":
        return clarify(intent.question or "Was genau möchtest du hier versuchen?"), 0
    if kind == "propose_contact":
        return contact(variant, state, intent, turn)
    if kind == "confirm_proposal":
        return resolve_proposal(variant, state, intent, turn)
    if kind == "refuse" and intent.target is None:
        state["last_refusal"] = {"place": state["place"], "input": turn.text}
        return {"status": "bestaetigt", "text": "Du entscheidest dich dagegen und teilst deinen Entschluss nicht mit."}, 0
    if kind in {"speak", "invite", "refuse"}:
        return converse(variant, state, intent, turn.text)
    if kind == "travel":
        paths = {place["id"] for place in context(variant, state)["places"]}
        minutes = WALKS[state["place"]].get(intent.target)
        if intent.target not in paths or minutes is None:
            return clarify("Wohin möchtest du gehen? Von hier aus ist dieser Weg noch nicht belegt."), 0
        state["place"] = intent.target
        return {"status": "bestaetigt", "text": ARRIVALS[intent.target]}, minutes
    if kind in {"wait", "listen"}:
        if kind == "listen" and intent.quantity is None and intent.unit is None:
            return {"status": "bestaetigt", "text": "Du hörst zu."}, 2
        if intent.quantity is None or intent.unit is None:
            return clarify("Welchen Zeitraum meinst du?"), 0
        minutes = intent.quantity * MINUTES_PER_UNIT[intent.unit]
        if minutes > 43200:
            return clarify("Welchen kürzeren Zeitraum möchtest du zuerst spielen?"), 0
        return {"status": "bestaetigt", "text": "Du hörst zu." if kind == "listen" else "Du wartest."}, minutes
    if kind == "attempt":
        if intent.attempt_mode is None:
            return clarify("Welchen konkreten Versuch möchtest du hier machen?"), 0
        state["last_attempt"] = {"place": state["place"], "input": turn.text, "observed": ATTEMPTS[intent.attempt_mode]}
        return {"status": "bestaetigt", "text": ATTEMPTS[intent.attempt_mode]}, 1
    if kind == "inspect":
        if intent.target == "schwelle" and state["place"] == "buchhandlung":
            state["known_threshold"] = True
            return {"status": "bestaetigt", "text": THRESHOLD_TEXT}, 1
        if intent.target is None or intent.target == state["place"]:
            visible = list(local_figures(state, variant.character.role).values())
            if visible:
                detail = f"Hier siehst du: {', '.join(visible)}."
            else:
                detail = f"Du siehst dich um: {PLACES[state['place']]}."
            return {"status": "bestaetigt", "text": detail}, 1
        return clarify("Was genau möchtest du hier betrachten?"), 0
    return clarify(), 0


def opportunity(variant: Variant, before: dict, state: dict, next_minute: int) -> tuple[str | None, bool]:
    role = variant.character.role
    # Bei einer ungenauen Anfangsuhr halten wir am frühestmöglichen Termin an.
    # Dienstagvormittag liegt der Einstieg vor 12 Uhr, daher mindestens 4 Tage + 6 Stunden.
    threshold = 6438 if role == "jona" else 6120
    if before["known_threshold"] and before["minute"] <= threshold <= next_minute:
        return "Die bekannte Rückkehrfrist liegt an oder vor dem Ende dieses Zeitsprungs. Wie möchtest du mit der offenen Entscheidung umgehen?", True
    if state["plan"]["appointment"] == "offen":
        walk = {"wohnung": 25, "gasse": 10, "buchhandlung": 11, "musikschule": 0}
        could_arrive = before["minute"] + walk[before["place"]] <= 48
        if could_arrive and next_minute + walk[state["place"]] > 48 and state["place"] != "musikschule":
            return "Nach diesem Schritt bleibt womöglich keine Zeit mehr für den Weg zum Termin um 7:30 Uhr. Möchtest du ihn trotzdem ausführen?", False
        if state["place"] == "musikschule" and next_minute > 48:
            return "Für den Termin um 7:30 Uhr kämst du zu spät an. Möchtest du trotzdem losgehen?", False
    return None, False


def advance_plan(before: dict, state: dict, minute: int) -> tuple[list[str], list[dict]]:
    observations = []
    occurrences = []
    plan = state["plan"]
    # Emil sucht selbständig weiter. Ein konkretes bestätigtes Gespräch vor Ort
    # schafft ein neues Zeitfenster, eine Einladung allein verschiebt nichts.
    agreement = state["agreements"].get("emil")
    search_minute = 30
    if agreement and agreement["meet_here"] and agreement["place"] == "gasse":
        search_minute = max(search_minute, agreement["minute"] + 15)
    if plan["emil_search"] == "offen" and minute >= search_minute:
        state["positions"]["emil"] = "buchhandlung"
        plan["emil_search"] = "angekommen"
        occurrences.append({
            "minute": search_minute, "place": "buchhandlung",
            "plan": {"emil_search": "angekommen"}, "positions": {"emil": "buchhandlung"},
        })
        if before["place"] == state["place"] and state["place"] == "gasse":
            label = local_figures(before, "custom").get("emil")
            observations.append(f"{label} geht in die Buchhandlung.")
        if before["place"] == state["place"] and state["place"] == "buchhandlung":
            label = PEOPLE["emil"] if "emil" in state["introduced"] else UNINTRODUCED["emil"]
            observations.append(f"{label} kommt herein.")
    if plan["appointment"] == "offen" and (minute >= 48 or state["place"] == "musikschule"):
        plan["appointment"] = "erreicht" if state["place"] == "musikschule" and minute <= 48 else "verstrichen"
        if plan["appointment"] == "verstrichen":
            occurrences.append({
                "minute": 48, "place": "musikschule",
                "plan": {"appointment": "verstrichen"}, "positions": {},
            })
            observations.append("Dein Termin in der Musikschule ist verstrichen.")
    return observations, sorted(occurrences, key=lambda event: event["minute"])


class ModelUnavailable(Exception):
    """Der Modellvorschlag ist momentan nicht verfügbar."""


def preview(variant: Variant, before: dict, turn: Turn, restored_intent: dict | None) -> tuple[dict, Intent, dict, list]:
    action = restored_intent or local_model.interpret_intent(turn.text, context(variant, before))
    try:
        intent = Intent.model_validate(action)
    except ValueError as error:
        raise ModelUnavailable from error
    # Der Vorzustand wird für ein mögliches Schutzhalten und den Journal-DIFF gebraucht.
    state = json.loads(json.dumps(before))
    result, duration = act(variant, state, intent, turn)
    if result["status"] != "bestaetigt":
        if result["status"] == "klaerung":
            result["pending_input"] = turn.text
        return result, intent, before, []
    minute = before["minute"] + duration
    if duration:
        warning, irreversible = opportunity(variant, before, state, minute)
        if warning and irreversible:
            return {"status": "schutz", "text": warning}, intent, before, []
        if turn.confirm_time is None and (warning or duration >= 60):
            interval = duration_label(duration)
            estimate = f"Soll die Spielzeit hier um {interval} vorrücken?"
            message = f"{warning} Der Zeitsprung umfasst {interval}." if warning else estimate
            return pending(turn, "time", message), intent, before, []
    observations, occurrences = advance_plan(before, state, minute)
    result["text"] = " ".join([result["text"], *observations])
    result["input"] = turn.text
    result["request_id"] = turn.request_id
    state["minute"] = minute
    state["turn"] = result
    return result, intent, state, occurrences


def receipts(db) -> None:
    db.execute("""
        CREATE TABLE IF NOT EXISTS play_receipts (
            variant TEXT NOT NULL REFERENCES variants(id),
            request_id TEXT NOT NULL,
            digest TEXT NOT NULL,
            head TEXT,
            result TEXT NOT NULL,
            intent TEXT,
            token TEXT UNIQUE,
            PRIMARY KEY (variant, request_id)
        )
    """)


def token_intent(db, variant_id: str, turn: Turn) -> dict | None:
    confirmations = {
        key: token for key, token in {
            "contact_token": turn.confirm_contact, "time_token": turn.confirm_time,
            "agreement_token": turn.confirm_agreement,
        }.items() if token
    }
    if len(confirmations) > 1:
        raise HTTPException(422, "Bestätige bitte jeweils eine offene Entscheidung.")
    if not confirmations:
        return None
    key, token = next(iter(confirmations.items()))
    row = db.execute(
        "SELECT result, intent FROM play_receipts WHERE variant = ? AND token = ? AND head IS ?",
        (variant_id, token, turn.expected_head),
    ).fetchone()
    if row:
        result = json.loads(row["result"])
        if result.get(key) == token and result.get("pending_input") == turn.text:
            return json.loads(row["intent"])
    raise HTTPException(409, "Die offene Entscheidung passt nicht mehr zum aktuellen Zug.")


def find_receipt(db, variant_id: str, turn: Turn, digest: str, current: dict | None) -> tuple[dict, dict | None] | None:
    receipt = db.execute(
        "SELECT digest, head, result FROM play_receipts WHERE variant = ? AND request_id = ?",
        (variant_id, turn.request_id),
    ).fetchone()
    if not receipt:
        return None
    if receipt["digest"] != digest:
        raise HTTPException(409, "Diese Auftragskennung gehört bereits zu einem anderen Zug.")
    at_head = None
    if receipt["head"] is not None:
        if current and current["head"] == receipt["head"]:
            at_head = current
        elif current:
            state = current["initial"].copy()
            steps = []
            for step in current["steps"]:
                steps.append(step)
                event = step["event"]
                state["minute"] = event["minute"]
                state.update({change["key"]: change["after"] for change in event["changes"]})
                if step["head"] == receipt["head"]:
                    at_head = {**current, "steps": steps, "state": state, "head": step["head"]}
                    break
        if at_head is None:
            raise journal.JournalError("Der zugehörige bestätigte Zug fehlt.")
    return json.loads(receipt["result"]), at_head


def check_head(current: dict | None, expected: str | None) -> None:
    if (current["head"] if current else None) != expected:
        raise HTTPException(409, "Der Spielstand hat sich geändert. Lade die aktuelle Szene.")


def delta(before: dict, after: dict) -> list:
    return [
        {"key": key, "before": value, "after": after[key]}
        for key, value in before.items() if key != "minute" and value != after[key]
    ]


def append_turn(
    db, run_id: str, origin: dict, current: dict | None, before: dict, after: dict,
    turn: Turn, intent: Intent, occurrences: list,
) -> dict:
    cause = current["steps"][-1]["event"]["id"] if current else "seed"
    head = current["head"] if current else journal.create(db, run_id, origin, before)["head"]
    written = intent.channel == "message" or (
        intent.kind == "confirm_proposal" and (before["proposal"] or {}).get("channel") == "message"
    )
    if written:
        event_id = uuid4().hex
        sent = journal.append(db, run_id, head, f"@message-sent:{event_id}", {
            "id": event_id, "minute": before["minute"], "place": before["place"],
            "causes": [cause], "changes": [],
        })
        head, cause = sent["head"], event_id
    for occurrence in occurrences:
        interim = {
            **before, "plan": {**before["plan"], **occurrence["plan"]},
            "positions": {**before["positions"], **occurrence["positions"]},
        }
        event_id = uuid4().hex
        event = {
            "id": event_id, "minute": occurrence["minute"], "place": occurrence["place"],
            "causes": [cause, "seed"] if cause != "seed" else ["seed"], "changes": delta(before, interim),
        }
        scheduled = journal.append(db, run_id, head, f"@plan:{event_id}", event)
        head, cause, before = scheduled["head"], event_id, scheduled["state"]
    if written:
        event_id = uuid4().hex
        received = journal.append(db, run_id, head, f"@message-delivered:{event_id}", {
            "id": event_id, "minute": after["minute"], "place": after["place"],
            "causes": [cause], "changes": delta(before, {**before, "knowledge": after["knowledge"]}),
        })
        head, cause, before = received["head"], event_id, received["state"]
    event = {
        "id": uuid4().hex, "minute": after["minute"], "place": after["place"],
        "causes": [cause], "changes": delta(before, after),
    }
    return journal.append(db, run_id, head, turn.request_id, event)


def play_router(library: Library, story_view=None) -> APIRouter:
    router = APIRouter(prefix="/api/variants")

    def snapshot(db, variant_id):
        variant, run_id, origin, current = library.play_snapshot(db, variant_id)
        state = current_state(variant, current)
        if origin["work_digest"] != library.work_digest:
            raise HTTPException(409, "Diese gespeicherte Werkfassung ist für das freie Spiel nicht freigegeben.")
        receipts(db)
        return variant, run_id, origin, current, state

    @router.get("/{variant_id}/play")
    def load(variant_id: VariantId, response: Response):
        response.headers["Cache-Control"] = "no-store"
        with library.transaction() as db:
            if story_view and (result := story_view(db, variant_id)):
                return result
            variant, _, _, current, _ = snapshot(db, variant_id)
            last = db.execute(
                "SELECT result FROM play_receipts WHERE variant = ? AND head IS ? ORDER BY rowid DESC LIMIT 1",
                (variant_id, current["head"] if current else None),
            ).fetchone()
            return view(variant, current, json.loads(last["result"]) if last else None)

    @router.post("/{variant_id}/play")
    def move(variant_id: VariantId, turn: Turn, response: Response):
        response.headers["Cache-Control"] = "no-store"
        digest = sha256(turn.model_dump_json().encode()).hexdigest()
        with library.transaction() as db:
            if story_view and story_view(db, variant_id):
                raise HTTPException(409, "Dieser Spielstand wird im Erzählmodus gespielt. Lade die Szene neu.")
            variant, run_id, origin, current, before = snapshot(db, variant_id)
            previous = find_receipt(db, variant_id, turn, digest, current)
            if previous:
                return view(variant, previous[1], previous[0])
            check_head(current, turn.expected_head)
            restored_intent = token_intent(db, variant_id, turn)

        # Kein Datenbankschloss während eines potenziell langsamen Modellaufrufs.
        result, intent, after, occurrences = preview(variant, before, turn, restored_intent)

        with library.transaction() as db:
            variant, run_id, origin, current, _ = snapshot(db, variant_id)
            previous = find_receipt(db, variant_id, turn, digest, current)
            if previous:
                return view(variant, previous[1], previous[0])
            check_head(current, turn.expected_head)
            if result["status"] == "bestaetigt":
                current = append_turn(db, run_id, origin, current, before, after, turn, intent, occurrences)
            token = result.get("contact_token") or result.get("time_token") or result.get("agreement_token")
            db.execute(
                "INSERT INTO play_receipts VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    variant_id, turn.request_id, digest, current["head"] if current else None,
                    json.dumps(result), intent.model_dump_json() if token else None, token,
                ),
            )
            return view(variant, current, result)

    return router
