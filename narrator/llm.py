"""Austauschbare Anbindung des Sprachmodells.

Standard ist die Claude API (ANTHROPIC_API_KEY). Ohne Schlüssel läuft der Mock-Modus:
deterministisch, ohne Netz, für Tests und Demo. Schlüssel gehören in die Umgebung, nie ins Repo.

Umgebung:
  FANTASY_LLM     auto (Standard) | claude | mock
  ANTHROPIC_API_KEY, FANTASY_MODEL (Standard claude-sonnet-5-5), ANTHROPIC_BASE_URL (optional)
"""
from __future__ import annotations

import json
import os
from typing import Protocol

import httpx

STANDARD_MODELL = "claude-sonnet-5-5"


class ModellFehler(Exception):
    """Das Sprachmodell war nicht erreichbar oder antwortete unbrauchbar."""


class Sprachmodell(Protocol):
    name: str

    def antworte(self, system: str, nutzer: str, daten: dict) -> str:
        """Gibt den Rohtext der Antwort zurück. `daten` ist strukturiert und nur für den Mock gedacht."""


class ClaudeModell:
    def __init__(self, api_key: str, modell: str | None = None, base_url: str | None = None, timeout: float = 90.0):
        self.api_key = api_key
        self.modell = modell or os.environ.get("FANTASY_MODEL", STANDARD_MODELL)
        self.base_url = (base_url or os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com")).rstrip("/")
        self.timeout = timeout
        self.name = f"claude:{self.modell}"

    def antworte(self, system: str, nutzer: str, daten: dict) -> str:
        try:
            r = httpx.post(
                f"{self.base_url}/v1/messages",
                headers={"x-api-key": self.api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
                json={"model": self.modell, "max_tokens": 1500, "system": system,
                      "messages": [{"role": "user", "content": nutzer}]},
                timeout=self.timeout,
            )
            r.raise_for_status()
            teile = r.json().get("content", [])
            return "".join(t.get("text", "") for t in teile if t.get("type") == "text")
        except (httpx.HTTPError, ValueError) as e:
            raise ModellFehler(f"Claude API: {type(e).__name__}") from e  # keine Details, kein Schlüssel im Log


class MockModell:
    """Erzählt aus den Kartendaten selbst: kein Netz, immer gleiche Antwort."""

    name = "mock"

    def antworte(self, system: str, nutzer: str, daten: dict) -> str:
        modus = daten.get("modus", "szene")
        if modus == "story":
            from .offline import tell
            return json.dumps(tell(daten), ensure_ascii=False)
        if modus == "szene":
            pflicht = daten.get("pflicht", [])
            teile = [daten.get("beschreibung", "")] + [p.rstrip(".") + "." for p in pflicht]
            text = " ".join(t for t in teile if t)
            return json.dumps({"erzaehlung": text, "pflicht_erfuellt": list(range(len(pflicht))), "vorschlaege": []},
                              ensure_ascii=False)
        if modus == "ausgang":
            teile = [daten.get("reaktion", ""), daten.get("hinweis", "")]
            return json.dumps({"erzaehlung": " ".join(t for t in teile if t), "vorschlaege": []}, ensure_ascii=False)
        if modus == "rueckblick":
            tage = daten.get("tage", 0)
            zeilen = [f"Inzwischen sind {tage} Tage vergangen."] + [f"{t}." for t in daten.get("titel", [])]
            return json.dumps({"erzaehlung": " ".join(zeilen), "vorschlaege": []}, ensure_ascii=False)
        raise ModellFehler(f"Mock kennt Modus {modus!r} nicht")


def waehle_modell() -> Sprachmodell:
    art = os.environ.get("FANTASY_LLM", "auto").lower()
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    if art == "mock" or (art == "auto" and not key):
        return MockModell()
    if not key:
        raise ModellFehler("FANTASY_LLM=claude, aber ANTHROPIC_API_KEY ist nicht gesetzt")
    return ClaudeModell(key)
