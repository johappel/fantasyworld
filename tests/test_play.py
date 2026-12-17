"""Prüft freies Spiel mit kontrollierten Modellvorschlägen und eigener Bibliothek."""
from concurrent.futures import ThreadPoolExecutor
import json
from threading import Barrier

import pytest
from fastapi.testclient import TestClient

from server import local_model, story
from server.library import Library, WorkSnapshot
from server.prototype import CAST, OPENINGS, WORK, create_app


@pytest.fixture(autouse=True)
def former_saves(monkeypatch):
    """Diese Datei prüft Spielstände der bisherigen Fassung, also ohne Erzählmarke."""
    monkeypatch.setattr(story, "mark", lambda *_: None)


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / "play.sqlite3")) as instance:
        yield instance


def start(client, role="custom", **settings):
    figures = {
        "jona": ("Jona Bergmann", 34, "Klavierstimmer und Klavierbauer"),
        "hannah": ("Hannah Reimers", 32, "Musiklehrerin und Bandleiterin"),
        "custom": ("Mira", 31, "Busfahrerin"),
    }
    name, age, occupation = figures[role]
    result = client.post("/api/start", json={
        "request_id": role, "role": role, "name": name, "age": age, "occupation": occupation,
        "profile": "youth", "status": "open",
        **settings,
    })
    assert result.status_code == 200
    return "/api/variants/" + result.json()["id"] + "/play"


def submit(client, path, text, head=None, order="erster", **confirmation):
    return client.post(path, json={
        "request_id": order, "expected_head": head, "text": text, **confirmation,
    })


@pytest.mark.parametrize("role,scene", [("jona", "Jonas Wohnung"), ("hannah", "Hannahs Notenplatz"), ("custom", "Krämergasse")])
def test_three_branched_starts_have_isolated_visible_state(client, monkeypatch, role, scene):
    monkeypatch.setattr(local_model, "interpret_intent", lambda *_: {"kind": "attempt", "attempt_mode": "sketch"})
    path = start(client, role)
    opening = client.get(path).json()
    assert opening["scene"] == scene
    assert opening["status"] == "bereit" and opening["head"] is None
    assert opening["chronicle"] == []
    assert opening["time_label"].startswith("Tag 1" if role == "jona" else "Seit dem Einstieg")
    if role == "custom":
        assert "Junge" in opening["visible_figures"][0]["name"]
        assert "Emil" not in str(opening)
    assert "Samstag" not in str(opening)
    action = "Ich zeichne die Umrisse auf die Innenseite meiner Hand."
    confirmed = submit(client, path, action).json()
    assert confirmed["status"] == "bestaetigt"
    assert confirmed["chronicle"][0]["input"] == action
    assert confirmed["elapsed_minutes"] == 1


def test_repeated_listening_replays_without_extra_events_and_stale_heads_conflict(client, monkeypatch):
    action = "Ich höre einfach zu."
    monkeypatch.setattr(local_model, "interpret_intent", lambda *_: {"kind": "listen"})
    path = start(client)
    first = submit(client, path, action).json()
    second = submit(client, path, action, first["head"], "zweiter").json()
    assert second["elapsed_minutes"] == 4
    assert [turn["input"] for turn in second["chronicle"]] == [action, action]
    assert submit(client, path, action).json() == first
    assert submit(client, path, "anders").status_code == 409
    assert submit(client, path, action, None, "dritter").status_code == 409
    assert client.get(path).json() == second


def test_concurrent_requests_have_one_confirmed_head(client, monkeypatch):
    path = start(client)
    barrier = Barrier(2, timeout=5)

    def intent(*_):
        barrier.wait()
        return {"kind": "listen"}

    monkeypatch.setattr(local_model, "interpret_intent", intent)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda key: submit(client, path, "Ich höre zu.", order=key), ["a", "b"]))
    assert sorted(result.status_code for result in results) == [200, 409]
    assert client.get(path).json()["elapsed_minutes"] == 2


def test_contact_requires_exact_confirmation_and_survives_reload(client, monkeypatch):
    path = start(client)
    text = "Ich möchte hier Rahel kennenlernen."
    monkeypatch.setattr(local_model, "interpret_intent", lambda *_: {"kind": "propose_contact", "contact_name": "Rahel", "purpose": "contact_here"})
    proposal = submit(client, path, text).json()
    assert proposal["status"] == "kontakt_bestaetigen"
    assert proposal["chronicle"] == []
    assert client.get(path).json() == proposal
    assert submit(client, path, text, order="falsch", confirm_contact="a" * 32).status_code == 409
    result = submit(client, path, text, order="ja", confirm_contact=proposal["contact_token"]).json()
    assert result["status"] == "bestaetigt"
    assert any(item["name"] == "Rahel" for item in result["visible_figures"])
    assert len(result["chronicle"]) == 1


def test_contacting_requires_delivery_and_isolates_heard_fragments(client, monkeypatch):
    path = start(client, "jona")
    requests = []
    proposals = iter([
        {"kind": "speak", "target": "hannah", "utterance": "Hörst du mich?"},
        {"kind": "speak", "target": "hannah", "utterance": "Ich bringe das Kabel.", "channel": "phone"},
        {"kind": "travel", "target": "gasse"},
        {"kind": "speak", "target": "junge-plan", "utterance": "Wie heißt du?"},
        {"kind": "speak", "target": "hannah", "utterance": "Hörst du mich?", "channel": "phone"},
    ])
    monkeypatch.setattr(local_model, "interpret_intent", lambda *_: next(proposals))

    def react(utterance, intent, context, **options):
        requests.append((utterance, context))
        return {"response": "acknowledge", "tone": "warm", "dialogue": "Ich heiße Emil." if context["figure"] == "Emil" else None, "introduced": True}

    monkeypatch.setattr(local_model, "react", react)
    missing = submit(client, path, "Hörst du mich?").json()
    assert missing["status"] == "klaerung" and not requests and missing["head"] is None
    answer = submit(client, path, "Ich denke über Wien nach. Ich sage am Telefon: Ich bringe das Kabel.", order="anruf").json()
    assert "Ich heiße Emil" not in answer["text"]
    street = submit(client, path, "Ich gehe in die Krämergasse.", answer["head"], "weg").json()
    introduce = submit(client, path, "Wie heißt du?", street["head"], "frage").json()
    assert "Ich heiße Emil." in introduce["text"]
    assert any(figure["name"] == "Emil" for figure in introduce["visible_figures"])
    submit(client, path, "Hörst du mich?", introduce["head"], "wieder")
    assert requests[0][0] == "Ich bringe das Kabel."
    assert "Wien" not in str(requests)
    assert requests[1][1]["own_heard_statements"] == []
    assert requests[2][1]["relationship"] == 1
    assert requests[2][1]["own_heard_statements"][0]["utterance"] == "Ich bringe das Kabel."


def test_invitation_refusal_and_consented_rescheduling(client, monkeypatch):
    path = start(client)
    offers = iter([
        {"kind": "invite", "target": "junge-plan", "utterance": "Warte hier bei mir.", "purpose": "meet_here"},
        {"kind": "wait", "unit": "minutes", "quantity": 24},
        {"kind": "invite", "target": "junge-plan", "utterance": "Warte hier bei mir.", "purpose": "meet_here"},
        {"kind": "confirm_proposal", "target": "junge-plan"},
        {"kind": "wait", "unit": "minutes", "quantity": 10},
        {"kind": "wait", "unit": "minutes", "quantity": 6},
    ])
    verdicts = iter(["decline", "accept"])
    monkeypatch.setattr(local_model, "interpret_intent", lambda *_: next(offers))
    monkeypatch.setattr(local_model, "react", lambda *_, **options: {"response": next(verdicts), "tone": "neutral"})
    head = None
    results = []
    for index, wording in enumerate(["Warte hier bei mir.", "Ich warte 24 Minuten.", "Warte hier bei mir.",
                                     "Ja, ich bestätige die Absprache.", "Ich warte 10 Minuten.", "Ich warte 6 Minuten."]):
        result = submit(client, path, wording, head, str(index)).json()
        if index == 3:
            assert result["status"] == "absprache_bestaetigen"
            assert result["head"] == head
            assert result["text"].startswith("Möchtest du dein Angebot verbindlich bestätigen?")
            result = submit(client, path, wording, head, "3-ja", confirm_agreement=result["agreement_token"]).json()
        head = result["head"]
        results.append(result)
    assert "lasse ich mich nicht ein" in results[0]["text"]
    assert "kannst" in results[2]["text"] and results[3]["text"] == "Du bestätigst die Absprache."
    assert any(figure["id"] == "junge-plan" for figure in results[4]["visible_figures"])
    assert "geht in die Buchhandlung" in results[5]["text"]


def test_deadlines_hold_until_explicit_consent_without_advancing_on_failure(client, monkeypatch):
    path = start(client, "jona")
    monkeypatch.setattr(local_model, "interpret_intent", lambda *_: {"kind": "wait", "unit": "minutes", "quantity": 40})
    stopped = submit(client, path, "Ich warte 40 Minuten.").json()
    assert stopped["status"] == "schutz" and stopped["elapsed_minutes"] == 0
    assert stopped["head"] is None and stopped["chronicle"] == []
    assert client.get(path).json() == stopped
    monkeypatch.setattr(local_model, "interpret_intent", lambda *_: None)
    failed = submit(client, path, "Ich gehe los.", order="offline")
    assert failed.status_code == 503
    assert client.get(path).json() == stopped
    confirmed = submit(client, path, stopped["pending_input"], order="bewusst", confirm_time=stopped["time_token"]).json()
    assert confirmed["elapsed_minutes"] == 40
    assert len(confirmed["chronicle"]) == 1


def test_known_protected_threshold_does_not_progress(client, monkeypatch):
    path = start(client)
    proposals = iter([
        {"kind": "travel", "target": "buchhandlung"},
        {"kind": "inspect", "target": "schwelle"},
        {"kind": "wait", "unit": "days", "quantity": 7},
    ])
    monkeypatch.setattr(local_model, "interpret_intent", lambda *_: next(proposals))
    entered = submit(client, path, "Ich gehe in den Laden.").json()
    assert "Samstag" not in str(entered)
    read = submit(client, path, "Ich lese die Innenseite der Schwelle.", entered["head"], "lesen").json()
    assert "Samstag, 18 Uhr" in read["text"]
    stopped = submit(client, path, "Ich warte sieben Tage.", read["head"], "lang").json()
    assert stopped["status"] == "schutz" and "time_token" not in stopped
    assert stopped["head"] == read["head"] and stopped["elapsed_minutes"] == read["elapsed_minutes"]


def test_existing_incompatible_journal_is_preserved(client, monkeypatch, tmp_path):
    path = start(client)
    variant_id = path.split("/")[-2]
    snapshot = WorkSnapshot(version=1, **WORK, characters=list(CAST.values()), openings=OPENINGS)
    library = Library(tmp_path / "play.sqlite3", snapshot)
    prior = library.append_journal(variant_id, None, "vorher", {
        "id": "eins", "minute": 0, "place": "Probe", "causes": ["seed"], "changes": [],
    }, initial={"minute": 0})
    assert client.get(path).status_code == 409
    assert submit(client, path, "Hallo").status_code == 409
    assert library.load_journal(variant_id) == prior


def test_confirmed_seven_day_jump_uses_exact_unit_and_separate_timed_events(client, monkeypatch, tmp_path):
    path = start(client, "jona")
    monkeypatch.setattr(local_model, "interpret_intent", lambda *_: {"kind": "wait", "quantity": 7, "unit": "days"})
    text = "Ich warte sieben Tage."
    proposal = submit(client, path, text).json()
    assert "7 Tage" in proposal["text"] and proposal["elapsed_minutes"] == 0
    confirmed = submit(client, path, text, order="ja", confirm_time=proposal["time_token"]).json()
    assert confirmed["elapsed_minutes"] == 10080
    assert len(confirmed["chronicle"]) == 1
    snapshot = WorkSnapshot(version=1, **WORK, characters=list(CAST.values()), openings=OPENINGS)
    persisted = Library(tmp_path / "play.sqlite3", snapshot).load_journal(path.split("/")[-2])
    assert [step["event"]["minute"] for step in persisted["steps"]] == [30, 48, 10080]


def test_mixed_quoted_speech_cannot_include_private_thoughts(client, monkeypatch):
    path = start(client, "jona")
    wording = "Ich denke über Wien nach. „Ich bringe das Kabel.“ Ich frage mich, ob ich umziehe."
    responses = []
    monkeypatch.setattr(local_model, "react", lambda *args, **kwargs: responses.append(args))
    monkeypatch.setattr(local_model, "interpret_intent", lambda *_: {
        "kind": "speak", "target": "hannah", "channel": "phone", "utterance": wording,
    })
    result = submit(client, path, wording).json()
    assert result["status"] == "klaerung" and not responses and result["head"] is None


def test_confirmed_personal_phone_contact_does_not_send_until_called(client, monkeypatch):
    path = start(client)
    wording = "Ich möchte Rahel als erreichbaren Telefonkontakt aufnehmen."
    monkeypatch.setattr(local_model, "interpret_intent", lambda *_: {
        "kind": "propose_contact", "contact_name": "Rahel", "purpose": "contact_phone",
    })
    pending = submit(client, path, wording).json()
    assert "späteren Anruf" in pending["text"]
    confirmed = submit(client, path, wording, order="ok", confirm_contact=pending["contact_token"]).json()
    recipient = next(contact for contact in confirmed["available_contacts"] if contact["name"] == "Rahel")
    calls = []

    def answer(action, intent, figure, **options):
        calls.append((action, figure))
        return {"response": "acknowledge", "tone": "neutral"}

    monkeypatch.setattr(local_model, "react", answer)
    monkeypatch.setattr(local_model, "interpret_intent", lambda *_: {
        "kind": "speak", "target": recipient["id"], "channel": "phone", "utterance": "Hörst du mich?",
    })
    assert not calls and recipient not in confirmed["visible_figures"]
    called = submit(client, path, "Hörst du mich?", confirmed["head"], "anruf").json()
    assert "Rahel:" in called["text"] and len(calls) == 1
    assert calls[0][1]["speaker"] == "die anrufende Person"


def test_listening_duration_and_silent_refusal_do_not_deliver_words(client, monkeypatch):
    path = start(client)
    proposals = iter([{"kind": "refuse"}, {"kind": "listen", "quantity": 10, "unit": "minutes"}])
    monkeypatch.setattr(local_model, "interpret_intent", lambda *_: next(proposals))
    monkeypatch.setattr(local_model, "react", lambda *_: pytest.fail("Unerwartete Zustellung"))
    refused = submit(client, path, "Für mich entscheide ich: Das mache ich nicht.").json()
    assert refused["elapsed_minutes"] == 0 and "Entschluss" in refused["text"]
    listened = submit(client, path, "Ich höre zehn Minuten lang zu.", refused["head"], "hören").json()
    assert listened["elapsed_minutes"] == 10


def test_long_dialogue_stays_in_chronicle_without_filling_model_context(client, monkeypatch):
    limits = "Keine Erzählung mit persönlicher Gewalt. Auch die zweite Grenze gilt."
    path = start(client, limits=limits)
    monkeypatch.setattr(local_model, "interpret_intent", lambda text, _: {
        "kind": "speak", "target": "junge-plan", "utterance": text,
    })
    contexts = []

    def answer(_, __, figure, *, output_limits):
        contexts.append(figure["own_heard_statements"])
        assert output_limits == {"profile": "youth", "limits": limits, "romance": False}
        return {"response": "acknowledge", "tone": "neutral"}

    monkeypatch.setattr(local_model, "react", answer)
    head = None
    statements = [f"Beitrag {i}. " + "Äußerung " * 54 for i in range(10)]
    for i, words in enumerate(statements):
        result = submit(client, path, words, head, str(i)).json()
        head = result["head"]
    assert contexts[-1][-1]["utterance"] == statements[-2].strip()
    assert all(len(json.dumps(history, ensure_ascii=False).encode("utf-8")) <= 1000 for history in contexts)
    assert [turn["input"] for turn in result["chronicle"]] == [words.strip() for words in statements]

