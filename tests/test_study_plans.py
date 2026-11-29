"""Fluxo HTTP com SQLite temporário e orientações controladas nos testes."""

import sqlite3
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app import database, gemini
from app.main import create_app
from app.planner import build_plan
from app.schemas import AIResult, Guidance, StudyPlanCreate


@pytest.fixture(autouse=True)
def ai(monkeypatch):
    service = MagicMock(return_value=AIResult(status="unavailable", reason="request_failed"))
    monkeypatch.setattr(gemini, "generate_guidance", service)
    return service


@pytest.fixture
def path(tmp_path):
    return tmp_path / "plans.sqlite3"


@pytest.fixture
def client(path):
    with TestClient(create_app(path)) as client:
        yield client


@pytest.fixture
def request_body():
    return {"objective": "Aprender SQL", "speed": 2, "availability": [
        {"date": "2026-11-29", "minutes": 20}, {"date": "2026-11-30", "minutes": 10},
    ]}


def create_activities(client):
    for position, kind, duration in [(1, "video", 30), (2, "review", 10), (3, "video", 20)]:
        response = client.post("/activities", json={
            "title": "SQL", "subject": "BD", "kind": kind,
            "duration_minutes": duration, "position": position,
        })
        assert response.status_code == 201


@pytest.mark.parametrize("available", [True, False])
def test_plan_roundtrip_restart_and_get_does_not_call_gemini(client, path, request_body, ai, available):
    create_activities(client)
    if available:
        ai.return_value = AIResult(status="available", model="test", input_tokens=12,
            guidance=Guidance(summary="Fictício", tips=[{"activity_id": 1, "advice": "Pratique SQL"}]))
    response = client.post("/study-plans", json=request_body)
    assert response.status_code == 201
    saved = response.json()
    assert saved["unscheduled_activity_ids"] == [3]
    assert [day["planned_minutes"] for day in saved["days"]] == [15, 10]
    assert saved["ai"]["status"] == ("available" if available else "unavailable")
    if not available:
        assert saved["ai"]["guidance"] is None
    assert saved["created_at"].endswith("Z")
    with TestClient(create_app(path)) as restarted:
        assert restarted.get(f"/study-plans/{saved['id']}").json() == saved
    ai.assert_called_once()


def test_replanning_excludes_completed_but_preserves_previous_plan(client, request_body):
    create_activities(client)
    first = client.post("/study-plans", json=request_body).json()
    assert client.patch("/activities/1", json={"completed": True}).status_code == 200
    second = client.post("/study-plans", json=request_body).json()
    assert second["id"] != first["id"]
    assert [item["activity_id"] for day in second["days"] for item in day["items"]] == [2, 3]
    assert client.get(f"/study-plans/{first['id']}").json() == first


def test_empty_plan_is_saved_with_all_dates(client, request_body):
    response = client.post("/study-plans", json=request_body)
    assert response.status_code == 201
    assert len(response.json()["days"]) == 2
    assert all(not day["items"] for day in response.json()["days"])


@pytest.mark.parametrize("changes", [{"speed": 0}, {"availability": []}, {"objective": " "}])
def test_invalid_request_never_calls_ai_or_saves_plan(client, path, request_body, ai, changes):
    assert client.post("/study-plans", json={**request_body, **changes}).status_code == 422
    ai.assert_not_called()
    with database.connect(path) as connection:
        assert connection.execute("SELECT count(*) FROM study_plans").fetchone()[0] == 0


def test_unknown_plan_returns_404(client, ai):
    assert client.get("/study-plans/999").status_code == 404
    ai.assert_not_called()


@pytest.mark.parametrize("identifier", ["0", "abc", "9223372036854775808"])
def test_invalid_plan_id_returns_422(client, identifier):
    assert client.get(f"/study-plans/{identifier}").status_code == 422


def test_save_function_rolls_back_header_and_items_on_failure(client, path, request_body):
    create_activities(client)
    plan = build_plan(database.list_activities(path), StudyPlanCreate.model_validate(request_body))
    plan.days[-1].items[0].activity_id = 999
    with pytest.raises(sqlite3.IntegrityError):
        database.save_study_plan(path, plan, AIResult(status="unavailable", reason="request_failed"))
    with database.connect(path) as connection:
        assert connection.execute("SELECT count(*) FROM study_plans").fetchone()[0] == 0
        assert connection.execute("SELECT count(*) FROM plan_items").fetchone()[0] == 0


def test_fractional_minutes_roundtrip_without_recalculating(client, path):
    client.post("/activities", json={"title": "SQL", "subject": "BD", "kind": "video",
                                    "duration_minutes": 10, "position": 1})
    request = StudyPlanCreate.model_validate({"objective": "SQL", "speed": 3,
        "availability": [{"date": "2026-11-29", "minutes": 3.349}]})
    plan = build_plan(database.list_activities(path), request)
    saved = database.save_study_plan(path, plan, AIResult(status="unavailable", reason="request_failed"))
    assert saved.days == plan.days
    assert database.get_study_plan(path, saved.id) == saved
