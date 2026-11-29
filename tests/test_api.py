"""Testa requisições HTTP em memória, sem servidor externo ou chamadas Gemini."""

from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client():
    with TestClient(create_app()) as test_client:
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


def test_new_application_starts_empty(client, activity):
    client.post("/activities", json=activity)
    with TestClient(create_app()) as another_client:
        assert another_client.get("/activities").json() == []


def test_openapi_exposes_activity_contract_and_docs(client):
    schema = client.get("/openapi.json").json()
    assert "201" in schema["paths"]["/activities"]["post"]["responses"]
    fields = schema["components"]["schemas"]["ActivityCreate"]
    assert "title" in fields["required"]
    assert fields["additionalProperties"] is False
    assert client.get("/docs").status_code == 200
