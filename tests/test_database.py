"""Integridade, transações e SQL parametrizado em arquivos SQLite temporários."""

import sqlite3

import pytest

from app import database
from app.schemas import ActivityCreate


@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "database.sqlite3"
    database.initialize_database(path)
    return path


def sample_activity(**changes):
    values = dict(title="SQL", subject="Banco de Dados", kind="video", duration_minutes=30, position=1)
    return ActivityCreate(**{**values, **changes})


def test_schema_has_three_tables_and_foreign_keys_on_every_connection(db_path):
    for _ in range(2):
        with database.connect(db_path) as connection:
            names = {row["name"] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'",
            )}
            assert {"activities", "study_plans", "plan_items"} <= names
            assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_sql_like_title_is_stored_as_data(db_path):
    title = "Aula d'água'); DROP TABLE activities; --"
    saved = database.create_activity(db_path, sample_activity(title=title))
    assert saved.title == title
    assert database.list_activities(db_path) == [saved]


@pytest.mark.parametrize("duration,completed", [(0, 0), (-1, 0), (30, 2)])
def test_sql_constraints_protect_direct_writes(db_path, duration, completed):
    with pytest.raises(sqlite3.IntegrityError):
        with database.connect(db_path) as connection:
            connection.execute(
                """INSERT INTO activities
                   (title,subject,kind,duration_minutes,position,completed)
                   VALUES ('SQL','BD','video',?,1,?)""", (duration, completed),
            )
    assert database.list_activities(db_path) == []


def test_plan_and_items_are_rolled_back_when_a_foreign_key_fails(db_path):
    activity = database.create_activity(db_path, sample_activity())
    with pytest.raises(sqlite3.IntegrityError):
        with database.connect(db_path) as connection:
            plan_id = connection.execute(
                "INSERT INTO study_plans (objective,speed,availability_json) VALUES (?,?,?)",
                ("Estudar SQL", 1, "[]"),
            ).lastrowid
            connection.execute(
                "INSERT INTO plan_items VALUES (?,?,?,?)", (plan_id, activity.id, "2026-11-29", 30),
            )
            connection.execute(
                "INSERT INTO plan_items VALUES (?,?,?,?)", (plan_id, 999, "2026-11-29", 10),
            )
    with database.connect(db_path) as connection:
        assert connection.execute("SELECT count(*) FROM study_plans").fetchone()[0] == 0
        assert connection.execute("SELECT count(*) FROM plan_items").fetchone()[0] == 0
    assert database.list_activities(db_path) == [activity]


def test_unique_position_is_preserved_across_connections(db_path):
    original = database.create_activity(db_path, sample_activity())
    with pytest.raises(database.PositionConflict):
        database.create_activity(db_path, sample_activity(title="Outra atividade"))
    assert database.list_activities(db_path) == [original]
