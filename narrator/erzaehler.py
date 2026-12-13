"""Erzähler: baut den Auftrag, ruft das Sprachmodell, prüft die Antwort gegen den Kanon.

Verstöße werden einmal mit Rückmeldung korrigiert; bleibt der Verstoß, wird der Text verworfen und durch
den Kartentext des Kanons ersetzt. Das Modell erzählt, der Kanon entscheidet.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from engine.kanon import Kanon
from engine.plausibilitaet import Befund, anwesende_ids, pruefe_pflicht, pruefe_text, pruefe_vorschlaege

from .kontext import auszug
from .llm import MockModell, ModellFehler, Sprachmodell

PROMPT_VERSION = "v1"
SYSTEM = (Path(__file__).parent / "prompts" / f"erzaehler_{PROMPT_VERSION}.md").read_text(encoding="utf-8")


@dataclass
class Erzaehlung:
    text: str
    vorschlaege: list[dict] = field(default_factory=list)  # geprüft, bereit zur Weitergabe
    verworfen: list[dict] = field(default_factory=list)    # abgelehnte Vorschläge und Texte mit Grund
    quelle: str = "modell"                                 # modell | kanon-fallback

    def als_dict(self) -> dict:
        return {"text": self.text, "vorschlaege": self.vorschlaege, "verworfen": self.verworfen, "quelle": self.quelle}


def lese_json(roh: str) -> dict:
    a, b = roh.find("{"), roh.rfind("}")
    if a < 0 or b <= a:
        raise ValueError("kein JSON-Objekt")
    d = json.loads(roh[a:b + 1])
    if not isinstance(d, dict) or not isinstance(d.get("erzaehlung"), str) or not d["erzaehlung"].strip():
        raise ValueError("Feld 'erzaehlung' fehlt")
    return d


class Erzaehler:
    system = SYSTEM

    def __init__(self, modell: Sprachmodell, versuche: int = 2):
        self.modell = modell
        self.versuche = versuche
        self._fallback = MockModell()

    # --- öffentliche Aufgaben ------------------------------------------------------
    def szene(self, kanon: Kanon, karte: dict) -> Erzaehlung:
        nutzer = ("AUFGABE: Erzähle die Szene zur gezogenen Karte.\n\n" + auszug(kanon, karte))
        daten = {"modus": "szene", "beschreibung": karte.get("beschreibung", karte.get("titel", "")),
                 "pflicht": karte.get("pflicht", [])}
        return self._erzaehle(kanon, karte, nutzer, daten, pflicht_pruefen=True)

    def ausgang(self, kanon: Kanon, karte: dict, option: dict | None, hinweis: str = "", reaktion: str = "") -> Erzaehlung:
        haltung = (option or {}).get("haltung") or (option or {}).get("label", "")
        nutzer = (f"AUFGABE: Erzähle kurz den Ausgang. P1 hat die Haltung gewählt: „{haltung}“.\n"
                  f"REGIE: {reaktion or 'die Welt antwortet'}\n"
                  + (f"HINWEIS DES KANONS (muss spürbar sein): {hinweis}\n" if hinweis else "")
                  + "\n" + auszug(kanon, karte))
        daten = {"modus": "ausgang", "reaktion": reaktion, "hinweis": hinweis}
        return self._erzaehle(kanon, karte, nutzer, daten, pflicht_pruefen=False)

    def rueckblick(self, kanon: Kanon, ereignis_ids: list[str], tage: int) -> Erzaehlung:
        titel = [kanon.get(e).get("titel", e) for e in ereignis_ids]
        nutzer = (f"AUFGABE: Fasse als Rückblick „Was inzwischen geschah“ zusammen. Es sind {tage} Tage vergangen. "
                  "Nenne nur diese Ereignisse, Wichtiges zuerst:\n" + "\n".join(f"- {t}" for t in titel))
        daten = {"modus": "rueckblick", "tage": tage, "titel": titel}
        pseudo = {"id": "rueckblick", "art": "ereignis", "beteiligte": []}
        # Im Rückblick dürfen alle Wesen der Ereignisse vorkommen
        beteiligte = sorted({b for e in ereignis_ids for b in kanon.get(e).get("beteiligte", [])})
        pseudo["beteiligte"] = beteiligte
        return self._erzaehle(kanon, pseudo, nutzer, daten, pflicht_pruefen=False)

    # --- Kern ------------------------------------------------------------------------
    def _erzaehle(self, kanon: Kanon, karte: dict, nutzer: str, daten: dict, pflicht_pruefen: bool, book=None) -> Erzaehlung:
        anwesend = anwesende_ids(kanon, karte)
        verworfen: list[dict] = []
        rueckmeldung = ""
        for versuch in range(self.versuche):
            try:
                roh = self.modell.antworte(self.system, nutzer + rueckmeldung, daten)
                antwort = lese_json(roh)
                if not isinstance(antwort.get("vorschlaege", []), list):
                    raise ValueError("Vorschläge müssen eine Liste sein")
                numbers = antwort.get("pflicht_erfuellt", [])
                if not isinstance(numbers, list) or not all(type(i) is int for i in numbers):
                    raise ValueError("Ungültige Pflichtnummer")
            except ModellFehler as e:
                verworfen.append({"text": "", "grund": f"Sprachmodell nicht verfügbar ({e})"})
                break
            except ValueError as e:
                verworfen.append({"text": "", "grund": f"Antwort nicht lesbar: {e}"})
                rueckmeldung = "\n\nKORREKTUR: Antworte ausschließlich mit dem geforderten JSON-Objekt."
                continue
            befunde: list[Befund] = pruefe_text(kanon, antwort["erzaehlung"], anwesend | set(daten.get("previous_cast", [])))
            if pflicht_pruefen:
                erfuellt = antwort.get("pflicht_erfuellt")
                befunde += pruefe_pflicht(karte, erfuellt if isinstance(erfuellt, list) else [])
            if any(b.hart for b in befunde):
                verworfen.append({"text": antwort["erzaehlung"], "grund": "; ".join(b.text for b in befunde)})
                rueckmeldung = ("\n\nKORREKTUR: Dein letzter Text verletzt den Kanon: "
                                + "; ".join(b.text for b in befunde) + ". Erzähle neu und halte dich an den Auszug.")
                continue
            ok, nein = pruefe_vorschlaege(kanon, antwort.get("vorschlaege", [])[:3], anwesend)
            if book is not None:
                for key in ("motifs", "open"):
                    values = antwort.get(key)
                    if isinstance(values, list):
                        book[key] = [s[:160] for s in values[:4] if isinstance(s, str)]
            return Erzaehlung(antwort["erzaehlung"].strip(), ok, verworfen + nein, "modell")
        # Verworfen: der Kanon erzählt selbst, knapp und ohne Erfindung.
        text = lese_json(self._fallback.antworte("", "", daten))["erzaehlung"]
        return Erzaehlung(text, [], verworfen, "kanon-fallback")


class StoryNarrator(Erzaehler):
    continuous = True
    system = (Path(__file__).parent / "prompts/erzaehler_v2.md").read_text(encoding="utf-8")

    def continue_story(self, world, card, plan, book, end=False):
        view = dict(card)
        transition = plan["transition"] or {}
        if end:
            view.update(pflicht=[], beschreibung="")
        task = "Abschluss" if end else "Fortlaufende Erzählung"
        context = json.dumps(plan, ensure_ascii=False)
        request = f"{task}\n{auszug(world, view)}\nERZÄHLKONTEXT\n{context}"
        data = dict(modus="story", card=card["id"], end=end, transition=transition,
                    previous_cast=transition.get("participants", []),
                    beschreibung=view.get("beschreibung", ""), pflicht=view.get("pflicht", []))
        return self._erzaehle(world, view, request, data, not end, book)


class FreeNarrator(Erzaehler):
    system = (Path(__file__).parent / "prompts" / "erzaehler_v4.md").read_text(encoding="utf-8")

    def render_turn(self, world, place, speaker, action, line, beats, book):
        if isinstance(self.modell, MockModell) or not action or not speaker:
            return line, "kanon"
        # Nur unmittelbar gemeinsame Gesprächszüge, keine fremden Eingaben oder Profile.
        recent = []
        for entry in reversed(book["entries"][:-1]):
            if entry["kind"] == "choice":
                continue
            if entry["kind"] != "prose" or entry.get("speaker") != speaker or not speaker:
                break
            recent.append([entry.get("action"), entry["text"][-500:]])
            if len(recent) >= 4:
                break
        data = dict(ort=world.name(place), partner=speaker, eingabe=action, folge=line,
                    takt=beats, verlauf=recent[::-1])
        try:
            raw = self.modell.antworte(self.system, json.dumps(data, ensure_ascii=False), data)
            result = json.loads(raw)
            if isinstance(result, dict) and result.get("erzaehlung") == "":
                return line, "kanon"
            paragraph = lese_json(raw)["erzaehlung"].strip()
            if (len(paragraph) <= 180 and line not in paragraph
                    and not re.search(r"\b(du|ihr|P1|Protagonist)\b", paragraph, re.I)
                    and not pruefe_text(world, paragraph, {speaker})
                    and not any(paragraph in e["text"] for e in book["entries"][-12:])):
                return paragraph + "\n\n" + line, "modell"
        except (ModellFehler, ValueError):
            pass
        return line, "kanon-fallback"
