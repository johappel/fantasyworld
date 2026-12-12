"""Kanon-Speicher: laden, ändern, prüfen, speichern; die Ereignisliste ist die Chronik."""
from __future__ import annotations

import copy
import json
from pathlib import Path

from .pruefung import BAUSTEINE, pruefe_kanon
from .zeit import Weltuhr, Zeit

SCHICHTEN = ["oberflaeche", "geheimnis", "kern"]


class KanonFehler(Exception):
    """Eine Änderung würde den Kanon verletzen."""


class Kanon:
    def __init__(self, daten: dict):
        self.daten = daten
        self.uhr = Weltuhr(daten["weltuhr"])
        self._index: dict[str, dict] = {}
        self.neu_indexieren()

    # --- Laden und Speichern -------------------------------------------------
    @classmethod
    def laden(cls, pfad: str | Path) -> "Kanon":
        daten = json.loads(Path(pfad).read_text(encoding="utf-8"))
        kanon = cls(daten)
        fehler = kanon.pruefen()
        if fehler:
            raise KanonFehler("Kanon ungültig: " + "; ".join(fehler))
        return kanon

    def momentaufnahme(self) -> dict:
        return copy.deepcopy(self.daten)

    def wiederherstellen(self, daten: dict) -> None:
        """Zurück auf eine Momentaufnahme (nur für das Verwerfen einer fehlgeschlagenen Änderung)."""
        self.daten = daten
        self.uhr = Weltuhr(daten["weltuhr"])
        self.neu_indexieren()

    def kopie(self) -> "Kanon":
        return Kanon(copy.deepcopy(self.daten))

    def speichern(self, pfad: str | Path) -> None:
        fehler = self.pruefen()
        if fehler:
            raise KanonFehler("Kanon ungültig, nicht gespeichert: " + "; ".join(fehler))
        p = Path(pfad)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(p.suffix + ".tmp")
        tmp.write_text(json.dumps(self.daten, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(p)

    def pruefen(self) -> list[str]:
        """Schema und Invarianten; leere Liste heißt: in Ordnung."""
        return pruefe_kanon(self.daten)

    # --- Zugriff ---------------------------------------------------------------
    def neu_indexieren(self) -> None:
        self._index = {}
        for key in BAUSTEINE:
            for e in self.daten.get(key, []):
                self._index[e["id"]] = e

    def hat(self, id_: str) -> bool:
        return id_ == "kanon" or id_ in self._index

    def get(self, id_: str) -> dict:
        try:
            return self._index[id_]
        except KeyError:
            raise KanonFehler(f"unbekannte id {id_}") from None

    def baustein(self, id_: str) -> str:
        for key in BAUSTEINE:
            if any(e["id"] == id_ for e in self.daten.get(key, [])):
                return key
        raise KanonFehler(f"unbekannte id {id_}")

    def alle(self, key: str) -> list[dict]:
        return self.daten.setdefault(key, [])

    def name(self, id_: str) -> str:
        e = self._index.get(id_)
        if not e:
            return id_
        if "von" in e and "zu" in e:  # Beziehung: „P1 → Torwen“
            return f"{self._kurz(e['von'])} → {self._kurz(e['zu'])}"
        return e.get("name") or e.get("titel") or id_

    def _kurz(self, id_: str) -> str:
        return "P1" if id_ == "P1" else self.kurzname(id_)

    def kurzname(self, id_: str) -> str:
        """Name vor dem Komma („Mira, Schankwirtin“ → „Mira“)."""
        return self.name(id_).split(",")[0].strip()

    def ort_kette(self, ort_id: str) -> list[str]:
        """Ort und alle übergeordneten Orte, vom Innersten nach außen."""
        kette, aktuell = [], ort_id
        while aktuell and aktuell not in kette and aktuell in self._index:
            kette.append(aktuell)
            aktuell = self._index[aktuell].get("eltern")
        return kette

    def beziehung(self, von: str, zu: str, art_nicht: str = "befindet_sich_in") -> dict | None:
        for b in self.daten.get("beziehungen", []):
            if b["von"] == von and b["zu"] == zu and b["art"] != art_nicht:
                return b
        return None

    def beziehungen_von(self, von: str) -> list[dict]:
        return [b for b in self.daten.get("beziehungen", []) if b["von"] == von and b["art"] != "befindet_sich_in"]

    # --- Änderungen ------------------------------------------------------------
    def neue_id(self, prefix: str) -> str:
        n = 1
        while f"{prefix}_{n}" in self._index:
            n += 1
        return f"{prefix}_{n}"

    def fuege_ein(self, key: str, eintrag: dict) -> dict:
        if eintrag["id"] in self._index:
            raise KanonFehler(f"id {eintrag['id']} existiert schon")
        self.alle(key).append(eintrag)
        self._index[eintrag["id"]] = eintrag
        return eintrag

    def hat_history(self, id_: str, ereignis_id: str) -> bool:
        return ereignis_id in self.get(id_).get("history", [])

    def vermerke(self, id_: str, ereignis_id: str) -> None:
        """History-Eintrag mit Verweis auf das Ereignis (bei Fäden: `wirkungen`)."""
        e = self.get(id_)
        feld = "wirkungen" if id_ in {f["id"] for f in self.daten.get("faeden", [])} else "history"
        liste = e.setdefault(feld, [])
        if ereignis_id not in liste:
            liste.append(ereignis_id)

    # --- Chronik ---------------------------------------------------------------
    def chronik(self) -> list[dict]:
        """Die Ereignisliste, lesbar aufbereitet (Reihenfolge wie im Kanon: nie rückwärts)."""
        aus = []
        for e in self.daten.get("ereignisse", []):
            aus.append({
                "id": e["id"],
                "titel": e.get("titel", e["id"]),
                "typ": e.get("typ"),
                "zeit": Zeit.von_dict(e["zeit"]).text(),
                "ort": self.name(e["ort"]),
                "beteiligte": [self.kurzname(b) for b in e.get("beteiligte", [])],
                "ursachen": [{"ref": u["ref"], "art": u["art"]} for u in e["ursachen"]],
                "wirkung": [w.get("aenderung") or f"{w.get('op')} {w.get('feld', '')} {w.get('wert', '')}".strip()
                            for w in e.get("wirkung", [])],
                "wahl": e.get("wahl"),
                "unumkehrbar": bool(e.get("unumkehrbar")),
            })
        return aus
