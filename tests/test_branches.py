"""Prüfung der isolierten Testzweige mit temporärer Bibliothek."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import sqlite3

import pytest
from fastapi.testclient import TestClient

from server import journal
from server.prototype import create_app

ROOT = "/api/author"
BRANCHES = f"{ROOT}/branches"
HEADERS = {"X-Preview-Code": "freigabe-fuer-test"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("FANTASY_PREVIEW_CODE", HEADERS["X-Preview-Code"])
    return TestClient(create_app(tmp_path / "branches.sqlite3"), headers=HEADERS)


def start(client, cut, perspective="jona"):
    response = client.post(BRANCHES, json={"cut": cut, "perspective": perspective})
    assert response.status_code == 200, response.text
    return response.json()


def advance(client, branch, request_id):
    return client.post(
        f"{BRANCHES}/{branch['id']}/advance",
        json={"head": branch["head"], "request_id": request_id},
    )


def test_protection_and_invalid_inputs(tmp_path, monkeypatch):
    monkeypatch.setenv("FANTASY_PREVIEW_CODE", HEADERS["X-Preview-Code"])
    with TestClient(create_app(tmp_path / "private.sqlite3")) as app:
        item = f"{BRANCHES}/{'0' * 32}"
        for method, url in [
            ("GET", f"{ROOT}/cuts"), ("POST", BRANCHES), ("GET", item),
            ("POST", f"{item}/advance"), ("POST", f"{item}/restart"), ("DELETE", item),
        ]:
            assert app.request(method, url, json={}).status_code == 403
        assert app.get(f"{ROOT}/cuts", headers={"X-Preview-Code": "falsch"}).status_code == 403
        for changes in ({"cut": "E2"}, {"perspective": "custom"}, {"event": "C6c"}):
            body = {"cut": "C1-before", "perspective": "jona", **changes}
            assert app.post(BRANCHES, headers=HEADERS, json=body).status_code == 422


def test_open_without_configured_code(tmp_path, monkeypatch):
    monkeypatch.delenv("FANTASY_PREVIEW_CODE", raising=False)
    with TestClient(create_app(tmp_path / "open.sqlite3")) as app:
        assert app.get(f"{ROOT}/cuts").status_code == 200
        branch = start(app, "C1-before")
        item = f"{BRANCHES}/{branch['id']}"
        assert app.get(item).status_code == 200
        assert advance(app, branch, "offen").status_code == 200
        assert app.post(f"{item}/restart").status_code == 200
        assert app.delete(item).status_code == 204


def test_catalog_and_ordered_cuts(client):
    response = client.get(f"{ROOT}/cuts")
    assert response.headers["Cache-Control"] == "no-store"
    catalog = response.json()
    assert [episode["id"] for episode in catalog["episodes"]] == [f"E{i}" for i in range(1, 7)]
    assert catalog["episodes"][0]["available"]
    assert all(not episode["available"] and episode["reason"] for episode in catalog["episodes"][1:])
    assert len(catalog["cuts"]) == 16
    assert "gegen 7 Uhr" in catalog["cuts"][2]["label"]
    branch = start(client, "C1-before")
    for item in ["C1", "C2", "C3", "C4", "C5", "C6a", "C6b", "C6c"]:
        assert branch["next"]["id"] == item
        response = advance(client, branch, f"confirm-{item}")
        assert response.status_code == 200, response.text
        branch = response.json()
        assert branch["position"]["id"] == f"{item}-after"
    assert branch["next"] is None
    assert advance(client, branch, "beyond").status_code == 409
    assert client.get("/api/variants").json() == []


def test_perspectives_show_only_known_evidence(client):
    before = start(client, "C6a-before")
    assert "Widmung" not in str(before["recap"])
    at_question = advance(client, advance(client, before, "anruf").json(), "frage").json()
    assert "Widmung" in str(at_question["recap"])
    assert "um das Telefon" not in str(at_question)
    after = advance(client, at_question, "bitte").json()
    assert "um das Telefon" in str(after["recap"])

    hannah = start(client, "C6b-before", "hannah")
    assert "was los ist" not in str(hannah["recap"])
    question = advance(client, hannah, "frage").json()
    assert "was los ist" in str(question["recap"])
    after = advance(client, question, "bitte").json()
    assert after["recap"] == question["recap"]
    for hidden in ["Elisabeth", "Wien", "Lotte", "Flügel"]:
        assert hidden not in str(after)
    assert all(entry["source"] for entry in question["recap"])


def test_persistence_restart_and_delete(client, tmp_path):
    original = start(client, "C6b-before")
    continued = advance(client, original, "first").json()
    final = advance(client, continued, "second").json()
    with TestClient(create_app(tmp_path / "branches.sqlite3"), headers=HEADERS) as reopened:
        path = f"{BRANCHES}/{original['id']}"
        assert reopened.get(path).json() == final
        assert advance(reopened, original, "first").json() == continued
        assert advance(reopened, original, "new-stale").status_code == 409
        assert advance(reopened, continued, "first").status_code == 409
        copy = reopened.post(f"{path}/restart").json()
        assert copy["id"] != original["id"]
        assert copy["recap"] == original["recap"]
        assert copy["position"] == original["position"]
        assert reopened.get(path).json() == final
        assert reopened.delete(path).status_code == 204
        assert reopened.get(path).status_code == 404
        assert reopened.post(f"{path}/restart").status_code == 404
        assert [item["id"] for item in reopened.get(f"{ROOT}/cuts").json()["branches"]] == [copy["id"]]


def test_two_writes_from_same_head_only_confirm_one(client):
    branch = start(client, "C6a-before")
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda request_id: advance(client, branch, request_id), ["one", "two"]))
    assert sorted(result.status_code for result in results) == [200, 409]
    current = client.get(f"{BRANCHES}/{branch['id']}").json()
    assert current["position"]["id"] == "C6a-after"


def test_foreign_journal_runs_are_neither_listed_nor_deleted(client, tmp_path):
    real_id = "a" * 32
    assert client.get(f"{ROOT}/cuts").status_code == 200
    with closing(sqlite3.connect(tmp_path / "branches.sqlite3")) as db, db:
        journal.create(db, f"j1-variant:{real_id}", {}, {"minute": 0})
    assert client.get(f"{ROOT}/cuts").json()["branches"] == []
    assert client.delete(f"{BRANCHES}/{real_id}").status_code == 404
    with closing(sqlite3.connect(tmp_path / "branches.sqlite3")) as db:
        assert journal.ids(db) == [f"j1-variant:{real_id}"]
