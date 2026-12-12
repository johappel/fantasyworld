"""Kanon-Auszug für das Sprachmodell: pro Szene nur Karte, Pflichtpunkte, relevante Profile und Sicht der Beteiligten."""
from __future__ import annotations

from engine.kanon import SCHICHTEN, Kanon
from engine.plausibilitaet import anwesende_ids


def offene_schicht(kanon: Kanon, wesen_id: str) -> int:
    """Wie weit P1 die Figur kennt: Index in SCHICHTEN (0 = Oberfläche)."""
    b = kanon.beziehung("P1", wesen_id)
    return SCHICHTEN.index(b.get("schicht_offen", "oberflaeche")) if b else 0


def _profil_sichtbar(kanon: Kanon, w: dict) -> dict:
    p = dict(w.get("profil", {}))
    if offene_schicht(kanon, w["id"]) < SCHICHTEN.index("geheimnis"):
        for geschlossen in ("praegende_erlebnisse", "wunde"):
            p.pop(geschlossen, None)
    return p


def sichten_von(kanon: Kanon, traeger: str) -> list[dict]:
    """Was dieser Träger glaubt oder weiß; Geheimnisse nur, wenn ihre Schicht offen ist."""
    aus = []
    offen = offene_schicht(kanon, traeger)
    for s in kanon.daten.get("sichten", []):
        if s["traeger"] != traeger:
            continue
        if s.get("art") == "geheimnis" and SCHICHTEN.index(s.get("schicht", "geheimnis")) > offen:
            continue
        aus.append(s)
    return aus


def auszug(kanon: Kanon, karte: dict) -> str:
    """Strukturierter Text mit allem, was der Erzähler für diese Szene wissen darf."""
    anwesend = anwesende_ids(kanon, karte)
    zeilen = [f"WELTZEIT: {kanon.uhr.jetzt().text()}"]
    if "ort" in karte:
        ort = kanon.get(karte["ort"])
        kette = " in ".join(kanon.name(o) for o in kanon.ort_kette(karte["ort"]))
        zeilen.append(f"ORT: {kette} (Detailgrad {ort.get('detail', 'grob')})")
    zeilen.append(f"KARTE: {karte.get('titel', karte['id'])} (Art: {karte['art']})")
    if karte.get("beschreibung"):
        zeilen.append(f"GESCHEHEN: {karte['beschreibung']}")
    pflicht = karte.get("pflicht", [])
    if pflicht:
        zeilen.append("PFLICHTPUNKTE (alle zeigen, Nummer ab 0):")
        zeilen += [f"  {i}. {p}" for i, p in enumerate(pflicht)]
    zeilen.append("ANWESENDE:")
    zeilen.append("  P1 (du, der Protagonist)")
    for wid in karte.get("beteiligte", []):
        w = kanon.get(wid)
        zeilen.append(f"  {wid}: {w['name']} ({w['typ']}, Tiefe {w['tiefe']})")
        profil = _profil_sichtbar(kanon, w)
        if profil:
            zeilen.append(f"    Profil: {profil}")
        if w.get("zustand"):
            zeilen.append(f"    Zustand: {w['zustand']}")
        b = kanon.beziehung("P1", wid)
        if b:
            v = b.get("vertrauen", {})
            zeilen.append(f"    Beziehung zu P1: {b['art']}, Vertrauen {v.get('gesamt', 0)}, offene Schicht: {b.get('schicht_offen', 'oberflaeche')}")
            if b.get("erinnerungen"):
                zeilen.append(f"    Erinnert sich an P1: {b['erinnerungen']}")
        for s in sichten_von(kanon, wid):
            zeilen.append(f"    Sicht ({s.get('art', 'glaube')}): {s['inhalt']}")
    p1 = [s for s in sichten_von(kanon, "P1")]
    if p1:
        zeilen.append("WAS P1 SELBST GLAUBT/WEISS: " + "; ".join(s["inhalt"] for s in p1))
    lage = [k for k in kanon.daten.get("zeit_kraefte", [])
            if k.get("status") == "aktiv" and (set(k.get("wirkt_auf", [])) | {k.get("ort")}) & set(kanon.ort_kette(karte.get("ort", "")))]
    if lage:
        zeilen.append("WELTLAGE (färbt die Szene, lenkt sie nicht): " + "; ".join(k["inhalt"] for k in lage))
    return "\n".join(zeilen)
