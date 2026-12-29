"""Persistência SQLite com SQL explícito e uma conexão por operação."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Iterator

from app.schemas import (
    ActivityCreate, ActivityRead, AIResult, DayAvailability, PlannedDay, PlannedItem,
    StudyPlanPreview, StudyPlanRead, WeeklyAvailability,
)

SCHEMA_FILE = Path(__file__).with_name("schema.sql")


class PositionConflict(ValueError):
    """A posição solicitada já pertence a outra atividade."""


@contextmanager
def connect(database_path: Path) -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(database_path, timeout=5)
    try:
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        # Confirma a transação ao terminar; desfaz alterações se houver exceção.
        with connection:
            yield connection
    finally:
        # O contexto da conexão controla a transação, mas não fecha a conexão.
        connection.close()


def initialize_database(database_path: Path) -> None:
    with connect(database_path) as connection:
        connection.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))


def _read_week(connection: sqlite3.Connection) -> WeeklyAvailability | None:
    rows = connection.execute(
        "SELECT weekday, minutes FROM weekly_availability ORDER BY weekday"
    ).fetchall()
    if len(rows) != 7:
        return None
    return WeeklyAvailability(days=[dict(row) for row in rows])


def get_weekly_availability(database_path: Path) -> WeeklyAvailability | None:
    with connect(database_path) as connection:
        return _read_week(connection)


def save_weekly_availability(database_path: Path, week: WeeklyAvailability) -> WeeklyAvailability:
    """Grava os sete dias na mesma transação e preserva os ajustes por data."""
    with connect(database_path) as connection:
        connection.executemany(
            """INSERT INTO weekly_availability (weekday, minutes) VALUES (?, ?)
               ON CONFLICT(weekday) DO UPDATE SET minutes = excluded.minutes""",
            [(day.weekday, day.minutes) for day in week.days],
        )
        saved = _read_week(connection)
        assert saved is not None
        return saved


def save_availability_exception(database_path: Path, day: DayAvailability) -> None:
    with connect(database_path) as connection:
        connection.execute(
            """INSERT INTO availability_exceptions (date, minutes) VALUES (?, ?)
               ON CONFLICT(date) DO UPDATE SET minutes = excluded.minutes""",
            (day.date.isoformat(), day.minutes),
        )


def delete_availability_exception(database_path: Path, day: date) -> bool:
    with connect(database_path) as connection:
        cursor = connection.execute(
            "DELETE FROM availability_exceptions WHERE date = ?", (day.isoformat(),)
        )
        return cursor.rowcount == 1


def _read_exceptions(
    connection: sqlite3.Connection, start: date, end: date,
) -> list[DayAvailability]:
    rows = connection.execute(
        """SELECT date, minutes FROM availability_exceptions
           WHERE date BETWEEN ? AND ? ORDER BY date""",
        (start.isoformat(), end.isoformat()),
    )
    return [DayAvailability(**dict(row)) for row in rows]


def list_availability_exceptions(database_path: Path) -> list[DayAvailability]:
    with connect(database_path) as connection:
        return _read_exceptions(connection, date.min, date.max)


def get_availability_inputs(
    database_path: Path, start: date, end: date,
) -> tuple[WeeklyAvailability | None, list[DayAvailability]]:
    with connect(database_path) as connection:
        # Os dois SELECTs devem enxergar o mesmo estado, mesmo com gravações simultâneas.
        connection.execute("BEGIN")
        return _read_week(connection), _read_exceptions(connection, start, end)


def create_activity(database_path: Path, activity: ActivityCreate) -> ActivityRead:
    try:
        with connect(database_path) as connection:
            cursor = connection.execute(
                """INSERT INTO activities (title, subject, kind, duration_minutes, position)
                   VALUES (?, ?, ?, ?, ?)""",
                (activity.title, activity.subject, activity.kind,
                 activity.duration_minutes, activity.position),
            )
            row = connection.execute(
                "SELECT * FROM activities WHERE id = ?", (cursor.lastrowid,),
            ).fetchone()
            return ActivityRead(**dict(row))
    except sqlite3.IntegrityError as exc:
        if exc.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            raise PositionConflict("Já existe uma atividade nessa posição.") from None
        raise


def list_activities(database_path: Path) -> list[ActivityRead]:
    with connect(database_path) as connection:
        rows = connection.execute("SELECT * FROM activities ORDER BY position").fetchall()
        return [ActivityRead(**dict(row)) for row in rows]


def update_completion(
    database_path: Path, activity_id: int, completed: bool,
) -> ActivityRead | None:
    with connect(database_path) as connection:
        cursor = connection.execute(
            "UPDATE activities SET completed = ? WHERE id = ?",
            (int(completed), activity_id),
        )
        if cursor.rowcount == 0:
            return None
        row = connection.execute(
            "SELECT * FROM activities WHERE id = ?", (activity_id,),
        ).fetchone()
        return ActivityRead(**dict(row))


def _read_study_plan(connection: sqlite3.Connection, plan_id: int) -> StudyPlanRead | None:
    row = connection.execute("SELECT * FROM study_plans WHERE id = ?", (plan_id,)).fetchone()
    if row is None:
        return None
    items = connection.execute(
        """SELECT pi.activity_id, pi.planned_date, pi.planned_minutes
           FROM plan_items AS pi JOIN activities AS a ON a.id = pi.activity_id
           WHERE pi.plan_id = ? ORDER BY pi.planned_date, a.position""", (plan_id,),
    ).fetchall()
    days = []
    for availability in json.loads(row["availability_json"]):
        daily_items = [
            PlannedItem(activity_id=item["activity_id"], planned_minutes=item["planned_minutes"])
            for item in items if item["planned_date"] == availability["date"]
        ]
        used = sum(round(item.planned_minutes * 100) for item in daily_items)
        capacity = round(availability["minutes"] * 100)
        days.append(PlannedDay(
            date=availability["date"], available_minutes=capacity / 100,
            planned_minutes=used / 100, remaining_minutes=(capacity - used) / 100,
            items=daily_items,
        ))
    return StudyPlanRead(
        id=row["id"], created_at=row["created_at"].replace(" ", "T") + "Z",
        objective=row["objective"], speed=row["speed"], days=days,
        unscheduled_activity_ids=json.loads(row["unscheduled_ids_json"]),
        ai=AIResult.model_validate_json(row["ai_response_json"]),
    )


def save_study_plan(database_path: Path, plan: StudyPlanPreview, ai: AIResult) -> StudyPlanRead:
    """Confirma plano e todos os itens juntos; qualquer erro desfaz a transação."""
    availability = [
        {"date": day.date.isoformat(), "minutes": day.available_minutes} for day in plan.days
    ]
    with connect(database_path) as connection:
        plan_id = connection.execute(
            """INSERT INTO study_plans
               (objective, speed, availability_json, unscheduled_ids_json, ai_status,
                ai_response_json, model, latency_ms, input_tokens, output_tokens)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (plan.objective, plan.speed, json.dumps(availability),
             json.dumps(plan.unscheduled_activity_ids), ai.status, ai.model_dump_json(),
             ai.model, ai.latency_ms, ai.input_tokens, ai.output_tokens),
        ).lastrowid
        connection.executemany(
            """INSERT INTO plan_items (plan_id, activity_id, planned_date, planned_minutes)
               VALUES (?, ?, ?, ?)""",
            [(plan_id, item.activity_id, day.date.isoformat(), item.planned_minutes)
             for day in plan.days for item in day.items],
        )
        saved = _read_study_plan(connection, plan_id)
        assert saved is not None
        return saved


def get_study_plan(database_path: Path, plan_id: int) -> StudyPlanRead | None:
    with connect(database_path) as connection:
        return _read_study_plan(connection, plan_id)
