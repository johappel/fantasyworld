"""Abnahme der lokalen Oberfläche A mit ausschließlich synthetischen Testdaten."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sqlite3

import pytest
from fastapi.testclient import TestClient

from server.prototype import create_app


@pytest.fixture
def app_path(tmp_path: Path) -> Path:
    return tmp_path / "probe.sqlite3"


@pytest.fixture
def client(app_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("FANTASY_PREVIEW_CODE", raising=False)
    with TestClient(create_app(app_path)) as session:
        yield session


def draft(role: str = "custom") -> dict:
    name, age, occupation = {
        "jona": ("Jona Bergmann", 34, "Klavierstimmer und Klavierbauer"),
        "hannah": ("Hannah Reimers", 32, "Musiklehrerin und Bandleiterin"),
        "custom": ("Mira", 31, "Busfahrerin"),
    }[role]
    return {
        "request_id": f"auftrag-{role}", "role": role, "name": name, "age": age,
        "occupation": occupation, "profile": "youth", "status": "open",
        "background": "", "romance": False, "skills": "", "traits": "",
        "relationships": "", "limits": "", "address": "",
    }


def test_three_independent_starts_and_player_fields(client, app_path):
    work = client.get("/api/work").json()
    assert set(work) == {"title", "preview", "setting", "characters"}
    assert [person["id"] for person in work["characters"]] == ["jona", "hannah"]
    for person in work["characters"]:
        assert set(person) == {"id", "name", "age", "occupation", "facts"}
    assert "Wien" not in str(work) and "Walter" not in str(work)

    variants = []
    for role in ("jona", "hannah", "custom"):
        body = draft(role)
        check = client.post("/api/check", json=body).json()
        assert set(check) == {"valid", "errors", "notes"}
        assert check["valid"] and not check["errors"]
        assert client.get("/api/variants").json() == variants
        variant = client.post("/api/start", json=body).json()
        assert set(variant) == {"id", "title", "character", "opening"}
        body.pop("request_id")
        assert variant["character"] == body
        assert variant["title"] == work["title"]
        assert ("Wien" in variant["opening"]) == (role == "jona")
        assert ("Walter" in variant["opening"]) == (role == "hannah")
        variants.append(variant)
    assert len({v["id"] for v in variants}) == 3
    assert client.get("/api/variants").json() == variants
    for secret in ("Archivarin", "C6c", "Tokens"):
        assert secret not in str([work, variants])
    with TestClient(create_app(app_path)) as restarted:
        assert restarted.get("/api/variants").json() == variants


def test_retry_and_new_start(client):
    body = draft()
    first = client.post("/api/start", json=body).json()
    assert client.post("/api/start", json=body).json() == first
    assert client.post("/api/start", json={**body, "age": 47}).status_code == 409
    other = client.post("/api/start", json={**body, "request_id": "neu"}).json()
    assert first["id"] != other["id"]
    assert client.get("/api/variants").json() == [first, other]


def test_variant_survives_app_restart(app_path: Path):
    body = draft()
    with TestClient(create_app(app_path)) as first_app:
        created = first_app.post("/api/start", json=body).json()
    with TestClient(create_app(app_path)) as restarted:
        assert restarted.get("/api/variants").json() == [created]
        assert restarted.post("/api/start", json=body).json() == created


def test_variant_keeps_title_and_opening_after_work_switch(app_path: Path, monkeypatch):
    import server.prototype as prototype

    with monkeypatch.context() as patch:
        patch.setattr(prototype, "WORK", {**prototype.WORK, "title": "Prüfwerk Eins"})
        patch.setattr(prototype, "OPENINGS", {**prototype.OPENINGS, "custom": "Prolog Eins"})
        with TestClient(create_app(app_path)) as first_app:
            created = first_app.post("/api/start", json=draft()).json()

    monkeypatch.setattr(prototype, "WORK", {**prototype.WORK, "title": "Prüfwerk Zwei"})
    monkeypatch.setattr(prototype, "OPENINGS", {**prototype.OPENINGS, "custom": "Prolog Zwei"})
    with TestClient(create_app(app_path)) as switched_app:
        assert switched_app.get("/api/work").json()["title"] == "Prüfwerk Zwei"
        assert switched_app.get("/api/variants").json() == [created]
        assert created["title"] == "Prüfwerk Eins"
        assert created["opening"] == "Prolog Eins"


def test_parallel_retry_creates_one_variant(app_path: Path):
    body = draft()
    with TestClient(create_app(app_path)) as client:
        def start_once(_):
            return client.post("/api/start", json=body)
        with ThreadPoolExecutor(max_workers=8) as pool:
            responses = list(pool.map(start_once, range(16)))
        assert all(response.status_code == 200 for response in responses)
        assert len({response.json()["id"] for response in responses}) == 1
        assert client.get("/api/variants").json() == [responses[0].json()]


@pytest.mark.parametrize("changes", [
    {"name": "  "}, {"age": 0}, {"age": 121}, {"occupation": ""},
    {"name": "jona   bergmann"}, {"role": "hannah"}, {"role": "jona"},
    {"background": "Eine Erinnerung"}, {"status": "fixed"},
])
def test_invalid_start_is_rechecked(client, changes):
    body = {**draft(), **changes}
    result = client.post("/api/check", json=body).json()
    assert not result["valid"] and result["errors"]
    assert client.post("/api/start", json=body).status_code == 422
    assert client.get("/api/variants").json() == []


@pytest.mark.parametrize("changes", [
    {"plan": "zugeschoben"}, {"request_id": ""}, {"role": "autor"}, {"age": True},
])
def test_invalid_payload(client, changes):
    for path in ("/api/check", "/api/start"):
        response = client.post(path, json={**draft(), **changes})
        assert response.status_code == 422
        assert isinstance(response.json()["detail"], str)
        assert "zugeschoben" not in response.text


@pytest.mark.parametrize("path", ["/api/developer", "/api/author"])
def test_local_access_and_example_views(client, monkeypatch, path):
    headers = {"X-Preview-Code": "nur-test"}
    for value in (None, "", "   "):
        if value is not None:
            monkeypatch.setenv("FANTASY_PREVIEW_CODE", value)
        opened = client.get(path)
        assert opened.status_code == 200
        assert opened.headers["cache-control"] == "no-store"
    monkeypatch.setenv("FANTASY_PREVIEW_CODE", "nur-test")
    assert client.get(path).status_code == 403
    assert client.get(path, headers={"X-Preview-Code": "falsch"}).status_code == 403
    result = client.get(path, headers=headers)
    assert result.headers["cache-control"] == "no-store"
    assert "Beispieldaten" in result.json()["title"]
    text, obj, cost = result.json()["sections"]
    if path == "/api/developer":
        import json
        event = json.loads(obj["text"])
        assert "Telefon" in text["text"]
        assert event["id"] == "C6c" and event["empfang"]["Hannah"] == "ungeklärt"
        assert "0,004 USD" in cost["text"]
    assert client.get("/api/variants").json() == []


def test_author_documents_are_complete_and_protected(client, monkeypatch):
    docs = Path(__file__).resolve().parents[1] / "docs"
    names = ["jona-autorenplan", "jona-staffel", "jona-figuren", "jona-spieltest", "jona-datenmodell"]
    response = client.get("/api/author/documents", params={"path": "../AGENTS.md"})
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert [item["id"] for item in response.json()] == names
    for item in response.json():
        assert item["text"] == (docs / f"{item['id']}.md").read_text(encoding="utf-8")
    monkeypatch.setenv("FANTASY_PREVIEW_CODE", "nur-test")
    for headers in ({}, {"X-Preview-Code": "falsch"}):
        denied = client.get("/api/author/documents", headers=headers)
        assert denied.status_code == 403
        assert "Archivarin" not in denied.text
    allowed = client.get("/api/author/documents", headers={"X-Preview-Code": "nur-test"})
    assert allowed.status_code == 200


def test_corrupt_storage_returns_generic_error_without_leaking_data(tmp_path: Path):
    db_path = tmp_path / "corrupt.sqlite3"
    db_path.write_bytes(b"not a sqlite database: private synthetic marker")
    with TestClient(create_app(db_path), raise_server_exceptions=False) as client:
        response = client.get("/api/variants")
    assert response.status_code == 503
    assert "private synthetic marker" not in response.text
    assert "sqlite" not in response.text.casefold()


@pytest.mark.parametrize("tamper", ["seed", "missing_work"])
def test_integrity_failure_returns_generic_error(app_path: Path, tamper: str):
    with TestClient(create_app(app_path)) as writer:
        assert writer.post("/api/start", json=draft()).status_code == 200
    with sqlite3.connect(app_path) as connection:
        if tamper == "seed":
            connection.execute("UPDATE variants SET seed = ?", ('{"version":1,"tampered":true}',))
        else:
            connection.execute("DELETE FROM works")
    with TestClient(create_app(app_path), raise_server_exceptions=False) as reader:
        response = reader.get("/api/variants")
        new_start = reader.post("/api/start", json={**draft(), "request_id": "neuer-auftrag"})
    assert response.status_code == 503
    assert new_start.status_code == 503
    assert "sqlite" not in new_start.text.casefold()
    assert "tampered" not in response.text
    assert "sqlite" not in response.text.casefold()


def test_no_legacy_routes_or_files(client):
    for path in ("/", "/prototype.css", "/prototype.js", "/author-docs.js"):
        assert client.get(path).status_code == 200
    for path in ("/api/zustand", "/app.js", "/.env", "/var/stand.json", "/openapi.json"):
        assert client.get(path).status_code == 404
