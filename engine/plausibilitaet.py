"""Plausibilitätsprüfung: Der Kanon entscheidet, was gilt.

Drei Bereiche:
1. Bedingungen (Mittel und Gelegenheit) für Karten und Optionen.
2. Erzähltext: erwähnt er Wesen, die gar nicht anwesend sind?
3. Vorschläge des Sprachmodells: nur Erinnerungen und Glaube/Gerücht, nur für Anwesende.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from .kanon import Kanon

NAMENSTYPEN = {"figur", "tier", "monster", "macht", "gruppe"}
ERLAUBTE_VORSCHLAGS_OPS = {"erinnerung", "sicht_neu"}
ERLAUBTE_SICHT_ARTEN = {"glaube", "geruecht"}  # nie Wahrheit, nie Lüge/Geheimnis des Kanons


@dataclass
class Befund:
    code: str
    text: str
    hart: bool = True

    def als_dict(self) -> dict:
        return {"code": self.code, "text": self.text, "hart": self.hart}


# --- 1. Bedingungen ---------------------------------------------------------------
def lese_feld(kanon: Kanon, ziel: str, feld: str):
    if not kanon.hat(ziel) or ziel == "kanon":
        return None
    wert = kanon.get(ziel)
    for teil in feld.split("."):
        if not isinstance(wert, dict) or teil not in wert:
            return None
        wert = wert[teil]
    if isinstance(wert, dict) and "wert" in wert and "status" in wert:  # Feld mit Status offen/festgelegt
        return wert["wert"] if wert["status"] == "festgelegt" else None
    return wert


def bedingung_erfuellt(kanon: Kanon, b: dict) -> bool:
    wert = lese_feld(kanon, b["ziel"], b["feld"])
    if wert is None:
        return False
    if "gleich" in b and wert != b["gleich"]:
        return False
    if "min" in b and not (isinstance(wert, (int, float)) and wert >= b["min"]):
        return False
    if "max" in b and not (isinstance(wert, (int, float)) and wert <= b["max"]):
        return False
    return True


def bedingungen_erfuellt(kanon: Kanon, bedingungen: list[dict] | None) -> bool:
    return all(bedingung_erfuellt(kanon, b) for b in bedingungen or [])


def pruefe_gelegenheit(kanon: Kanon, karte: dict) -> list[Befund]:
    """Gelegenheit: Wer ein festes `befindet_sich_in` hat, muss am Ort der Karte sein."""
    befunde = []
    if "ort" not in karte:
        return befunde
    nahe = set(kanon.ort_kette(karte["ort"]))
    for w in karte.get("beteiligte", []):
        for b in kanon.daten.get("beziehungen", []):
            if b["von"] == w and b["art"] == "befindet_sich_in":
                if not (b["zu"] in nahe or karte["ort"] in kanon.ort_kette(b["zu"])):
                    befunde.append(Befund("nicht_am_ort", f"{kanon.kurzname(w)} befindet sich in {kanon.name(b['zu'])}, "
                                                          f"nicht in {kanon.name(karte['ort'])}"))
    return befunde


# --- 2. Erzähltext ----------------------------------------------------------------
def anwesende_ids(kanon: Kanon, karte: dict) -> set[str]:
    return {"P1"} | set(karte.get("beteiligte", [])) | ({karte["ort"]} if "ort" in karte else set())


def pruefe_text(kanon: Kanon, text: str, anwesend: set[str]) -> list[Befund]:
    """Hart: ein Name eines nicht anwesenden Wesens kommt im Text vor.
    (Orte sind erlaubt: Der Erzähler darf über die Welt sprechen, aber niemanden auftreten lassen.)"""
    befunde = []
    for w in kanon.daten["wesen"]:
        if w["typ"] not in NAMENSTYPEN or w["id"] in anwesend or w["id"] == "P1":
            continue
        name = kanon.kurzname(w["id"])
        if len(name) >= 3 and re.search(rf"(?<!\w){re.escape(name)}(?!\w)", text):
            befunde.append(Befund("wesen_nicht_anwesend", f"„{name}“ tritt im Text auf, ist aber nicht in der Szene"))
    return befunde


def pruefe_pflicht(karte: dict, erfuellt: list[int] | None) -> list[Befund]:
    pflicht = karte.get("pflicht", [])
    if not pflicht or erfuellt is None:
        return []
    fehlt = [p for i, p in enumerate(pflicht) if i not in set(erfuellt)]
    return [Befund("pflicht_fehlt", f"Pflichtpunkt nicht gezeigt: {p}") for p in fehlt]


# --- 3. Vorschläge des Modells ----------------------------------------------------
def pruefe_vorschlaege(kanon: Kanon, vorschlaege: list, anwesend: set[str]) -> tuple[list[dict], list[dict]]:
    """Gibt (angenommen, verworfen) zurück; verworfene tragen `grund`."""
    ok, nein = [], []
    for v in vorschlaege or []:
        grund = _grund_gegen(kanon, v, anwesend)
        if grund:
            nein.append({"vorschlag": v, "grund": grund})
        else:
            ok.append({k: v[k] for k in ("ziel", "op", "feld", "wert") if k in v} | {"quelle": "erzaehler"})
    return ok, nein


def _grund_gegen(kanon: Kanon, v, anwesend: set[str]) -> str | None:
    if not isinstance(v, dict) or not all(isinstance(v.get(k), str) for k in ("ziel", "op")):
        return "Vorschlag unvollständig"
    if v["op"] not in ERLAUBTE_VORSCHLAGS_OPS:
        return f"Der Erzähler darf nur {sorted(ERLAUBTE_VORSCHLAGS_OPS)} vorschlagen, nicht {v['op']!r}"
    if not kanon.hat(v["ziel"]) or v["ziel"] == "kanon":
        return f"unbekanntes Ziel {v['ziel']!r}"
    if v["op"] == "erinnerung":
        if not isinstance(v.get("wert"), str) or not v["wert"].strip():
            return "Erinnerung ohne Text"
        ziel = kanon.get(v["ziel"])
        if "von" in ziel:  # Beziehung: beide Enden müssen dabei gewesen sein
            if not {ziel["von"], ziel["zu"]} <= anwesend:
                return "Erinnerung an einer Beziehung, deren Beteiligte nicht beide anwesend waren"
        elif v["ziel"] not in anwesend:
            return "Keine Figur erinnert, was sie nicht erlebt hat"
        return None
    # sicht_neu
    if v["ziel"] not in anwesend:
        return "Keine Figur weiß, was sie nicht erlebt oder gehört hat (Träger nicht anwesend)"
    w = v.get("wert")
    if not isinstance(w, dict) or not w.get("inhalt"):
        return "Sicht ohne Inhalt"
    if w.get("art", "glaube") not in ERLAUBTE_SICHT_ARTEN:
        return "Der Erzähler darf keine Wahrheit, Lüge oder Geheimnisse festlegen; das tut der Kanon"
    if w.get("ueber") and not kanon.hat(w["ueber"]):
        return f"Sicht über unbekannte id {w['ueber']!r}"
    return None
