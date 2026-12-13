"""Prototyp II: Übergänge, Entscheidungen, Wiederaufnahme und getrennte Spielstände."""
import json

import pytest

from engine.spiel import Spiel, SpielFehler
from engine.story import prepare
from narrator.erzaehler import StoryNarrator
from narrator.llm import MockModell


class Recorder(MockModell):
    def __init__(self):
        self.calls = []

    def antworte(self, system, nutzer, daten):
        self.calls.append(nutzer)
        answer = json.loads(super().antworte(system, nutzer, daten))
        if len(self.calls) == 1:
            answer["vorschlaege"] = [dict(ziel="Mira", op="erinnerung", wert="Der erste Abend")]
        return json.dumps(answer)


@pytest.fixture
def game(kanon, tmp_path):
    prepare(kanon)
    s = Spiel(kanon, StoryNarrator(Recorder()), pfad=tmp_path / "book.json")
    s.naechste_szene()
    return s


def play(game, *choices):
    for choice in choices:
        game.waehle(choice)
        assert not game.kanon.pruefen()
        for key in ("szene", "ausgang"):
            assert not (game.sitzung[key] or {}).get("verworfen")


def test_resume(game):
    play(game, "o_hoeren", "o_spaeter2")
    model = game.erzaehler.modell
    assert len(model.calls) == 3
    assert "Du bleibst sitzen" in model.calls[-1]
    assert "Der erste Abend" in game.kanon.get("Mira")["profil"]["praegende_erlebnisse"]
    saved = game.sitzung["book"]
    loaded = Spiel.laden(game.pfad, game.erzaehler)
    assert saved == loaded.sitzung["book"]
    with pytest.raises(SpielFehler):
        loaded.waehle("invalid")
    assert saved == loaded.sitzung["book"]
    play(loaded, "o_trinken", "o_komm")
    assert len(model.calls) == 5
    assert "Becher auf dem Tresen" in model.calls[-2]
    assert "Du trinkst" in model.calls[-1]
    assert loaded.sitzung["book"]["scene"] == 1


@pytest.mark.parametrize("route,expected", [
    (["o_mira", "o_trinken", "o_komm"], "wohin du willst"),
    (["o_hoeren", "leave"], "noch gar nicht"),
    (["o_hesch", "listen", "o_schuld", "o_trinken", "o_nacht"], "Becher"),
])
def test_return(game, route, expected):
    play(game, *route)
    game.pausieren()
    assert game.rueckkehr(30)["stopp_karte"] == "K11"
    game.naechste_szene()
    play(game, "weiter")
    game.pausieren()
    assert game.rueckkehr(10)["stopp_karte"] == "K_abend2"
    assert expected in game.naechste_szene()["text"]
    assert game.sitzung["book"]["scene"] == 3
    assert "Holzspan" not in game.erzaehler.modell.calls[-1]
    play(game, "help")
    game.pausieren()
    stop = game.rueckkehr(12)["stopp_karte"]
    if "leave" in route:
        assert stop is None
    else:
        assert stop == "K_abend3"
        game.naechste_szene()
        play(game, "stay")


def test_api_isolation(tmp_path):
    from fastapi.testclient import TestClient
    from server.app import erzeuge_app

    path = tmp_path / "test.json"
    client = TestClient(erzeuge_app(state_pfad=path, modell=MockModell(), continuous=True))
    assert client.post("/api/szene").json()["prompt"] == "v2"
    state = client.post("/api/wahl", json={"option_id": "o_mira"}).json()["zustand"]
    assert state["book"]["entries"][-1]["text"] == state["szene"]["text"]
    before = path.read_bytes()
    other = TestClient(erzeuge_app(state_pfad=path, modell=MockModell()))
    assert other.post("/api/neu").status_code == 409
    assert path.read_bytes() == before


def test_new_answer(game):
    play(game, "o_mira", "o_trinken", "o_komm")
    for choice in ("weiter", "answer"):
        game.pausieren()
        game.rueckkehr(30)
        game.naechste_szene()
        play(game, choice)
    game.pausieren()
    game.rueckkehr(30)
    assert "Ziel kennt" in game.naechste_szene()["text"]


def test_pause_counts_only_elapsed_time(game):
    play(game, "o_mira", "o_trinken", "o_komm")
    game.kanon.get("K11")["status"] = "weitergegeben"
    game.pausieren()
    assert game.rueckkehr(30)["tage"] == 18.5
    length = len(game.sitzung["book"]["entries"])
    game.pausieren()
    result = game.rueckkehr(14)
    assert result["tage"] == 0 and result["stopp_karte"] == "K_abend2"
    assert len(game.sitzung["book"]["entries"]) == length
