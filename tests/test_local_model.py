import json

import pytest

from server import local_model


PROPOSAL = {
    "kind": "wait",
    "target": None,
    "channel": None,
    "purpose": None,
    "attempt_mode": None,
    "utterance": None,
    "quantity": 7,
    "unit": "days",
    "contact_name": None,
    "question": None,
}


def _reply(proposal):
    return {
        "model": local_model.MODEL,
        "done": True,
        "done_reason": "stop",
        "message": {"role": "assistant", "content": json.dumps(proposal)},
    }


def test_roles_get_separate_schema_and_context(monkeypatch):
    requests = []
    reaction = {
        "dialogue": "Das weiß ich nicht.", "response": "open", "tone": "neutral", "introduced": False,
    }

    def fake_request(method, path, body=None, *, timeout):
        if path == "/api/tags":
            return {"models": [{"name": local_model.MODEL, "digest": local_model.MODEL_DIGEST}]}
        assert method == "POST"
        assert path == "/api/chat"
        requests.append(json.loads(body))
        return _reply((PROPOSAL, reaction, {"approved": True})[len(requests) - 1])

    monkeypatch.setattr(local_model, "_ollama", fake_request)
    assert local_model.interpret_intent("Sieben Tage warten.", {"public": "Tafel"}) == PROPOSAL
    context = {"known": [], "received": True}
    limits = {"profile": "beispiel"}
    assert local_model.react("Wo?", {"kind": "speak"}, context, output_limits=limits) == reaction
    intent, figure, review = requests
    assert all(packet["think"] is False and packet["stream"] is False for packet in requests)
    assert intent["format"] == local_model.INTENT_SCHEMA
    assert figure["format"] == local_model.REACTION_SCHEMA
    assert review["format"] == local_model.REVIEW_SCHEMA
    assert intent["messages"][0]["content"] != figure["messages"][0]["content"]
    assert json.loads(figure["messages"][1]["content"]) == {
        "action": "Wo?",
        "intent": {"kind": "speak"},
        "context": context,
    }
    assert json.loads(review["messages"][1]["content"]) == {
        "action": "Wo?",
        "context": context,
        "dialogue": reaction["dialogue"],
        "output_limits": limits,
    }


@pytest.mark.parametrize("changes", [
    {"kind": "invent"},
    {"quantity": True},
    {"quantity": 43201},
    {"question": " "},
    {"question": "A\nB"},
    {"new_fact": "erfunden"},
])
def test_rejects_malformed_proposals(monkeypatch, changes):
    monkeypatch.setattr(local_model, "_local_model_present", lambda: True)
    monkeypatch.setattr(local_model, "_ollama", lambda *args, **kwargs: _reply(PROPOSAL | changes))
    assert local_model.interpret_intent("Warte sieben Tage.", {}) is None


@pytest.mark.parametrize("entry", [
    {"name": local_model.MODEL, "digest": "anderes-modell"},
    {"name": local_model.MODEL, "digest": local_model.MODEL_DIGEST, "remote_host": "extern"},
])
def test_unapproved_model_does_not_receive_action(monkeypatch, entry):
    def fake_request(method, path, body=None, *, timeout):
        assert (method, path, body) == ("GET", "/api/tags", None)
        return {"models": [entry]}

    monkeypatch.setattr(local_model, "_ollama", fake_request)
    assert local_model.interpret_intent("Ich höre hin.", {}) is None


def test_offline_service_returns_no_proposal(monkeypatch):
    def offline(*args, **kwargs):
        raise TimeoutError

    monkeypatch.setattr(local_model, "_ollama", offline)
    assert local_model.interpret_intent("Ich höre hin.", {}) is None


def test_discards_unapproved_dialogue(monkeypatch):
    reaction = {"dialogue": "Morgen fährt die Fähre.", "response": "open", "tone": "neutral", "introduced": True}
    monkeypatch.setattr(local_model, "_local_model_present", lambda: True)
    results = iter([_reply(reaction), _reply({"approved": False})])
    monkeypatch.setattr(local_model, "_ollama", lambda *args, **kwargs: next(results))
    assert local_model.react("Wann?", {"kind": "speak"}, {"received": True}) == {
        "dialogue": None, "response": "open", "tone": "neutral", "introduced": False,
    }


def test_discards_invented_player_words(monkeypatch):
    proposal = PROPOSAL | {"kind": "speak", "quantity": None, "unit": None, "utterance": "Ich komme mit."}
    monkeypatch.setattr(local_model, "_local_model_present", lambda: True)
    monkeypatch.setattr(local_model, "_ollama", lambda *args, **kwargs: _reply(proposal))
    assert local_model.interpret_intent("Ich grüße Emil.", {}) == proposal | {"utterance": None}


def test_http_connection_does_not_follow_redirect(monkeypatch):
    class Redirect:
        status = 302

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            pass

    class Connection:
        def __init__(self, host, port, *, timeout):
            assert (host, port, timeout) == ("127.0.0.1", 11434, 1)

        def request(self, method, path, *, body, headers):
            assert (method, path, body) == ("GET", "/api/tags", None)

        def getresponse(self):
            return Redirect()

        def close(self):
            pass

    monkeypatch.setenv("HTTP_PROXY", "http://example.invalid:8000")
    monkeypatch.setattr(local_model.http.client, "HTTPConnection", Connection)
    assert local_model.interpret_intent("Ich höre hin.", {}) is None


def test_speech_cannot_make_agreement(monkeypatch):
    reaction = {"dialogue": None, "response": "accept", "tone": "neutral", "introduced": False}
    monkeypatch.setattr(local_model, "_local_model_present", lambda: True)
    monkeypatch.setattr(local_model, "_ollama", lambda *args, **kwargs: _reply(reaction))
    context = {"received": True, "allowed_responses": ["accept"]}
    assert local_model.react("Wie heißt du?", {"kind": "speak"}, context) is None
    assert local_model.react("Bleibst du hier?", {"kind": "invite"}, context) == reaction


def test_unreceived_words_never_reach_model(monkeypatch):
    def unexpected_call(*args, **kwargs):
        pytest.fail("Ohne belegten Empfang darf das Modell die Rede nicht erhalten.")

    monkeypatch.setattr(local_model, "_ollama", unexpected_call)
    assert local_model.react("Wer bist du?", {"kind": "speak"}, {"received": False}) is None


@pytest.mark.parametrize(("line", "introduced"), [
    ("Ich heiße Emil.", True),
    ("Kennst du Emil?", False),
])
def test_approved_introduction_requires_saying_own_name(monkeypatch, line, introduced):
    proposed = {"dialogue": line, "response": "acknowledge", "tone": "neutral", "introduced": True}
    results = iter([_reply(proposed), _reply({"approved": True})])
    monkeypatch.setattr(local_model, "_local_model_present", lambda: True)
    monkeypatch.setattr(local_model, "_ollama", lambda *args, **kwargs: next(results))
    result = local_model.react("Wie heißt du?", {"kind": "speak"}, {"received": True, "figure": "Emil"})
    assert result["introduced"] is introduced
