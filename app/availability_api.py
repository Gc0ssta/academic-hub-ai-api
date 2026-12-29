"""Rotas para configurar a rotina e consultar os minutos disponíveis por data."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from app import database
from app.availability import gerar_disponibilidades_periodo
from app.schemas import (
    AvailabilityMinutes, AvailabilityPeriod, CalendarDate, DayAvailability, WeeklyAvailability,
)

WEEK_REQUIRED = "Cadastre os sete dias da semana em PUT /availability/weekly."


def create_availability_router(database_path: Path) -> APIRouter:
    router = APIRouter(prefix="/availability", tags=["Disponibilidade"])

    @router.get("/weekly", responses={404: {"description": WEEK_REQUIRED}})
    def get_weekly_availability() -> WeeklyAvailability:
        """Consulta a rotina de segunda a domingo, sem aplicar exceções."""
        week = database.get_weekly_availability(database_path)
        if week is None:
            raise HTTPException(status_code=404, detail=WEEK_REQUIRED)
        return week

    @router.put("/weekly")
    def save_weekly_availability(week: WeeklyAvailability) -> WeeklyAvailability:
        """Cadastra ou substitui os sete dias juntos. Segunda é 0 e domingo é 6."""
        return database.save_weekly_availability(database_path, week)

    @router.get("/exceptions")
    def list_exceptions() -> list[DayAvailability]:
        """Lista somente as datas com ajuste, em ordem cronológica."""
        return database.list_availability_exceptions(database_path)

    @router.put("/exceptions/{date}")
    def save_exception(date: CalendarDate, adjustment: AvailabilityMinutes) -> DayAvailability:
        """Substitui o tempo disponível nessa data. Zero indica um dia sem tempo."""
        day = DayAvailability(date=date, minutes=adjustment.minutes)
        database.save_availability_exception(database_path, day)
        return day

    @router.delete(
        "/exceptions/{date}", status_code=204,
        responses={404: {"description": "Exceção não encontrada."}},
    )
    def delete_exception(date: CalendarDate) -> None:
        """Remove o ajuste para voltar a usar a rotina semanal nessa data."""
        if not database.delete_availability_exception(database_path, date):
            raise HTTPException(status_code=404, detail="Exceção não encontrada.")

    @router.get("", responses={409: {"description": WEEK_REQUIRED}})
    def get_availability(period: Annotated[AvailabilityPeriod, Query()]) -> list[DayAvailability]:
        """Calcula de 1 a 366 dias, incluindo início e fim, com as exceções aplicadas."""
        week, exceptions = database.get_availability_inputs(database_path, period.start, period.end)
        if week is None:
            raise HTTPException(status_code=409, detail=WEEK_REQUIRED)
        return gerar_disponibilidades_periodo(
            period.start, period.end,
            {day.weekday: day.minutes for day in week.days},
            {day.date: day.minutes for day in exceptions},
        )

    return router
