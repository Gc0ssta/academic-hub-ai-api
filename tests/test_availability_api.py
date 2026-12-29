"""Rotina semanal e exceções via HTTP com arquivos SQLite temporários."""

import pytest
from fastapi.testclient import TestClient

from app import database, gemini
from app.main import create_app
from app.schemas import AIResult

WEEKLY = "/availability/weekly"
EXCEPTIONS = "/availability/exceptions"
MONDAY = "2026-12-14"
ADJUSTMENT = f"{EXCEPTIONS}/{MONDAY}"


@pytest.fixture
def path(tmp_path):
    return tmp_path / "availability.sqlite3"


@pytest.fixture
def client(path):
    with TestClient(create_app(path)) as test_client:
        yield test_client


def week(minutes=120):
    return {"days": [{"weekday": day, "minutes": minutes} for day in range(7)]}


def period(client, start=MONDAY, end=MONDAY):
    return client.get("/availability", params={"start": start, "end": end})


def test_zero_override_survives_restart_until_removed(path):
    with TestClient(create_app(path)) as first:
        assert first.put(WEEKLY, json=week()).status_code == 200
        for minutes in (30, 0):
            response = first.put(ADJUSTMENT, json={"minutes": minutes})
            assert response.status_code == 200
            assert response.json() == {"date": MONDAY, "minutes": minutes}

    with TestClient(create_app(path)) as restarted:
        assert restarted.get(WEEKLY).json() == week()
        assert restarted.get(EXCEPTIONS).json() == [{"date": MONDAY, "minutes": 0}]
        days = period(restarted, end="2026-12-21").json()
        assert days[0] == {"date": MONDAY, "minutes": 0}
        assert days[-1] == {"date": "2026-12-21", "minutes": 120}
        deleted = restarted.delete(ADJUSTMENT)
        assert deleted.status_code == 204
        assert deleted.content == b""
        assert restarted.delete(ADJUSTMENT).status_code == 404
        assert restarted.get(EXCEPTIONS).json() == []
        assert period(restarted).json() == [{"date": MONDAY, "minutes": 120}]


def test_week_replacement_sorts_days_and_preserves_overrides(client):
    client.put(WEEKLY, json=week())
    client.put(f"{EXCEPTIONS}/2026-12-16", json={"minutes": 1440})
    client.put(ADJUSTMENT, json={"minutes": 15.5})
    days = [{"weekday": day, "minutes": day * 10.5} for day in range(7)]
    saved = client.put(WEEKLY, json={"days": days[::-1]})
    assert saved.json() == {"days": days}
    assert client.get(WEEKLY).json() == {"days": days}
    assert client.get(EXCEPTIONS).json() == [
        {"date": MONDAY, "minutes": 15.5}, {"date": "2026-12-16", "minutes": 1440},
    ]
    assert period(client, end="2026-12-15").json() == [
        {"date": MONDAY, "minutes": 15.5}, {"date": "2026-12-15", "minutes": 10.5},
    ]


@pytest.mark.parametrize("partial", [False, True])
def test_missing_or_partial_week_needs_configuration(client, path, partial):
    if partial:
        with database.connect(path) as connection:
            connection.execute("INSERT INTO weekly_availability VALUES (0, 60)")
    assert client.get(WEEKLY).status_code == 404
    response = period(client)
    assert response.status_code == 409
    assert WEEKLY in response.json()["detail"]
    assert client.put(WEEKLY, json=week(0)).status_code == 200
    assert period(client).json() == [{"date": MONDAY, "minutes": 0}]


def test_week_requires_seven_days_and_rejects_extra_fields(client):
    assert client.put(WEEKLY, json={"days": week()["days"][:6]}).status_code == 422
    assert client.put(WEEKLY, json={**week(), "extra": 1}).status_code == 422
    assert client.get(WEEKLY).status_code == 404


@pytest.mark.parametrize("changes", [
    {"weekday": 1}, {"weekday": 7}, {"weekday": False},
    {"minutes": -1}, {"minutes": "30"}, {"extra": 1},
])
def test_invalid_week_does_not_overwrite_existing_week(client, changes):
    client.put(WEEKLY, json=week(60))
    invalid = week()
    invalid["days"][0].update(changes)
    assert client.put(WEEKLY, json=invalid).status_code == 422
    assert client.get(WEEKLY).json() == week(60)


@pytest.mark.parametrize("invalid", [
    {"minutes": 1441}, {"minutes": -1}, {"minutes": True}, {"minutes": "30"},
    {"minutes": 0, "extra": 1},
])
def test_invalid_override_is_not_saved(client, invalid):
    assert client.put(ADJUSTMENT, json=invalid).status_code == 422
    assert client.get(EXCEPTIONS).json() == []


@pytest.mark.parametrize("invalid", ["2026-02-29", "2026-12-14T00:00:00", "0"])
def test_only_calendar_dates_are_accepted(client, invalid):
    url = f"{EXCEPTIONS}/{invalid}"
    assert client.put(url, json={"minutes": 15}).status_code == 422
    assert client.delete(url).status_code == 422
    assert period(client, start=invalid).status_code == 422
    assert period(client, end=invalid).status_code == 422


@pytest.mark.parametrize("end", ["2023-12-31", "2025-01-01", "2024-02-30"])
def test_invalid_period_uses_standard_validation_errors(client, end):
    response = period(client, "2024-01-01", end)
    assert response.status_code == 422
    error = response.json()["detail"][0]
    assert error["loc"][0] == "query"
    assert "msg" in error and "type" in error and "input" not in error


def test_period_includes_both_ends_for_up_to_366_days(client):
    client.put(WEEKLY, json=week())
    leap_year = period(client, "2024-01-01", "2024-12-31")
    assert leap_year.status_code == 200
    assert len(leap_year.json()) == 366


def test_saved_availability_can_feed_an_explicit_plan_without_changing_it(client, monkeypatch):
    calls = []

    def fake_guidance(plan, activities):
        calls.append(plan)
        return AIResult(status="unavailable", reason="no_scheduled_activities")

    monkeypatch.setattr(gemini, "generate_guidance", fake_guidance)
    client.put(WEEKLY, json=week())
    days = period(client).json()
    assert not calls
    response = client.post("/study-plans", json={"objective": "SQL", "availability": days})
    assert response.status_code == 201
    saved = response.json()
    assert saved["days"][0]["available_minutes"] == 120

    client.put(ADJUSTMENT, json={"minutes": 0})
    assert period(client).json()[0]["minutes"] == 0
    assert client.get(f"/study-plans/{saved['id']}").json() == saved
    assert len(calls) == 1
