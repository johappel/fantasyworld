"""Prüft Schema und Invarianten der Beispielkanons für tests/validate_examples.py."""
from __future__ import annotations

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "canon/schema/kanon.schema.json").read_text(encoding="utf-8"))
BAUSTEINE = ["wesen", "beziehungen", "sichten", "antriebe", "vermoegen",
             "ereignisse", "karten", "zeit_kraefte", "faeden"]


def _time_key(value: dict) -> tuple[int, int, int, int]:
    """Unvollständige Zeitangaben bezeichnen den Beginn des jeweiligen Zeitraums."""
    periods = ("morgen", "mittag", "abend", "nacht")
    return (value["jahr"], value.get("monat", 1), value.get("tag", 1),
            periods.index(value.get("tageszeit", "morgen")))


def pruefe_schema(daten: dict) -> list[str]:
    return [f"schema: {e.message} bei {list(e.absolute_path)}"
            for e in jsonschema.Draft202012Validator(SCHEMA).iter_errors(daten)]


def pruefe_invarianten(daten: dict) -> list[str]:
    """Verweise, Ursache/Ort/Zeit je Ereignis, Zeitordnung, Unumkehrbares."""
    fehler: list[str] = []
    ids: dict[str, str] = {}
    for key in BAUSTEINE:
        for eintrag in daten.get(key, []):
            if eintrag["id"] in ids:
                fehler.append(f"doppelte id {eintrag['id']}")
            ids[eintrag["id"]] = key
    ids["kanon"] = "kanon"

    def ref(wert, wo):
        if wert not in ids:
            fehler.append(f"{wo}: unbekannte id {wert}")

    for w in daten.get("wesen", []):
        if "eltern" in w:
            ref(w["eltern"], f"wesen {w['id']}.eltern")
        for h in w.get("history", []):
            ref(h, f"wesen {w['id']}.history")
    for b in daten.get("beziehungen", []):
        ref(b["von"], f"beziehung {b['id']}.von")
        ref(b["zu"], f"beziehung {b['id']}.zu")
        for h in b.get("history", []):
            ref(h, f"beziehung {b['id']}.history")
    for s in daten.get("sichten", []):
        ref(s["traeger"], f"sicht {s['id']}.traeger")
        if "ueber" in s:
            ref(s["ueber"], f"sicht {s['id']}.ueber")
    for k in daten.get("karten", []):
        for key in ("ort", "faden"):
            if key in k:
                ref(k[key], f"karte {k['id']}.{key}")
        for t in k.get("beteiligte", []) + k.get("betrifft", []):
            ref(t, f"karte {k['id']}.beteiligte/betrifft")
        for o in k.get("optionen", []):
            if isinstance(o, dict):
                for fk in (o.get("folgekarte"), o.get("sonst", {}).get("folgekarte")):
                    if fk:
                        ref(fk, f"karte {k['id']}.option {o['id']}.folgekarte")

    jetzt = _time_key(daten["weltuhr"]["jetzt"])
    letzte = None
    for e in daten.get("ereignisse", []):
        if not e["ursachen"]:
            fehler.append(f"ereignis {e['id']}: keine Ursache")
        ref(e["ort"], f"ereignis {e['id']}.ort")
        for u in e["ursachen"]:
            ref(u["ref"], f"ereignis {e['id']}.ursache")
        for t in e.get("betrifft", []) + e.get("beteiligte", []):
            ref(t, f"ereignis {e['id']}.betrifft/beteiligte")
        z = _time_key(e["zeit"])
        if z > jetzt:
            fehler.append(f"ereignis {e['id']}: liegt nach der Weltuhr")
        if letzte is not None and z < letzte:
            fehler.append(f"ereignis {e['id']}: Zeit läuft rückwärts")
        letzte = z
        if e.get("unumkehrbar") and not any(u["art"] == "entscheidung" for u in e["ursachen"]):
            fehler.append(f"ereignis {e['id']}: unumkehrbar, aber ohne Entscheidung als Ursache")
    return fehler


def pruefe_kanon(daten: dict) -> list[str]:
    fehler = pruefe_schema(daten)
    return fehler or pruefe_invarianten(daten)
