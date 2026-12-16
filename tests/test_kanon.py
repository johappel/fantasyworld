"""Schema und Invarianten unabhängig von einem Spielablauf prüfen."""
import json
from pathlib import Path

import pytest

from engine.pruefung import pruefe_kanon

EXAMPLES = Path(__file__).resolve().parents[1] / "canon" / "examples"


@pytest.mark.parametrize("path", sorted(EXAMPLES.glob("*.json")), ids=lambda path: path.name)
def test_valid_example(path):
    assert pruefe_kanon(json.loads(path.read_text(encoding="utf-8"))) == []


@pytest.mark.parametrize(("changes", "message"), [
    ({"ursachen": []}, "schema:"),
    ({"ort": "Nirgendwo"}, "unbekannte id"),
    ({"zeit": {"jahr": 9}}, "nach der Weltuhr"),
    ({"unumkehrbar": True}, "unumkehrbar"),
])
def test_invalid_event(changes, message):
    data = json.loads((EXAMPLES / "abende_kolmsfurt.json").read_text(encoding="utf-8"))
    data["ereignisse"][0].update(changes)
    assert any(message in error for error in pruefe_kanon(data))


def test_time_order():
    data = json.loads((EXAMPLES / "abende_kolmsfurt.json").read_text(encoding="utf-8"))
    data["weltuhr"]["jetzt"] = {"jahr": 3, "tageszeit": "abend"}
    event = data["ereignisse"][0]
    event["zeit"] = {"jahr": 3, "tageszeit": "mittag"}
    data["ereignisse"].append({**event, "id": "e_test", "zeit": {"jahr": 3}})
    assert any("Zeit läuft rückwärts" in error for error in pruefe_kanon(data))
