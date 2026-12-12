"""Weitergabe: Wirkungen einer Karte oder Wahl an die Betroffenen schreiben.

Jede Änderung geschieht im Namen eines Ereignisses: Eigenschaften werden geändert, ein History-Eintrag
mit Verweis auf das Ereignis wird angelegt, abhängige Einträge werden benachrichtigt.
"""
from __future__ import annotations

from .kanon import Kanon, KanonFehler

GESPERRT = {"id", "typ", "history", "von", "zu", "wirkungen", "traeger"}
GRENZEN = {"vertrauen": (-5, 5), "pegel": (0, 1), "staerke": (0, 1)}


def _pfad(ziel: dict, feld: str, anlegen: bool):
    teile = feld.split(".")
    if teile[0] in GESPERRT:
        raise KanonFehler(f"Feld {teile[0]!r} ist geschützt")
    d = ziel
    for t in teile[:-1]:
        if t not in d:
            if not anlegen:
                return None, teile[-1]
            d[t] = {}
        d = d[t]
        if not isinstance(d, dict):
            raise KanonFehler(f"{feld}: kein Objekt")
    return d, teile[-1]


def _begrenze(feld: str, wert: float) -> float:
    for schluessel, (lo, hi) in GRENZEN.items():
        if schluessel in feld.split("."):
            return max(lo, min(hi, wert))
    return wert


def wende_an(kanon: Kanon, w: dict, ereignis_id: str, anwesend: set[str]) -> str:
    """Wendet eine Wirkung an und gibt eine kurze Beschreibung für die Chronik zurück."""
    op = w.get("op", "history")
    if not kanon.hat(w["ziel"]) or (w["ziel"] == "kanon" and op != "sicht_neu"):
        raise KanonFehler(f"Wirkung auf unbekannte id {w['ziel']}")

    if op == "history":
        return w.get("aenderung") or f"{w['ziel']}: vermerkt"

    if op == "sicht_neu":
        traeger = w["ziel"]
        if traeger != "kanon" and traeger not in anwesend:
            raise KanonFehler(f"{traeger} weiß nichts davon: nicht anwesend (Invariante: keine Figur weiß, was sie nicht erlebt)")
        wert = dict(w["wert"])
        wert.setdefault("art", "glaube")
        sicht = {"id": kanon.neue_id(f"s_{ereignis_id}"), "traeger": traeger, **wert, "herkunft_ereignis": ereignis_id}
        sicht.setdefault("herkunft", "gesehen")
        kanon.fuege_ein("sichten", sicht)
        kanon.vermerke(sicht["id"], ereignis_id)
        return f"{kanon.kurzname(traeger)}: {sicht['art']} „{sicht['inhalt']}“"

    ziel = kanon.get(w["ziel"])
    if op == "erinnerung":
        feld = "erinnerungen" if "von" in ziel else None
        if feld:
            ziel.setdefault("erinnerungen", []).append(w["wert"])
        else:
            ziel.setdefault("profil", {}).setdefault("praegende_erlebnisse", []).append(w["wert"])
        kanon.vermerke(w["ziel"], ereignis_id)
        return f"Erinnerung bei {kanon.name(w['ziel'])}: „{w['wert']}“"

    if op in ("delta", "setze"):
        d, schluessel = _pfad(ziel, w["feld"], anlegen=op == "setze")
        if d is None:
            raise KanonFehler(f"{w['ziel']}: Feld {w['feld']} fehlt")
        if op == "delta":
            alt = d.get(schluessel, 0)
            if not isinstance(alt, (int, float)) or isinstance(alt, bool):
                raise KanonFehler(f"{w['ziel']}.{w['feld']} ist keine Zahl")
            neu = _begrenze(w["feld"], round(alt + w["wert"], 4))
            d[schluessel] = neu
            kanon.vermerke(w["ziel"], ereignis_id)
            return f"{kanon.name(w['ziel'])}: {w['feld']} {alt:g} → {neu:g}"
        if w["feld"].startswith("attribute.") and w["feld"].count(".") == 1:
            d[schluessel] = {"status": "festgelegt", "wert": w["wert"], "quelle": ereignis_id}
        else:
            d[schluessel] = w["wert"]
        kanon.vermerke(w["ziel"], ereignis_id)
        return f"{kanon.name(w['ziel'])}: {w['feld']} = {w['wert']}"

    raise KanonFehler(f"unbekannte Operation {op}")


def gebe_weiter(kanon: Kanon, ereignis: dict, wirkungen: list[dict], anwesend: set[str], faden: str | None = None) -> list[str]:
    """Wendet alle Wirkungen an, benachrichtigt `betrifft` und den Faden. Gibt das Protokoll zurück."""
    protokoll = []
    for w in wirkungen:
        protokoll.append(wende_an(kanon, w, ereignis["id"], anwesend))
    betroffen = set(ereignis.get("betrifft", [])) | {w["ziel"] for w in wirkungen if w["ziel"] != "kanon"}
    betroffen |= set(ereignis.get("beteiligte", []))
    if faden:
        betroffen.add(faden)
    ereignis["betrifft"] = sorted(betroffen)
    for b in betroffen:
        if kanon.hat(b) and b != "kanon":
            kanon.vermerke(b, ereignis["id"])
    return protokoll
