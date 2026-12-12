"""Ereigniskarten: aus dem Kanon ziehen, nicht aus einem festen Stapel.

Kandidaten sind Karten, deren Zeit erreicht ist (Weltuhr), deren Bedingungen (Mittel) und Gelegenheit
erfüllt sind. Unvermeidbare Karten gehen vor; sonst entscheidet ein gewichteter Zufall mit festem Seed.
"""
from __future__ import annotations

import random

from .kanon import Kanon
from .plausibilitaet import bedingungen_erfuellt, pruefe_gelegenheit
from .zeit import Zeit


def zeitfenster(karte: dict) -> tuple[Zeit | None, Zeit | None]:
    ab = Zeit.von_dict(karte["gueltig_ab"]) if "gueltig_ab" in karte else None
    bis = Zeit.von_dict(karte["gueltig_bis"], ende=True) if "gueltig_bis" in karte else None
    return ab, bis


def verfallene_markieren(kanon: Kanon) -> list[str]:
    """Karten, deren Frist vorbei ist, verfallen (außer unvermeidbaren: die bleiben fällig)."""
    jetzt = kanon.uhr.jetzt()
    ids = []
    for k in kanon.daten.get("karten", []):
        _, bis = zeitfenster(k)
        if k.get("status", "offen") == "offen" and bis and bis < jetzt and not k.get("unvermeidbar"):
            k["status"] = "verfallen"
            ids.append(k["id"])
    return ids


def ist_faellig(kanon: Kanon, karte: dict, zeit: Zeit | None = None) -> bool:
    """Offen, nicht nur Folgekarte, Zeit erreicht, Bedingungen erfüllt, Gelegenheit passt."""
    if karte.get("status", "offen") != "offen" or karte.get("nur_als_folge"):
        return False
    ab, bis = zeitfenster(karte)
    jetzt = zeit or kanon.uhr.jetzt()
    if ab and ab > jetzt:
        return False
    if bis and bis < jetzt and not karte.get("unvermeidbar"):
        return False
    return bedingungen_erfuellt(kanon, karte.get("bedingung")) and not any(
        b.hart for b in pruefe_gelegenheit(kanon, karte))


def faellige(kanon: Kanon, zeit: Zeit | None = None) -> list[dict]:
    return [k for k in kanon.daten.get("karten", []) if ist_faellig(kanon, k, zeit)]


def ziehe(kanon: Kanon, rng: random.Random) -> dict | None:
    """Zieht die nächste Karte (Status → gezogen) oder None, wenn die Welt gerade ruht."""
    verfallene_markieren(kanon)
    kandidaten = faellige(kanon)
    if not kandidaten:
        return None
    zwingend = [k for k in kandidaten if k.get("unvermeidbar")]
    if zwingend:
        karte = min(zwingend, key=lambda k: zeitfenster(k)[0] or Zeit(0))
    else:
        karte = rng.choices(kandidaten, weights=[k.get("gewicht", 1) for k in kandidaten])[0]
    karte["status"] = "gezogen"
    return karte


def faellig_im_intervall(kanon: Kanon, von: Zeit, bis: Zeit) -> list[tuple[Zeit, dict]]:
    """Karten, die im Zeitraum (von, bis] fällig werden, mit ihrem Zeitpunkt, in zeitlicher Reihenfolge.
    Für die Simulation einer Pause: Auch kurze Fenster innerhalb eines Schritts werden nicht übersehen."""
    treffer = []
    for k in kanon.daten.get("karten", []):
        if k.get("status", "offen") != "offen" or k.get("nur_als_folge"):
            continue
        ab, _ = zeitfenster(k)
        zeitpunkt = max(ab, von) if ab else von
        if zeitpunkt > bis:
            continue
        if ist_faellig(kanon, k, zeitpunkt):
            treffer.append((zeitpunkt, k))
    treffer.sort(key=lambda t: (t[0], t[1]["id"]))
    return treffer
