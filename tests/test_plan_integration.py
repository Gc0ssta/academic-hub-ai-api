"""HTTP, cálculo, tratamento da IA e SQLite juntos; somente o SDK é simulado."""

import json
import sqlite3
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from google.genai import errors

from app import database, gemini
from app.config import Settings
from app.main import create_app


@pytest.fixture
def provider(monkeypatch):
    # Não lê o .env nem cria um cliente de rede real.
    monkeypatch.setattr(gemini, "load_settings", lambda: Settings("chave-ficticia", "modelo-teste"))
    factory = MagicMock()
    monkeypatch.setattr(gemini.genai, "Client", factory)
    call = factory.return_value.__enter__.return_value.models.generate_content
    call.return_value = SimpleNamespace(
        text=json.dumps({"summary": "Estude SQL", "tips": [
            {"activity_id": 1, "advice": "Pratique SELECT."},
        ]}),
        usage_metadata=None,
    )
    return factory, call


@pytest.fixture
def path(tmp_path):
    return tmp_path / "integration.sqlite3"


@pytest.fixture
def client(path, provider):
    with TestClient(create_app(path)) as client:
        yield client


@pytest.fixture
def request_body():
    return {"objective": "Aprender SQL", "speed": 2, "availability": [
        {"date": "2026-11-29", "minutes": 20},
    ]}


def create_activity(client, position, duration=30):
    response = client.post("/activities", json={
        "title": "Vídeo SQL", "subject": "BD", "kind": "video",
        "duration_minutes": duration, "position": position,
    })
    assert response.status_code == 201
    return response.json()


@pytest.mark.parametrize("scenario,reason", [
    ("success", None),
    ("timeout", "request_failed"),
    ("quota", "rate_limit"),
    ("invented_id", "invalid_response"),
    ("missing_key", "missing_configuration"),
])
def test_provider_outcomes_preserve_plan_and_survive_restart(
    client, path, provider, request_body, monkeypatch, scenario, reason,
):
    factory, call = provider
    activity = create_activity(client, 1)
    if scenario == "timeout":
        call.side_effect = TimeoutError("chave-ficticia")
    elif scenario == "quota":
        call.side_effect = errors.ClientError(429, {"error": {"message": "chave-ficticia"}})
    elif scenario == "invented_id":
        call.return_value.text = json.dumps({"summary": "SQL", "tips": [
            {"activity_id": 999, "advice": "Atividade inventada"},
        ]})
    elif scenario == "missing_key":
        monkeypatch.setattr(gemini, "load_settings", MagicMock(side_effect=ValueError("Sem chave")))

    response = client.post("/study-plans", json=request_body)
    assert response.status_code == 201
    saved = response.json()
    assert saved["days"] == [{
        "date": "2026-11-29", "available_minutes": 20,
        "planned_minutes": 15, "remaining_minutes": 5,
        "items": [{"activity_id": activity["id"], "planned_minutes": 15}],
    }]
    assert saved["unscheduled_activity_ids"] == []
    assert saved["ai"]["reason"] == reason
    assert saved["ai"]["status"] == ("available" if reason is None else "unavailable")
    if reason is None:
        assert saved["ai"]["guidance"]["tips"][0]["activity_id"] == activity["id"]
    else:
        assert saved["ai"]["guidance"] is None
    assert "chave-ficticia" not in response.text
    assert client.get("/activities").json() == [activity]

    with TestClient(create_app(path)) as restarted:
        retrieved = restarted.get(f"/study-plans/{saved['id']}")
        assert retrieved.status_code == 200
        assert retrieved.json() == saved
    if scenario == "missing_key":
        factory.assert_not_called()
    else:
        call.assert_called_once()  # Consultar o histórico não solicita novas orientações.


def test_empty_plan_is_saved_without_loading_credentials(client, provider, request_body, monkeypatch):
    settings = MagicMock(side_effect=AssertionError("Não deveria carregar configuração"))
    monkeypatch.setattr(gemini, "load_settings", settings)
    response = client.post("/study-plans", json=request_body)
    assert response.status_code == 201
    assert response.json()["days"][0]["items"] == []
    assert response.json()["ai"]["reason"] == "no_scheduled_activities"
    settings.assert_not_called()
    provider[0].assert_not_called()


@pytest.mark.parametrize("count", [50, 51])
def test_ai_activity_limit_never_truncates_saved_plan(client, provider, request_body, count):
    for position in range(1, count + 1):
        create_activity(client, position, duration=0.2)
    response = client.post("/study-plans", json=request_body)
    assert response.status_code == 201
    saved = response.json()
    assert [item["activity_id"] for item in saved["days"][0]["items"]] == list(range(1, count + 1))
    assert client.get(f"/study-plans/{saved['id']}").json() == saved
    if count == 50:
        assert saved["ai"]["status"] == "available"
        provider[1].assert_called_once()
    else:
        assert saved["ai"]["reason"] == "context_limit"
        assert saved["ai"]["guidance"] is None
        provider[0].assert_not_called()


def test_database_failure_after_inserts_returns_503_and_rolls_back(
    client, path, provider, request_body, monkeypatch,
):
    activity = create_activity(client, 1)

    def fail_before_commit(connection, plan_id):
        # Confirma que a falha ocorre depois das inserções, ainda na transação.
        assert connection.execute("SELECT count(*) FROM study_plans").fetchone()[0] == 1
        assert connection.execute("SELECT count(*) FROM plan_items").fetchone()[0] == 1
        raise sqlite3.OperationalError("detalhe-interno-nao-expor")

    with monkeypatch.context() as patch:
        patch.setattr(database, "_read_study_plan", fail_before_commit)
        response = client.post("/study-plans", json=request_body)
    assert response.status_code == 503
    assert "detalhe-interno-nao-expor" not in response.text
    provider[1].assert_called_once()
    with database.connect(path) as connection:
        assert connection.execute("SELECT count(*) FROM study_plans").fetchone()[0] == 0
        assert connection.execute("SELECT count(*) FROM plan_items").fetchone()[0] == 0
    assert client.get("/activities").json() == [activity]

    # Uma nova tentativa explícita consegue salvar depois que a falha é retirada.
    retry = client.post("/study-plans", json=request_body)
    assert retry.status_code == 201
    assert client.get(f"/study-plans/{retry.json()['id']}").json() == retry.json()
