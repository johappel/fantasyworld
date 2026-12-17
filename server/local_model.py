"""Knappe, unverbindliche Modellvorschläge vom lokalen Ollama-Dienst."""

import http.client
import json
import re
from contextlib import closing
from pathlib import Path


MODEL = "granite4.2:8b"
# Identität der geprüften lokalen Gewichte. Ein anderer Tag oder Alias bleibt aus.
MODEL_DIGEST = "f586c02fdecdf151b656207c339aa003997345774a41768bac1fd6d2fb85913b"
PROMPTS = Path(__file__).with_name("prompts")
MAX_BODY = 128 * 1024
MAX_INPUT = 8 * 1024
CHAT_TIMEOUT = 25

INTENT_KINDS = (
    "speak", "listen", "wait", "inspect", "travel", "clarify", "refuse",
    "confirm_proposal", "propose_contact", "invite", "attempt",
)
RESPONSES = ("acknowledge", "decline", "open", "accept", "condition")
TONES = ("warm", "neutral", "guarded")


def _object_schema(properties):
    return {
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False,
    }


def _optional_text(limit):
    return {"type": ["string", "null"], "minLength": 1, "maxLength": limit}


INTENT_SCHEMA = _object_schema({
    "kind": {"type": "string", "enum": list(INTENT_KINDS)},
    "target": _optional_text(120),
    "channel": {"type": ["string", "null"], "enum": ["here", "phone", "message", None]},
    "purpose": {"type": ["string", "null"], "enum": ["meet_here", "contact_here", "contact_phone", None]},
    "attempt_mode": {"type": ["string", "null"], "enum": ["sound", "sketch", "gesture", None]},
    "utterance": _optional_text(600),
    "speech_form": {"type": ["string", "null"], "enum": ["direct", "indirect", None]},
    "quantity": {"type": ["integer", "null"], "minimum": 1, "maximum": 43200},
    "unit": {"type": ["string", "null"], "enum": ["minutes", "hours", "days", "weeks", None]},
    "contact_name": _optional_text(80),
    "question": _optional_text(240),
})
REACTION_SCHEMA = _object_schema({
    "dialogue": {"type": "string", "minLength": 1, "maxLength": 240},
    "response": {"type": "string", "enum": ["acknowledge", "open"]},
    "tone": {"type": "string", "enum": list(TONES)},
    "introduced": {"type": "boolean"},
})
REVIEW_SCHEMA = _object_schema({
    "approved": {"type": "boolean"},
})


def _ollama(method, path, body=None, *, timeout):
    # Direkte HTTP-Verbindung umgeht Umgebungs-Proxys und folgt keinen Weiterleitungen.
    with closing(http.client.HTTPConnection("127.0.0.1", 11434, timeout=timeout)) as connection:
        connection.request(method, path, body=body, headers={"Content-Type": "application/json"})
        with connection.getresponse() as response:
            if response.status != 200:
                return None
            raw = response.read(MAX_BODY + 1)
            if len(raw) > MAX_BODY:
                return None
            result = json.loads(raw)
            return result if isinstance(result, dict) else None


def _local_model_present():
    result = _ollama("GET", "/api/tags", timeout=1)
    if result is None or not isinstance(result.get("models"), list):
        return False
    return any(
        isinstance(entry, dict)
        and entry.get("name") == MODEL
        and entry.get("digest") == MODEL_DIGEST
        and not entry.get("remote_host")
        and not entry.get("remote_model")
        for entry in result["models"]
    )


def _valid_value(value, rule):
    if "enum" in rule:
        return value in rule["enum"]
    if rule["type"] == "boolean":
        return type(value) is bool
    if value is None:
        return "null" in rule["type"]
    if "integer" in rule["type"]:
        return type(value) is int and rule["minimum"] <= value <= rule["maximum"]
    return (
        isinstance(value, str)
        and bool(value.strip())
        and len(value) <= rule["maxLength"]
        and value.isprintable()
    )


def _propose(prompt_name, schema, data):
    try:
        content = json.dumps(data, ensure_ascii=False, allow_nan=False)
        if len(content.encode("utf-8")) > MAX_INPUT or not _local_model_present():
            return None
        prompt = PROMPTS.joinpath(prompt_name).read_text(encoding="utf-8")
        body = json.dumps({
            "model": MODEL,
            "stream": False,
            "think": False,
            "format": schema,
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": content},
            ],
            "options": {"temperature": 0, "num_ctx": 4096, "num_predict": 200},
        }, ensure_ascii=False).encode("utf-8")
        reply = _ollama("POST", "/api/chat", body, timeout=CHAT_TIMEOUT)
        if not reply or reply.get("model") != MODEL or reply.get("done") is not True:
            return None
        message = reply.get("message")
        if not isinstance(message, dict) or message.get("role") != "assistant":
            return None
        if reply.get("done_reason") != "stop" or message.get("tool_calls"):
            return None
        proposal = json.loads(message.get("content"))
    except (OSError, ValueError, TypeError, RecursionError, http.client.HTTPException):
        return None
    properties = schema["properties"]
    if not isinstance(proposal, dict) or proposal.keys() != properties.keys():
        return None
    if not all(_valid_value(proposal[key], rule) for key, rule in properties.items()):
        return None
    return proposal


def interpret_intent(action: str, context: dict) -> dict | None:
    """Deutet die Spielereingabe anhand des sichtbaren Ausschnitts."""
    proposal = _propose("absicht.v3.txt", INTENT_SCHEMA, {"action": action, "context": context})
    if proposal and proposal["utterance"] and proposal["utterance"] not in action:
        proposal["utterance"] = None
    return proposal


def react(action: str, intent: dict, context: dict, *, output_limits: dict | None = None) -> dict | None:
    """Schlägt eine Reaktion anhand des Wissens genau eines Empfängers vor."""
    if context.get("received") is not True:
        return None
    schema = REACTION_SCHEMA
    if intent.get("kind") == "invite":
        choices = context.get("allowed_responses", [])
        properties = REACTION_SCHEMA["properties"] | {
            "dialogue": _optional_text(240),
            "response": {"type": "string", "enum": [
                choice for choice in RESPONSES if choice in ("acknowledge", "open") or choice in choices
            ]},
        }
        schema = _object_schema(properties)
    proposal = _propose("figur.v4.txt", schema, {
        "action": action,
        "intent": intent,
        "context": context,
    })
    if not proposal:
        return None
    review = None
    if proposal["dialogue"] and proposal["response"] in ("acknowledge", "open"):
        review = _propose("dialogpruefung.v3.txt", REVIEW_SCHEMA, {
            "action": action,
            "context": context,
            "dialogue": proposal["dialogue"],
            "output_limits": output_limits or {},
        })
    if not review or not review["approved"]:
        proposal["dialogue"] = None
        proposal["introduced"] = False
    else:
        name = context.get("figure")
        proposal["introduced"] = (
            proposal["introduced"]
            and isinstance(name, str) and bool(name)
            and bool(re.match(
                rf"(?:ich heiße|ich bin|mein name ist) {re.escape(name)}(?=$|[.,!])",
                proposal["dialogue"],
                re.IGNORECASE,
            ))
        )
    return proposal
