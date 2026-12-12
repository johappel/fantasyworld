"""Prueft Beispielkanons gegen das Schema und gegen einfache Invarianten.

Aufruf (aus dem Repo-Root): python3 -I tests/validate_examples.py
Benoetigt das Paket jsonschema.
"""
import json
import sys
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "canon/schema/kanon.schema.json").read_text(encoding="utf-8"))
BAUSTEINE = ["wesen", "beziehungen", "sichten", "antriebe", "vermoegen",
             "ereignisse", "karten", "zeit_kraefte", "faeden"]


def pruefe(kanon):
    fehler = []
    ids = {}
    for key in BAUSTEINE:
        for eintrag in kanon.get(key, []):
            if eintrag["id"] in ids:
                fehler.append(f"doppelte id {eintrag['id']}")
            ids[eintrag["id"]] = key
    ids["kanon"] = "kanon"

    def ref(wert, wo):
        if wert not in ids:
            fehler.append(f"{wo}: unbekannte id {wert}")

    for w in kanon.get("wesen", []):
        if "eltern" in w:
            ref(w["eltern"], f"wesen {w['id']}.eltern")
    for b in kanon.get("beziehungen", []):
        ref(b["von"], f"beziehung {b['id']}.von")
        ref(b["zu"], f"beziehung {b['id']}.zu")
    for e in kanon.get("ereignisse", []):
        if not e["ursachen"]:
            fehler.append(f"ereignis {e['id']}: keine Ursache")
        ref(e["ort"], f"ereignis {e['id']}.ort")
        for u in e["ursachen"]:
            ref(u["ref"], f"ereignis {e['id']}.ursache")
        for t in e.get("betrifft", []):
            ref(t, f"ereignis {e['id']}.betrifft")
    return fehler


def main():
    gesamt = 0
    for pfad in sorted((ROOT / "canon/examples").glob("*.json")):
        kanon = json.loads(pfad.read_text(encoding="utf-8"))
        fehler = [f"schema: {e.message} bei {list(e.absolute_path)}"
                  for e in jsonschema.Draft202012Validator(SCHEMA).iter_errors(kanon)]
        if not fehler:
            fehler = pruefe(kanon)
        status = "ok" if not fehler else "FEHLER"
        print(f"{pfad.name}: {status}")
        for f in fehler:
            print("  -", f)
        gesamt += len(fehler)
    return 1 if gesamt else 0


if __name__ == "__main__":
    sys.exit(main())
