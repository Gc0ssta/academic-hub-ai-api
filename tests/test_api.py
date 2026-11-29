"""Testa a API com bancos temporários, sem alterar o banco local ou chamar Gemini."""

from concurrent.futures import ThreadPoolExecutor
import sqlite3

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app import database


@pytest.fixture
def database_path(tmp_path):
    return tmp_path / "test.sqlite3"


@pytest.fixture
def client(database_path):
    with TestClient(create_app(database_path)) as test_client:
        yield test_client


@pytest.fixture
def activity():
    return {
        "title": "Introdução ao SQL",
        "subject": "Banco de Dados",
        "kind": "video",
        "duration_minutes": 30,
        "position": 1,
    }


def test_health_and_empty_list(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert client.get("/activities").json() == []


def test_create_and_list_preserve_duration_and_sort_by_position(client, activity):
    later = client.post("/activities", json={**activity, "position": 2})
    earlier = client.post("/activities", json={
        **activity, "title": " Revisão SQL ", "kind": "review", "duration_minutes": 10.5,
    })
    assert later.status_code == earlier.status_code == 201
    assert later.json() == {**activity, "position": 2, "id": 1, "completed": False}
    assert earlier.json()["title"] == "Revisão SQL"
    assert earlier.json()["duration_minutes"] == 10.5
    response = client.get("/activities")
    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [2, 1]


@pytest.mark.parametrize("changes", [
    {"title": "   "},
    {"title": "a" * 121},
    {"subject": ""},
    {"kind": "project"},
    {"duration_minutes": 0},
    {"duration_minutes": -1},
    {"duration_minutes": 1441},
    {"duration_minutes": "30"},
    {"duration_minutes": True},
    {"position": 0},
    {"position": 1.5},
    {"position": True},
    {"position": 9_223_372_036_854_775_808},
    {"completed": True},
    {"id": 99},
])
def test_invalid_input_returns_422_without_creating_activity(client, activity, changes):
    response = client.post("/activities", json={**activity, **changes})
    assert response.status_code == 422
    assert response.json()["detail"]
    assert client.get("/activities").json() == []


def test_missing_field_returns_422(client, activity):
    del activity["title"]
    assert client.post("/activities", json=activity).status_code == 422
    assert client.get("/activities").json() == []


@pytest.mark.parametrize("duration", ["1e999", "-1e999"])
def test_numeric_overflow_returns_422_instead_of_server_error(client, duration):
    payload = (
        '{"title":"SQL","subject":"BD","kind":"video",'
        '"duration_minutes":' + duration + ',"position":1}'
    )
    response = client.post(
        "/activities", content=payload, headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "duration_minutes"]
    assert client.get("/activities").json() == []


def test_duplicate_position_returns_409_without_overwriting(client, activity):
    original = client.post("/activities", json=activity).json()
    response = client.post("/activities", json={**activity, "title": "Outro vídeo"})
    assert response.status_code == 409
    assert client.get("/activities").json() == [original]


def test_simultaneous_requests_cannot_duplicate_position(client, activity):
    def create():
        return client.post("/activities", json=activity).status_code

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(lambda _: create(), range(2)))
    assert sorted(results) == [201, 409]
    assert len(client.get("/activities").json()) == 1


def test_another_database_starts_empty(client, activity, tmp_path):
    client.post("/activities", json=activity)
    with TestClient(create_app(tmp_path / "other.sqlite3")) as another_client:
        assert another_client.get("/activities").json() == []


def test_activity_and_completion_survive_application_restart(database_path, activity):
    with TestClient(create_app(database_path)) as first:
        created = first.post("/activities", json=activity).json()
        response = first.patch(f"/activities/{created['id']}", json={"completed": True})
        assert response.status_code == 200
        completed = response.json()
        assert completed == {**created, "completed": True}
    with TestClient(create_app(database_path)) as restarted:
        assert restarted.get("/activities").json() == [completed]
        assert restarted.post("/activities", json=activity).status_code == 409
        next_activity = restarted.post("/activities", json={**activity, "position": 2})
        assert next_activity.status_code == 201
        assert next_activity.json()["id"] != created["id"]


def test_completion_can_be_repeated_and_reopened_without_changing_duration(client, activity):
    original = client.post("/activities", json=activity).json()
    for completed in (True, True, False):
        response = client.patch(f"/activities/{original['id']}", json={"completed": completed})
        assert response.status_code == 200
        assert response.json() == {**original, "completed": completed}


def test_unknown_activity_returns_404(client):
    response = client.patch("/activities/999", json={"completed": True})
    assert response.status_code == 404
    assert client.get("/activities").json() == []


def test_database_error_returns_503_without_internal_details(client, monkeypatch):
    def fail(_path):
        raise sqlite3.OperationalError("caminho-interno-privado")

    monkeypatch.setattr(database, "list_activities", fail)
    response = client.get("/activities")
    assert response.status_code == 503
    assert "caminho-interno-privado" not in response.text


@pytest.mark.parametrize("body", [
    {}, {"completed": "true"}, {"completed": 1}, {"completed": None},
    {"completed": True, "duration_minutes": 0},
])
def test_invalid_patch_does_not_change_activity(client, activity, body):
    original = client.post("/activities", json=activity).json()
    response = client.patch(f"/activities/{original['id']}", json=body)
    assert response.status_code == 422
    assert client.get("/activities").json() == [original]


@pytest.mark.parametrize("identifier", ["0", "-1", "abc", "9223372036854775808"])
def test_invalid_path_id_returns_422(client, identifier):
    assert client.patch(f"/activities/{identifier}", json={"completed": True}).status_code == 422


def test_openapi_exposes_activity_contract_and_docs(client):
    schema = client.get("/openapi.json").json()
    assert "201" in schema["paths"]["/activities"]["post"]["responses"]
    fields = schema["components"]["schemas"]["ActivityCreate"]
    assert "title" in fields["required"]
    assert fields["additionalProperties"] is False
    assert client.get("/docs").status_code == 200
