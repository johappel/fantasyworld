import httpx
import pytest
from fastapi.testclient import TestClient

from narrator.llm import ClaudeModell, MockModell, ModellFehler
from server.app import erzeuge_app


@pytest.fixture
def client(tmp_path):
    return TestClient(erzeuge_app(state_pfad=tmp_path / "stand.json", modell=MockModell(), seed=1))


def test_spielverlauf_ueber_die_api(client):
    z = client.get("/api/zustand").json()
    assert z["phase"] == "ruhe" and z["erzaehler"] == "mock" and z["kanon_ok"] is True
    z = client.post("/api/szene").json()
    assert z["szene"]["karte"] == "K_abend1" and len(z["szene"]["optionen"]) == 4
    r = client.post("/api/wahl", json={"option_id": "o_torwen"}).json()
    assert r["zustand"]["szene"]["karte"] == "K_torwen1"
    client.post("/api/wahl", json={"option_id": "o_schuld"})
    assert any(b["name"] == "Torwen" and b["vertrauen"] == 2 for b in client.get("/api/zustand").json()["beziehungen"])
    assert [c["id"] for c in client.get("/api/chronik").json()][-2:] == ["e_K_abend1", "e_K_torwen1"]


def test_fehlerfaelle(client):
    assert client.post("/api/wahl", json={"option_id": "x"}).status_code == 409      # keine Szene
    assert client.post("/api/pause").status_code == 200
    assert client.post("/api/szene").status_code == 409                              # pausiert
    assert client.post("/api/rueckkehr", json={"tage": -1}).status_code == 422
    assert client.post("/api/rueckkehr", json={"tage": 0}).json()["phase"] == "ruhe"


def test_pause_und_rueckkehr_ueber_die_api(client):
    client.post("/api/szene")
    assert client.post("/api/pause").status_code == 409                              # mitten in einer Szene
    for o in ("o_mira", "o_trinken", "o_nacht"):
        client.post("/api/wahl", json={"option_id": o})
    assert client.post("/api/szene").json()["welt_ruht"] is True
    assert client.post("/api/pause").json()["phase"] == "pause"
    z = client.post("/api/rueckkehr", json={"tage": 20}).json()
    assert z["rueckblick"]["stopp_karte"] == "K11" and z["weltuhr"]["jetzt"]["monat"] == 3


def test_spielstand_ueberlebt_neustart(tmp_path):
    pfad = tmp_path / "stand.json"
    c1 = TestClient(erzeuge_app(state_pfad=pfad, modell=MockModell(), seed=1))
    c1.post("/api/szene"); c1.post("/api/wahl", json={"option_id": "o_hesch"})
    c2 = TestClient(erzeuge_app(state_pfad=pfad, modell=MockModell(), seed=1))
    assert c2.get("/api/zustand").json()["szene"]["karte"] == "K_hesch1"
    assert c2.post("/api/neu").json()["szene"] is None


def test_weboberflaeche_wird_ausgeliefert(client):
    r = client.get("/")
    assert r.status_code == 200 and "Geschichtenwelt" in r.text
    assert client.get("/app.js").status_code == 200


def test_claude_anfrage_form_und_fehler(monkeypatch):
    gesehen = {}

    def falsch(url, **kw):
        gesehen.update(url=url, **kw)
        return httpx.Response(200, json={"content": [{"type": "text", "text": "{}"}]}, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "post", falsch)
    m = ClaudeModell("geheim", base_url="https://example.invalid")
    assert m.antworte("sys", "nutzer", {}) == "{}"
    assert gesehen["url"] == "https://example.invalid/v1/messages"
    assert gesehen["json"]["model"] == "claude-sonnet-5-5" and gesehen["json"]["system"] == "sys"
    assert gesehen["headers"]["x-api-key"] == "geheim"

    def kaputt(url, **kw):
        raise httpx.ConnectError("geheim im Text?")

    monkeypatch.setattr(httpx, "post", kaputt)
    with pytest.raises(ModellFehler) as e:
        m.antworte("s", "n", {})
    assert "geheim" not in str(e.value)
