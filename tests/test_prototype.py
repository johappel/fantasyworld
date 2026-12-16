"""Abnahme der lokalen Oberfläche A mit synthetischen Testdaten."""

import json

import pytest
from fastapi.testclient import TestClient

from server.prototype import create_app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("FANTASY_PREVIEW_CODE", raising=False)
    with TestClient(create_app()) as session:
        yield session


def draft(role="custom"):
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


def test_three_independent_starts_and_player_fields(client):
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
        assert set(variant) == {"id", "character", "opening"}
        body.pop("request_id")
        assert variant["character"] == body
        assert ("Wien" in variant["opening"]) == (role == "jona")
        assert ("Walter" in variant["opening"]) == (role == "hannah")
        variants.append(variant)
    assert len({v["id"] for v in variants}) == 3
    assert client.get("/api/variants").json() == variants
    for secret in ("Archivarin", "C6c", "Tokens"):
        assert secret not in str([work, variants])
    assert TestClient(create_app()).get("/api/variants").json() == []


def test_retry_and_new_start(client):
    body = draft()
    first = client.post("/api/start", json=body).json()
    assert client.post("/api/start", json=body).json() == first
    assert client.post("/api/start", json={**body, "age": 47}).status_code == 409
    other = client.post("/api/start", json={**body, "request_id": "neu"}).json()
    assert first["id"] != other["id"]
    assert client.get("/api/variants").json() == [first, other]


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
    assert client.get(path, headers=headers).status_code == 403
    monkeypatch.setenv("FANTASY_PREVIEW_CODE", "nur-test")
    assert client.get(path).status_code == 403
    assert client.get(path, headers={"X-Preview-Code": "falsch"}).status_code == 403
    result = client.get(path, headers=headers)
    assert result.headers["cache-control"] == "no-store"
    assert "Beispieldaten" in result.json()["title"]
    text, obj, cost = result.json()["sections"]
    if path == "/api/developer":
        assert "Telefon" in text["text"]
        event = json.loads(obj["text"])
        assert event["id"] == "C6c" and event["empfang"]["Hannah"] == "ungeklärt"
        assert "0,004 USD" in cost["text"]
    assert client.get("/api/variants").json() == []


def test_no_legacy_routes_or_files(client):
    for path in ("/", "/prototype.css", "/prototype.js"):
        assert client.get(path).status_code == 200
    for path in ("/api/zustand", "/app.js", "/.env", "/var/stand.json", "/openapi.json"):
        assert client.get(path).status_code == 404
