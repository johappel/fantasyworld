"""Zugang zum externen Sprachmodell über OpenRouter. Nur Standardbibliothek.

Der Schlüssel kommt ausschließlich aus OPENROUTER_API_KEY. Er wird weder ausgegeben noch
gespeichert, und Antworttexte des Dienstes werden bei Fehlern verworfen.
"""
import http.client
import json
import os
from contextlib import closing
from pathlib import Path

HOST = "openrouter.ai"
PATH = "/api/v1/chat/completions"
DEFAULT_MODEL = "deepseek/deepseek-v4.1-flash-1214"
# Fester Anbieter nur für die Vorgabe, so wie er in der Erzählprobe gemessen wurde.
DEFAULT_PROVIDER = "deepinfra/fp8"
TIMEOUT = 30
MAX_BODY = 1024 * 1024
PROMPTS = Path(__file__).with_name("prompts")


class Unavailable(Exception):
    """Kein brauchbarer Modellvorschlag. Die Meldung ist für Spielende bestimmt."""


MISSING_KEY = (
    "Für das Erzählen fehlt der Schlüssel. Setze die Umgebungsvariable OPENROUTER_API_KEY "
    "und starte den Server neu."
)
FAILED = "Das Erzählmodell hat gerade nicht brauchbar geantwortet. Es ist keine Spielzeit vergangen."


def key_missing() -> bool:
    return not os.getenv("OPENROUTER_API_KEY", "").strip()


def _payload(prompt: str, request: dict, schema: dict) -> dict:
    model = os.getenv("FANTASY_STORY_MODEL", "").strip() or DEFAULT_MODEL
    provider = os.getenv("FANTASY_STORY_PROVIDER", "").strip()
    if not provider and model == DEFAULT_MODEL:
        provider = DEFAULT_PROVIDER
    routing = {"require_parameters": True, "data_collection": "deny"}
    if provider:
        routing.update(order=[provider], only=[provider], allow_fallbacks=False)
    return {
        "model": model,
        "messages": [
            {"role": "system", "content": (PROMPTS / prompt).read_text(encoding="utf-8")},
            {"role": "user", "content": json.dumps(request, ensure_ascii=False)},
        ],
        "response_format": {"type": "json_schema", "json_schema": {"name": "zug", "strict": True, "schema": schema}},
        "reasoning": {"effort": "none"},
        "max_tokens": 1500,
        "provider": routing,
    }


def post(key: str, payload: dict) -> tuple[int, str]:
    # Direkte Verbindung: keine Umgebungs-Proxys, keine Weiterleitungen.
    with closing(http.client.HTTPSConnection(HOST, timeout=TIMEOUT)) as connection:
        connection.request("POST", PATH, body=json.dumps(payload).encode("utf-8"), headers={
            "Authorization": f"Bearer {key}", "Content-Type": "application/json",
        })
        with connection.getresponse() as response:
            return response.status, response.read(MAX_BODY).decode("utf-8", errors="replace")


def complete(prompt: str, request: dict, schema: dict, validate):
    """Holt eine geprüfte Antwort. Bei unbrauchbarer Antwort folgt genau ein zweiter Versuch."""
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise Unavailable(MISSING_KEY)
    payload = _payload(prompt, request, schema)
    for _ in range(2):
        try:
            status, raw = post(key, payload)
            if status in (401, 402, 403):
                # Ein zweiter Versuch ändert daran nichts.
                raise Unavailable(
                    "OpenRouter hat die Anfrage abgelehnt. Prüfe Schlüssel und Guthaben. "
                    "Es ist keine Spielzeit vergangen."
                )
            if status != 200:
                continue
            return validate(json.loads(json.loads(raw)["choices"][0]["message"]["content"]))
        except (OSError, http.client.HTTPException, ValueError, KeyError, IndexError, TypeError):
            continue
    raise Unavailable(FAILED)
