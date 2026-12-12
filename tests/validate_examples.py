"""Prueft Beispielkanons gegen das Schema und gegen die Invarianten (engine/pruefung.py).

Aufruf (aus dem Repo-Root): python3 -I tests/validate_examples.py
Benoetigt das Paket jsonschema.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # noetig, weil -I den Skriptordner nicht in den Suchpfad legt

from engine.pruefung import pruefe_kanon  # noqa: E402


def main():
    gesamt = 0
    for pfad in sorted((ROOT / "canon/examples").glob("*.json")):
        kanon = json.loads(pfad.read_text(encoding="utf-8"))
        fehler = pruefe_kanon(kanon)
        print(f"{pfad.name}: {'ok' if not fehler else 'FEHLER'}")
        for f in fehler:
            print("  -", f)
        gesamt += len(fehler)
    return 1 if gesamt else 0


if __name__ == "__main__":
    sys.exit(main())
