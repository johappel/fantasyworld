"""Spielablauf: Karte ziehen, Szene erzählen lassen, Wahl anwenden, Weitergabe, Weltuhr, Pause und Rückkehr.

Das Spiel hält den Kanon und eine kleine Sitzung (aktuelle Szene). Der Erzähler wird von außen gereicht
(siehe narrator/erzaehler.py) und nur über `szene`, `ausgang` und `rueckblick` benutzt.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from . import story
from . import karten as kartenlogik
from .kanon import Kanon, KanonFehler
from .plausibilitaet import anwesende_ids, bedingungen_erfuellt
from .weitergabe import gebe_weiter
from .zeit import Zeit

TYP_AUS_ART = {"wegmarke": "wegmarke", "zeitgeschehen": "zeitgeschehen", "ereignis": "tat", "vorschau": "tat"}


class SpielFehler(Exception):
    """Aktion passt nicht zum Zustand des Spiels."""


class Spiel:
    def __init__(self, kanon: Kanon, erzaehler, seed: int = 1, pfad: str | Path | None = None):
        self.kanon = kanon
        self.erzaehler = erzaehler
        self.continuous = getattr(erzaehler, "continuous", False)
        self.seed = seed
        self.rng = random.Random(seed)
        self.pfad = Path(pfad) if pfad else None
        self.sitzung: dict = {"phase": "ruhe", "szene": None, "ausgang": None, "rueckblick": None}

    # --- Speichern und Laden -------------------------------------------------------
    def speichern(self) -> None:
        if not self.pfad:
            return
        st = self.rng.getstate()
        daten = {"kanon": self.kanon.daten, "sitzung": self.sitzung, "seed": self.seed,
                 "rng": [st[0], list(st[1]), st[2]]}
        self.pfad.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.pfad.with_suffix(".tmp")
        tmp.write_text(json.dumps(daten, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.pfad)

    @classmethod
    def laden(cls, pfad: str | Path, erzaehler) -> "Spiel":
        d = json.loads(Path(pfad).read_text(encoding="utf-8"))
        kanon = Kanon(d["kanon"])
        fehler = kanon.pruefen()
        if fehler:
            raise KanonFehler("Spielstand ungültig: " + "; ".join(fehler))
        s = cls(kanon, erzaehler, d.get("seed", 1), pfad)
        s.sitzung = d["sitzung"]
        st = d.get("rng")
        if st:
            s.rng.setstate((st[0], tuple(st[1]), st[2]))
        return s

    # --- Hilfen ----------------------------------------------------------------------
    def _atomar(self, f):
        """Führt f aus; bei Fehler oder verletztem Kanon wird alles zurückgenommen."""
        snap, sitz = self.kanon.momentaufnahme(), json.loads(json.dumps(self.sitzung))
        rng = self.rng.getstate()
        try:
            ergebnis = f()
            fehler = self.kanon.pruefen()
            if fehler:
                raise KanonFehler("; ".join(fehler))
            return ergebnis
        except Exception:
            self.kanon.wiederherstellen(snap)
            self.sitzung = sitz
            self.rng.setstate(rng)
            raise

    def _optionen(self, karte: dict) -> list[dict]:
        """Optionen der Karte; was die Bedingung nicht erfüllt und kein `sonst` hat, entfällt (fehlt etwas, fehlt die Option)."""
        roh = [{"id": f"o{i}", "label": o} if isinstance(o, str) else o for i, o in enumerate(karte.get("optionen", []))]
        if self.continuous:
            roh = story.options(self.kanon, karte, roh)
        aus = []
        for o in roh:
            if bedingungen_erfuellt(self.kanon, o.get("bedingung")) or o.get("sonst"):
                aus.append(o)
        return aus or [{"id": "weiter", "label": "Weiter"}]

    def _neues_ereignis(self, karte: dict, anwesend: set[str], wirkungen: list[dict], zeit: Zeit,
                        wahl: str | None = None, entscheidung: bool = False) -> dict:
        k = self.kanon
        if "ort" not in karte:
            raise KanonFehler(f"Karte {karte['id']} hat keinen Ort: jedes Ereignis braucht Ort und Zeit")
        eid = f"e_{karte['id']}"
        if k.hat(eid):
            eid = k.neue_id(eid)
        ursachen = [{"ref": karte["id"], "art": "wegmarke" if karte["art"] == "wegmarke" else "karte"}]
        if entscheidung:
            ursachen.append({"ref": "P1", "art": "entscheidung"})
        ereignis = {"id": eid, "titel": karte.get("titel", karte["id"]),
                    "typ": karte.get("typ") or TYP_AUS_ART.get(karte["art"], "tat"),
                    "ursachen": ursachen, "ort": karte["ort"], "zeit": zeit.als_dict(),
                    "beteiligte": [b for b in sorted(anwesend) if k.hat(b) and k.baustein(b) == "wesen" and k.get(b)["typ"] != "ort"],
                    "betrifft": list(karte.get("betrifft", []))}
        if wahl:
            ereignis["wahl"] = wahl
        if karte.get("unumkehrbar"):
            ereignis["unumkehrbar"] = True
        k.fuege_ein("ereignisse", ereignis)
        protokoll = gebe_weiter(k, ereignis, wirkungen, anwesend, karte.get("faden"))
        ereignis["wirkung"] = [dict(w, aenderung=p) for w, p in zip(wirkungen, protokoll)]
        return ereignis

    def _zeigen(self, karte: dict, transition=None) -> dict:
        """Erzählt die Szene zur Karte und macht sie zur aktuellen."""
        karte["status"] = "gezogen"
        if self.continuous:
            book = self.sitzung.setdefault("book", story.start_book())
            fresh = story.begin(book, self.kanon, karte, transition)
            view = story.encounter(self.kanon, karte)
            plan = story.direction(self.kanon, view, book, fresh, transition)
            e = self.erzaehler.continue_story(self.kanon, view, plan, book)
            story.append(book, "prose", e.text, source=e.quelle)
        else:
            e = self.erzaehler.szene(self.kanon, karte)
        karte["status"] = "erzaehlt"
        optionen = self._optionen(karte)
        self.sitzung["phase"] = "szene"
        self.sitzung["szene"] = {
            "karte": karte["id"], "titel": karte.get("titel", karte["id"]), "art": karte["art"],
            "text": e.text, "quelle": e.quelle, "verworfen": e.verworfen, "vorschlaege": e.vorschlaege,
            "optionen": [{"id": o["id"], "label": o["label"], "haltung": o.get("haltung")} for o in optionen],
            "dauer_bis_auto_sek": None if self.continuous or karte.get("unumkehrbar") else karte.get("dauer_bis_auto_sek"),
            "unumkehrbar": bool(karte.get("unumkehrbar")),
        }
        return self.sitzung["szene"]

    # --- Szenen ------------------------------------------------------------------------
    def naechste_szene(self) -> dict:
        """Zieht die nächste Karte. Läuft schon eine Szene, wird sie zurückgegeben. None = die Welt ruht."""
        if self.sitzung["phase"] == "pause":
            raise SpielFehler("Das Spiel ist pausiert: erst zurückkehren.")
        if self.sitzung["phase"] == "szene":
            return self.sitzung["szene"]

        def tu():
            karte = kartenlogik.ziehe(self.kanon, self.rng)
            if karte is None:
                self.sitzung["szene"] = None
                return None
            self.sitzung["ausgang"] = None
            self.sitzung["rueckblick"] = None
            return self._zeigen(karte)

        s = self._atomar(tu)
        self.speichern()
        return s

    def waehle(self, option_id: str | None = None, auto: bool = False) -> dict:
        """Wendet die gewählte Haltung an: Ereignis, Weitergabe, Uhr, Ausgang, evtl. Folgekarte."""
        if self.sitzung["phase"] != "szene":
            raise SpielFehler("Es läuft keine Szene.")
        szene = self.sitzung["szene"]
        karte = self.kanon.get(szene["karte"])
        optionen = {o["id"]: o for o in self._optionen(karte)}
        if option_id is None and auto:
            if szene["unumkehrbar"]:
                raise SpielFehler("Unumkehrbare Entscheidungen fallen nie automatisch.")
            option_id = next((o["id"] for o in optionen.values() if o.get("standard")), next(iter(optionen)))
        if option_id is None and "weiter" in optionen:
            option_id = "weiter"
        if option_id not in optionen:
            raise SpielFehler(f"Unbekannte Option {option_id!r}.")
        option = optionen[option_id]
        echt = option_id != "weiter"

        def tu():
            erfuellt = bedingungen_erfuellt(self.kanon, option.get("bedingung"))
            zweig = option if erfuellt else option.get("sonst", {})
            wirkungen = list(karte.get("wirkung", [])) + list(zweig.get("wirkung", []))
            hinweis, reaktion = zweig.get("hinweis", ""), zweig.get("reaktion") or option.get("reaktion", "")
            folge = zweig.get("folgekarte") or (option.get("folgekarte") if erfuellt else None)
            anwesend = anwesende_ids(self.kanon, karte)
            transition = None
            if self.continuous:
                book = self.sitzung["book"]
                wirkungen += szene["vorschlaege"]
                transition = dict(choice=option["label"], attitude=option.get("haltung"),
                                  reaction=reaktion, hint=hinweis, previous=karte["id"],
                                  participants=karte.get("beteiligte", []), option=option_id)
                if echt:
                    story.append(book, "choice", option["label"])
                ausgang = None
                if echt and not folge:
                    plan = story.direction(self.kanon, karte, book, False, transition)
                    ausgang = self.erzaehler.continue_story(self.kanon, karte, plan, book, end=True)
                    story.append(book, "prose", ausgang.text, source=ausgang.quelle)
            else:
                ausgang = (self.erzaehler.ausgang(self.kanon, karte, option, hinweis, reaktion)
                           if echt and (reaktion or hinweis or option.get("haltung")) else None)
            if ausgang:
                wirkungen += ausgang.vorschlaege
            ereignis = self._neues_ereignis(karte, anwesend, wirkungen, self.kanon.uhr.jetzt(),
                                            wahl=option.get("label") if echt else None, entscheidung=echt)
            karte["status"] = "weitergegeben"
            for z in (karte.get("zeitaufwand"), option.get("zeitaufwand")):
                if z:
                    self.kanon.uhr.vorruecken(z.get("tage", 0), z.get("tageszeiten", 0))
            self.sitzung["ausgang"] = {"text": ausgang.text if ausgang else "", "hinweis": hinweis, "ereignis": ereignis["id"],
                                       "verworfen": ausgang.verworfen if ausgang else [],
                                       "quelle": ausgang.quelle if ausgang else None}
            self.sitzung["szene"], self.sitzung["phase"] = None, "ruhe"
            if folge:
                self._zeigen(self.kanon.get(folge), transition)
            return ereignis["id"]

        eid = self._atomar(tu)
        self.speichern()
        return {"ereignis": eid, "zustand": self.zustand()}

    # --- Pause und Rückkehr --------------------------------------------------------------
    def pausieren(self) -> None:
        if self.sitzung["phase"] != "ruhe":
            raise SpielFehler("Pausieren geht nur zwischen Szenen.")
        self.sitzung["phase"] = "pause"
        self.speichern()

    def rueckkehr(self, tage: int) -> dict:
        """Simuliert die vergangene Spielzeit tageweise (höchstens max_simulation_tage).
        Fällige Karten ohne Spielerbeteiligung werden grob ausgeführt und weitergegeben;
        Wegmarken, Karten mit Optionen und unvermeidbare Karten werden nie übersprungen: dort hält die Uhr an."""
        if self.sitzung["phase"] != "pause":
            raise SpielFehler("Erst pausieren.")
        if tage < 0:
            raise SpielFehler("Die Weltuhr läuft nie rückwärts.")

        if tage == 0:  # Pause abgebrochen: nichts simulieren
            self.sitzung["phase"], self.sitzung["rueckblick"] = "ruhe", None
            self.speichern()
            return {"tage": 0, "gekuerzt": False, "ereignisse": [], "stopp_karte": None, "text": "", "verworfen": []}

        def tu():
            k = self.kanon
            sim = min(tage, k.uhr.max_simulation_tage)
            start = k.uhr.jetzt()
            ziel = start.plus(tage=sim)
            ereignisse, stopp = [], None
            while k.uhr.jetzt() < ziel and not stopp:
                von, bis = k.uhr.jetzt(), min(k.uhr.jetzt().plus(tage=1), ziel)
                for zeitpunkt, karte in kartenlogik.faellig_im_intervall(k, von, bis):
                    if karte["art"] == "wegmarke" or karte.get("unvermeidbar") or karte.get("optionen"):
                        k.uhr.setze_auf(max(zeitpunkt, k.uhr.jetzt()))
                        stopp = karte["id"]
                        break
                    k.uhr.setze_auf(max(zeitpunkt, k.uhr.jetzt()))
                    anwesend = set(karte.get("beteiligte", [])) | ({karte["ort"]} if "ort" in karte else set())
                    e = self._neues_ereignis(karte, anwesend, list(karte.get("wirkung", [])), k.uhr.jetzt())
                    karte["status"] = "weitergegeben"
                    ereignisse.append(e["id"])
                if not stopp:
                    k.uhr.setze_auf(bis)
                    kartenlogik.verfallene_markieren(k)
            elapsed = (k.uhr.jetzt().ordinal - start.ordinal) / 4
            sim = int(elapsed) if elapsed.is_integer() else elapsed
            r = None
            if ereignisse:
                r = self.erzaehler.rueckblick(k, ereignisse, sim)
            self.sitzung["phase"] = "ruhe"
            self.sitzung["rueckblick"] = {"tage": sim, "gekuerzt": tage > sim, "ereignisse": ereignisse, "stopp_karte": stopp,
                                          "text": r.text if r else ("Eine Begegnung wartet. Wähle „Weitererzählen“." if stopp else "Es blieb ruhig."),
                                          "verworfen": r.verworfen if r else []}
            self.sitzung["ausgang"] = None
            if self.continuous and (sim or ereignisse):
                story.append(self.sitzung.setdefault("book", story.start_book()), "recap",
                             (f"{sim} Tage später · " if sim else "") + self.sitzung["rueckblick"]["text"])
            return self.sitzung["rueckblick"]

        r = self._atomar(tu)
        self.speichern()
        return r

    # --- Zustand für die Oberfläche ------------------------------------------------------
    def zustand(self) -> dict:
        k = self.kanon
        sz = self.sitzung["szene"]
        aktuelle = k.get(sz["karte"]) if sz else None
        sichtbar = {"P1"} | set(aktuelle.get("beteiligte", [])) if aktuelle else set()
        beziehungen = []
        for b in k.beziehungen_von("P1"):
            v = b.get("vertrauen", {})
            beziehungen.append({"id": b["id"], "zu": b["zu"], "name": k.kurzname(b["zu"]), "art": b["art"],
                                "vertrauen": v.get("gesamt", 0), "schicht": b.get("schicht_offen", "oberflaeche"),
                                "erinnerungen": b.get("erinnerungen", []), "schuld": b.get("schuld"),
                                "anwesend": b["zu"] in sichtbar})
        return {
            "weltuhr": {"text": k.uhr.jetzt().text(), "jetzt": k.uhr.jetzt().als_dict(),
                        "max_simulation_tage": k.uhr.max_simulation_tage},
            "phase": self.sitzung["phase"], "szene": sz, "ausgang": self.sitzung["ausgang"],
            "rueckblick": self.sitzung["rueckblick"], "beziehungen": beziehungen,
            **({"book": self.sitzung.get("book", story.start_book())} if self.continuous else {}),
            "chronik": k.chronik(), "kanon_ok": not k.pruefen(),
            "offene_karten": sum(1 for c in k.daten.get("karten", []) if c.get("status", "offen") == "offen"),
        }
