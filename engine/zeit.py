"""Weltuhr und Zeitrechnung.

Vereinfachte Welt-Zeitrechnung des Prototyps: 12 Monate zu je 30 Tagen, vier Tageszeiten
(morgen, mittag, abend, nacht). Die Uhr läuft nie rückwärts (Invariante).
Die Jahreszeit wird im Prototyp nicht fortgeschrieben.
"""
from __future__ import annotations

from dataclasses import dataclass

TAGESZEITEN = ["morgen", "mittag", "abend", "nacht"]
MONATE = 12
TAGE_PRO_MONAT = 30
_TZ = len(TAGESZEITEN)


@dataclass(frozen=True, order=True)
class Zeit:
    """Ein Zeitpunkt, vergleichbar und rechenbar. `tz` ist der Index in TAGESZEITEN."""

    jahr: int
    monat: int = 1
    tag: int = 1
    tz: int = 0

    @classmethod
    def von_dict(cls, d: dict, ende: bool = False) -> "Zeit":
        """Liest einen Zeitpunkt des Kanons. Fehlt die Tageszeit, gilt Tagesanfang
        (oder bei ende=True das Tagesende), damit Fristen ohne Uhrzeit vergleichbar bleiben."""
        if "tageszeit" in d:
            tz = TAGESZEITEN.index(d["tageszeit"])
        else:
            tz = _TZ - 1 if ende else 0
        return cls(d["jahr"], d.get("monat", 1), d.get("tag", 1), tz)

    @property
    def ordinal(self) -> int:
        return (((self.jahr * MONATE) + self.monat - 1) * TAGE_PRO_MONAT + self.tag - 1) * _TZ + self.tz

    @classmethod
    def aus_ordinal(cls, n: int) -> "Zeit":
        n, tz = divmod(n, _TZ)
        n, tag = divmod(n, TAGE_PRO_MONAT)
        jahr, monat = divmod(n, MONATE)
        return cls(jahr, monat + 1, tag + 1, tz)

    def plus(self, tage: int = 0, tageszeiten: int = 0) -> "Zeit":
        return Zeit.aus_ordinal(self.ordinal + tage * _TZ + tageszeiten)

    def als_dict(self) -> dict:
        return {"jahr": self.jahr, "monat": self.monat, "tag": self.tag, "tageszeit": TAGESZEITEN[self.tz]}

    def text(self) -> str:
        return f"Jahr {self.jahr}, Monat {self.monat}, Tag {self.tag}, {TAGESZEITEN[self.tz]}"


class Weltuhr:
    """Dünne Hülle um den Block `weltuhr` des Kanons."""

    def __init__(self, daten: dict):
        self._d = daten

    def jetzt(self) -> Zeit:
        return Zeit.von_dict(self._d["jetzt"])

    def setze_auf(self, ziel: Zeit) -> None:
        if ziel < self.jetzt():
            raise ValueError("Die Weltuhr läuft nie rückwärts.")
        self._d["jetzt"] = ziel.als_dict()

    def vorruecken(self, tage: int = 0, tageszeiten: int = 0) -> Zeit:
        if tage < 0 or tageszeiten < 0:
            raise ValueError("Die Weltuhr läuft nie rückwärts.")
        self.setze_auf(self.jetzt().plus(tage, tageszeiten))
        return self.jetzt()

    @property
    def max_simulation_tage(self) -> int:
        return int(self._d.get("pause", {}).get("max_simulation_tage", 30))
