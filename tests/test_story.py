"""Erzählmodus der Jona-Geschichte mit ersetztem Modell, ohne Netz und Schlüssel."""
import json
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from fastapi.testclient import TestClient

from server import openrouter, story
from server.prototype import create_app

# Darf vor seiner Freigabe weder in Anfragen noch in Texten stehen.
NEVER = ("hinterlegt", "Archivar", "aufbewahrt", "Margarete", "1964", "eingezogen", "Archiv der Wege")


def reply(content) -> tuple[int, str]:
    return 200, json.dumps({"choices": [{"message": {"content": json.dumps(content)}}]})


def narration(number=0, **changes):
    return {
        "erzaehltext": f"Erzählung {number}.", "neue_fakten": [],
        "vorschlaege": {"erster": "Ich sehe mich um.", "zweiter": "Ich höre zu.", "dritter": "Ich gehe los."},
        **changes,
    }


class Model:
    """Ersetzt den Netzzugriff und hält die Anfragen fest."""

    def __init__(self):
        self.sent = []
        self.reading = {"ziel": "", "handlung": "", "dauer_minuten": 0}
        self.queue = []

    def __call__(self, key, payload):
        request = json.loads(payload["messages"][1]["content"])
        self.sent.append(request)
        if self.queue:
            return self.queue.pop(0)
        if "handlungen" in request:
            return reply(self.reading)
        if "eroeffnungsszene" in request and "zug" not in request:
            return reply({"vorschlaege": narration()["vorschlaege"]})
        return reply(narration(len(self.sent)))


@pytest.fixture
def model(monkeypatch):
    fake = Model()
    monkeypatch.setenv("OPENROUTER_API_KEY", "nur-test")
    monkeypatch.setattr(openrouter, "post", fake)
    return fake


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / "story.sqlite3")) as instance:
        yield instance


def start(client, order="eins"):
    result = client.post("/api/start", json={
        "request_id": order, "role": "jona", "name": "Jona Bergmann", "age": 34,
        "occupation": "Klavierstimmer und Klavierbauer", "profile": "adult", "status": "open",
    })
    assert result.status_code == 200
    return "/api/variants/" + result.json()["id"]


class Game:
    def __init__(self, client, order="eins"):
        self.client, self.path = client, start(client, order)
        self.state = client.get(self.path + "/play").json()
        self.number = 0

    def send(self, text=""):
        self.number += 1
        body = {"request_id": f"zug-{self.number}", "expected_head": self.state["head"]}
        body.update({"text": text} if text else {"proceed": True})
        result = self.client.post(self.path + "/story", json=body)
        if result.status_code == 200:
            self.state = result.json()
        return result


def test_start_needs_no_model_and_names_missing_key(client, monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    game = Game(client)
    assert game.state["mode"] == "story" and game.state["status"] == "bereit"
    assert game.state["suggestions"] == [] and "OPENROUTER_API_KEY" in game.state["notice"]
    for result in (client.post(game.path + "/story/suggestions"), game.send()):
        assert result.status_code == 503 and "OPENROUTER_API_KEY" in result.json()["detail"]
    assert client.get(game.path + "/play").json()["head"] is None


def test_opening_suggestions_cost_no_time_and_are_kept(client, model):
    game = Game(client)
    first = client.post(game.path + "/story/suggestions").json()
    assert len(first["suggestions"]) == 3 and first["head"] is None and first["elapsed_minutes"] == 0
    assert client.get(game.path + "/play").json() == first
    client.post(game.path + "/story/suggestions")
    assert len(model.sent) == 1


def test_proceeding_runs_through_the_episode_and_ends(client, model):
    game = Game(client)
    texts, minutes = [], [0]
    while game.state["status"] != "ende":
        assert game.send().status_code == 200
        assert len(game.state["chronicle"]) <= 11
        texts.append(game.state["chronicle"][-1]["text"])
        minutes.append(game.state["elapsed_minutes"])
    assert minutes == sorted(set(minutes))
    story_text = " ".join(texts)
    for sentence in ("Elisabeths eigener", "Samstag, 18 Uhr", "Ende der ersten Episode", "Lotte"):
        assert sentence in story_text
    assert game.state["suggestions"] == []
    assert game.send().status_code == 409
    sent = json.dumps(model.sent, ensure_ascii=False)
    for word in NEVER:
        assert word not in sent and word not in story_text
    # Walters Warnung erreicht das Modell erst mit dem Anruf.
    before_call = next(i for i, request in enumerate(model.sent) if "Walter" in json.dumps(request))
    assert before_call >= 5


def test_sentences_of_the_program_appear_once(client, model):
    game = Game(client)
    line = "Aus der Wohnung über dem Buchladen klingt „Von guten Mächten“."
    model.queue = [reply(narration(erzaehltext=f"Es ist kalt. {line}\n\n{line}"))]
    game.send()
    text = game.state["chronicle"][-1]["text"]
    assert text.startswith("Es ist kalt.") and text.count("Von guten Mächten") == 1


def test_data_holds_no_backstory():
    text = json.dumps(story.DATA, ensure_ascii=False)
    for word in NEVER:
        assert word not in text
    assert story.DATA["vorlaeufig"]


def test_free_input_is_read_but_the_server_decides(client, model):
    game = Game(client)
    model.reading = {"ziel": "", "handlung": "kabel_fragen", "dauer_minuten": 0}
    game.send("Ich frage sie, welches Kabel")
    assert "Klinkenkabel" in game.state["chronicle"][-1]["text"]
    assert game.state["time_label"].endswith("06:43 Uhr")

    # Nicht Erreichbares und unbekannte Kennungen bewirken keine Ereignisse.
    model.reading = {"ziel": "mond", "handlung": "finale", "dauer_minuten": 0}
    game.send("Ich rufe das Ende herbei.")
    assert game.state["scene"] == "Jonas Wohnung" and game.state["elapsed_minutes"] == 3

    # Der Weg zur Schule hält beim ersten neuen Anlass in der Gasse an.
    model.reading = {"ziel": "musikschule", "handlung": "", "dauer_minuten": 0}
    game.send("Ich mach mmich auf dem Weg zu Musikschule")
    assert game.state["scene"] == "Krämergasse"
    assert "Von guten Mächten" in game.state["chronicle"][-1]["text"]
    assert [figure["name"] for figure in game.state["visible_figures"]] == [
        "Junge mit Brille und Stadtplan", "Frau Hesse, die Bäckerin",
    ]

    # Warten lässt fällige Ereignisse eintreten.
    model.reading = {"ziel": "", "handlung": "", "dauer_minuten": 20}
    game.send("Ich warte.")
    assert "7:30 Uhr" in game.state["chronicle"][-1]["text"]
    assert all("Junge" not in figure["name"] for figure in game.state["visible_figures"])


def test_a_long_absence_still_ends_the_episode(client, model):
    game = Game(client)
    model.reading = {"ziel": "", "handlung": "", "dauer_minuten": 9999}
    for _ in range(3):
        game.send("Ich bleibe den ganzen Tag im Bett.")
        if game.state["status"] == "ende":
            break
    assert game.state["status"] == "ende"
    assert "Ich war im Buchladen" in game.state["chronicle"][-1]["text"]


@pytest.mark.parametrize("bad", [
    (500, "Fehler"),
    (200, "kein json"),
    reply(narration(vorschlaege={"erster": "A", "zweiter": "a", "dritter": "B"})),
    reply(narration(vorschlaege={"erster": "A", "zweiter": " ", "dritter": "B"})),
    reply(narration(erzaehltext="")),
])
def test_one_retry_then_nothing_is_saved(client, model, bad):
    game = Game(client)
    model.queue = [bad]
    assert game.send().status_code == 200 and len(model.sent) == 2
    head, elapsed = game.state["head"], game.state["elapsed_minutes"]

    model.queue = [bad, bad]
    failed = game.send()
    assert failed.status_code == 503 and "keine Spielzeit" in failed.json()["detail"]
    current = client.get(game.path + "/play").json()
    assert current["head"] == head and current["elapsed_minutes"] == elapsed
    assert len(current["chronicle"]) == 1


def test_rejected_key_is_not_retried_or_echoed(client, model):
    game = Game(client)
    model.queue = [(401, "nur-test ist ungültig")]
    failed = game.send()
    assert failed.status_code == 503 and "nur-test" not in failed.text and len(model.sent) == 1


def test_repeated_delivery_creates_one_turn(client, model):
    game = Game(client)
    body = {"request_id": "doppelt", "expected_head": None, "proceed": True}
    first = client.post(game.path + "/story", json=body).json()
    calls = len(model.sent)
    assert client.post(game.path + "/story", json=body).json() == first
    assert len(model.sent) == calls and len(first["chronicle"]) == 1
    assert client.post(game.path + "/story", json={**body, "proceed": False, "text": "Anders"}).status_code == 409
    assert client.post(game.path + "/story", json={**body, "request_id": "neu"}).status_code == 409


def test_concurrent_clicks_confirm_one_turn(client, model, monkeypatch):
    game = Game(client)
    barrier = Barrier(2, timeout=5)

    def slow(key, payload):
        barrier.wait()
        return model(key, payload)

    monkeypatch.setattr(openrouter, "post", slow)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda order: client.post(game.path + "/story", json={
            "request_id": order, "expected_head": None, "proceed": True,
        }), ["a", "b"]))
    assert sorted(result.status_code for result in results) == [200, 409]
    assert len(client.get(game.path + "/play").json()["chronicle"]) == 1


def test_modes_do_not_mix(client, model, monkeypatch, tmp_path):
    game = Game(client)
    old_route = client.post(game.path + "/play", json={"request_id": "x", "expected_head": None, "text": "Hallo"})
    assert old_route.status_code == 409
    with monkeypatch.context() as patch:
        patch.setattr(story, "mark", lambda *_: None)
        former = start(client, "frueher")
    assert "mode" not in client.get(former + "/play").json()
    body = {"request_id": "y", "expected_head": None, "proceed": True}
    assert client.post(former + "/story", json=body).status_code == 409
    for invalid in ({}, {"text": "beides", "proceed": True}):
        result = client.post(game.path + "/story", json={"request_id": "z", "expected_head": None, **invalid})
        assert result.status_code == 422


QUINN = (
    'Quinn ist schockeirt, zeigt es aber nicht diekt offen ... "das tuht mir leid, wie heeist du denn?" '
    'fragst sie ihn ... "wenn du willst können wie als aller erstes gemeiunsam zur polizeistation gehen '
    'und da nach deiner schwester lotte fragen"'
)
# Jonas Sicht gehört nicht in andere Einstiege.
JONAS_ONLY = ("Wien", "Du bist Jona", "Flügel", "Musikschule am Wall um", "Samstag, 18 Uhr")


def open_game(client, role):
    name, age, occupation = {
        "hannah": ("Hannah Reimers", 32, "Musiklehrerin und Bandleiterin"), "custom": ("Quinn", 27, "Kurierin"),
    }[role]
    created = client.post("/api/start", json={
        "request_id": role, "role": role, "name": name, "age": age, "occupation": occupation,
        "profile": "adult", "status": "open",
    }).json()
    game = Game.__new__(Game)
    game.client, game.path, game.number = client, "/api/variants/" + created["id"], 0
    game.state = client.get(game.path + "/play").json()
    return game


@pytest.mark.parametrize("role,scene", [("hannah", "Hannahs Notenplatz"), ("custom", "Krämergasse")])
def test_every_new_start_is_narrated_without_jonas_view(client, model, role, scene):
    game = open_game(client, role)
    assert game.state["mode"] == "story" and game.state["scene"] == scene
    assert game.state["time_label"].startswith("Seit dem Einstieg")
    assert len(client.post(game.path + "/story/suggestions").json()["suggestions"]) == 3
    for _ in range(4):
        assert game.send().status_code == 200
        assert game.state["scene"] == scene and game.state["status"] == "bestaetigt"
    sent = json.dumps(model.sent, ensure_ascii=False)
    for word in (*NEVER, *JONAS_ONLY):
        assert word not in sent


def test_open_input_keeps_every_word_and_lets_the_figure_answer(client, model):
    game = open_game(client, "custom")
    model.reading = {"ziel": "", "handlung": "emil", "dauer_minuten": 0, "begleiter": ""}
    assert game.send(QUINN).status_code == 200
    reading, narrator = model.sent
    assert reading["eingabe"] == QUINN == narrator["zug"]["eingabe"]
    assert "Der Junge heißt Emil." in narrator["wahrnehmbar"]
    assert any("Lotte" in line for line in narrator["figuren"]["Emil"])
    assert game.state["visible_figures"][0]["name"] == "Emil"

    model.reading = {"ziel": "musikschule", "handlung": "", "dauer_minuten": 0, "begleiter": "emil"}
    game.send("Komm, wir gehen zusammen los.")
    assert game.state["scene"] == "Musikschule am Wall"
    assert [figure["name"] for figure in game.state["visible_figures"]] == ["Emil"]


def test_input_length_is_limited_to_the_field(client, model):
    game = open_game(client, "custom")
    assert game.send("a" * 2000).status_code == 200
    assert game.send("a" * 2001).status_code == 422
