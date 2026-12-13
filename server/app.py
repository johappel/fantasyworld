"""Weboberfläche und JSON-API (FastAPI). Start: python3 -m uvicorn server.app:app

Umgebung: FANTASY_KANON (Start-Kanon), FANTASY_STATE (Spielstand), FANTASY_SEED,
FANTASY_LLM / ANTHROPIC_API_KEY / FANTASY_MODEL (siehe narrator/llm.py).
"""
from __future__ import annotations

import os
import threading
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from engine.story import prepare
from engine.kanon import Kanon, KanonFehler
from engine.spiel import Spiel, SpielFehler
from narrator.erzaehler import PROMPT_VERSION, Erzaehler, StoryNarrator
from narrator.llm import Sprachmodell, waehle_modell

ROOT = Path(__file__).resolve().parent.parent


class WahlEin(BaseModel):
    option_id: str | None = None
    auto: bool = False


class RueckkehrEin(BaseModel):
    tage: int


def erzeuge_app(kanon_pfad: str | Path | None = None, state_pfad: str | Path | None = None,
                modell: Sprachmodell | None = None, seed: int | None = None, continuous: bool = False) -> FastAPI:
    kanon_pfad = Path(kanon_pfad or os.environ.get("FANTASY_KANON", ROOT / "canon/examples/abende_kolmsfurt.json"))
    filename = "story-v2.json" if continuous else "spielstand.json"
    state_pfad = Path(state_pfad or os.environ.get("FANTASY_STATE", ROOT / "var" / filename))
    seed = seed if seed is not None else int(os.environ.get("FANTASY_SEED", "1"))
    erzaehler = (StoryNarrator if continuous else Erzaehler)(modell or waehle_modell())
    sperre = threading.Lock()
    app = FastAPI(title="Endlose Geschichtenwelt (Prototyp)")
    halter: dict[str, Spiel] = {}

    def neues_spiel() -> Spiel:
        s = Spiel(Kanon.laden(kanon_pfad), erzaehler, seed, state_pfad)
        if continuous:
            prepare(s.kanon)
            s.sitzung["version"] = 2
        s.speichern()
        return s

    def spiel() -> Spiel:
        if "s" not in halter:
            halter["s"] = Spiel.laden(state_pfad, erzaehler) if state_pfad.exists() else neues_spiel()
            if (halter["s"].sitzung.get("version") == 2) != continuous:
                halter.clear()
                raise SpielFehler("Anderer Prototyp. Bitte getrennte Spielstände verwenden.")
        return halter["s"]

    def antwort(s: Spiel) -> dict:
        return s.zustand() | {"erzaehler": erzaehler.modell.name, "prompt": "v2" if continuous else PROMPT_VERSION}

    @app.exception_handler(SpielFehler)
    async def _spielfehler(_, e: SpielFehler):
        return JSONResponse({"detail": str(e)}, status_code=409)

    @app.exception_handler(KanonFehler)
    async def _kanonfehler(_, e: KanonFehler):
        return JSONResponse({"detail": f"Kanon: {e}"}, status_code=422)

    @app.get("/api/zustand")
    def zustand():
        with sperre:
            return antwort(spiel())

    @app.post("/api/neu")
    def neu():
        with sperre:
            if state_pfad.exists():
                spiel()  # Auch vor dem Zurücksetzen die Version prüfen.
            halter["s"] = neues_spiel()
            return antwort(halter["s"])

    @app.post("/api/szene")
    def szene():
        with sperre:
            s = spiel()
            s.naechste_szene()
            return antwort(s) | {"welt_ruht": s.sitzung["phase"] == "ruhe" and s.sitzung["szene"] is None}

    @app.post("/api/wahl")
    def wahl(ein: WahlEin):
        with sperre:
            s = spiel()
            return s.waehle(ein.option_id, ein.auto) | {"zustand": antwort(s)}

    @app.post("/api/pause")
    def pause():
        with sperre:
            s = spiel()
            s.pausieren()
            return antwort(s)

    @app.post("/api/rueckkehr")
    def rueckkehr(ein: RueckkehrEin):
        if ein.tage < 0 or ein.tage > 3650:
            raise HTTPException(422, "tage muss zwischen 0 und 3650 liegen")
        with sperre:
            s = spiel()
            s.rueckkehr(ein.tage)
            return antwort(s)

    @app.get("/api/chronik")
    def chronik():
        with sperre:
            return spiel().kanon.chronik()

    app.mount("/", StaticFiles(directory=ROOT / "web", html=True), name="web")
    return app


app = erzeuge_app(continuous=os.getenv("FANTASY_VERSION") == "2")
