"""Durchläufe im freien Kolmsfurt und Schutz der Spielersicht."""
import json

import pytest
from fastapi.testclient import TestClient

from engine.free import FreeGame
from engine.spiel import SpielFehler
from narrator.erzaehler import FreeNarrator
from narrator.llm import MockModell
from server.app import erzeuge_app


@pytest.fixture
def game(kanon, tmp_path):
    g = FreeGame(kanon, FreeNarrator(MockModell()), pfad=tmp_path / "free.json")
    g.start()
    return g


def test_dialog(game):
    game.act("Ich frage Torwen, was er schnitzt")
    game = FreeGame.laden(game.pfad, game.erzaehler)
    for i in range(10):
        game.act(f"Und warum {i}?")
    assert game.sitzung["focus"] == "Torwen"
    assert game.kanon.get("r_P1_Torwen")["vertrauen"]["gesamt"] == 1
    game.act("Ich will nicht ins Schilfland gehen")
    assert game.place == "Schenke"
    game.act("Ich gehe ins Schilfland")
    with pytest.raises(SpielFehler):
        game.act("Ich frage Mira nach Torwen")
    game.act("Ich warte 2 Tage")
    game.act("Ich frage Torwen nach dem Pegel")
    assert "Kerbe trifft" in game.sitzung["book"]["entries"][-1]["text"]


def test_route(game):
    with pytest.raises(SpielFehler):
        game.act("Ich zeige Hesch den Weg")
    game.act("Ich gehe ins Schilfland")
    game.act("Ich suche einen Schilfweg")
    game.act("Ich gehe in die Schenke")
    game.act("Ich zeige Hesch den Weg")
    game.act("Ich warte 4 Tage")
    assert game.state("Brand")["kontrolle"] == "Schilfweg"
    assert game.state("Hesch")["ort"] == "Kolmsfurt"
    assert "Spuren am Ufer" not in json.dumps(game.zustand())
    game.act("Ich gehe zur Furt")
    assert "erste Fuhre" in game.sitzung["book"]["entries"][-1]["text"]
    assert not game.kanon.pruefen()


@pytest.mark.parametrize("helped", [True, False])
def test_deadline(game, helped):
    if helped:
        game.act("Ich helfe Mira beim Abräumen")
    game.act("Ich warte 3 Tage")
    assert game.kanon.get("r_Mira_Hesch")["vertrauen"]["gesamt"] == int(helped)
    assert ("nasse Säcke" in game.state("Hesch")["ernte"]) != helped
    with pytest.raises(SpielFehler):
        game.act("Ich zeige Hesch den Weg")
    game.act("Ich gehe zur Furt")
    game.act("Ich warte 2 Tage")
    game.act("Ich helfe Hesch beim Wiegen")
    with pytest.raises(SpielFehler):
        game.act("Ich helfe Hesch beim Wiegen")
    game.act("Ich warte 2 Tage")
    assert "Hesch" not in game.cast()
    game.act("Ich warte 5 Tage")
    assert game.market_open()


def test_api(tmp_path):
    path = tmp_path / "save.json"
    client = TestClient(erzeuge_app(state_pfad=path, modell=MockModell(), free=True))
    start = client.get("/api/zustand").json()
    assert start["prompt"] == "v4" and start["version"] == 3
    before = path.read_bytes()
    for url, body in [("wahl", {"auto": True}), ("szene", {}), ("handlung", {"text": " "})]:
        assert client.post("/api/" + url, json=body).status_code == 409
    assert path.read_bytes() == before
    for _ in range(2):
        client.post("/api/pause")
        z = client.post("/api/rueckkehr", json={"tage": 14}).json()
    assert z["weltuhr"]["jetzt"]["tag"] == 12
    assert client.get("/api/chronik").json() == z["chronik"]
    assert all("Protagonist" in row["beteiligte"] for row in z["chronik"])
    other = TestClient(erzeuge_app(state_pfad=path, modell=MockModell(), continuous=True))
    assert other.post("/api/neu").status_code == 409


def test_context(game):
    class Spy:
        def antworte(self, system, nutzer, daten):
            self.last = nutzer
            return '{"erzaehlung":"Brand verbeugt sich."}'

    spy = Spy()
    game.erzaehler = FreeNarrator(spy)
    game.act("Ich frage Mira nach der Nachtigall")
    game.act("Ich frage Torwen nach Wasser")
    assert "Nachtigall" not in spy.last and "ertrank" not in spy.last
    assert game.sitzung["book"]["entries"][-1]["source"] == "kanon-fallback"
    game.act("Und dann?")
    assert "Wasser" in spy.last



def test_listening_and_hesitation(game):
    for text, fragment in [
        ("Ich sehe mich um", "siebzehnten"),
        ("ich höre genauer hin", "zweite"),
        ("Ich warte 7 Tage", "nasse Säcke"),
        ("hmm", "Naht"),
        ("Ich sehe mich um", "Packst du mit an"),
    ]:
        game.act(text)
        assert fragment in game.sitzung["book"]["entries"][-1]["text"]
        game = FreeGame.laden(game.pfad, game.erzaehler)
    assert game.can_rescue()
    game.act(game.zustand()["hints"][0])
    assert game.kanon.get("r_P1_Hesch")["vertrauen"]["gesamt"] == 1
    game.act("Ich warte 1 Tag")
    assert game.state("Hesch")["sorge"] == "Beim Trocknen"
    assert not game.can_rescue()


def test_missed_second_chance(game):
    game.act("Ich warte 7 Tage")
    game.act("Ich warte 1 Tag")
    assert not game.can_rescue()
    assert game.state("Hesch")["sorge"] == "Saatgut verloren"
    with pytest.raises(SpielFehler):
        game.act("Ich rette das Korn")
