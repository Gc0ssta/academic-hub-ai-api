"""Distribuição determinística: sem HTTP, banco de dados ou chamadas à IA."""

from fractions import Fraction
from math import ceil, floor

from app.schemas import (
    ActivityRead, PlannedDay, PlannedItem, StudyPlanCreate, StudyPlanPreview,
)


def estimate_units(activity: ActivityRead, speed: float) -> int:
    """Reserva centésimos de minuto, arredondando para cima sem ponto flutuante."""
    duration = Fraction(str(activity.duration_minutes))
    if activity.kind == "video":
        duration /= Fraction(str(speed))
    return ceil(duration * 100)


def build_plan(activities: list[ActivityRead], request: StudyPlanCreate) -> StudyPlanPreview:
    """Planeja pendências inteiras em ordem, sem modificar os objetos recebidos.

    Contrato: modelos Pydantic validados; IDs e posições das atividades são únicos.
    Datas não informadas não recebem atividades. Não há conclusão automática.
    """
    if len({activity.id for activity in activities}) != len(activities):
        raise ValueError("IDs de atividades devem ser únicos.")
    if len({activity.position for activity in activities}) != len(activities):
        raise ValueError("Posições de atividades devem ser únicas.")

    pending = sorted(
        (activity for activity in activities if not activity.completed),
        key=lambda activity: activity.position,
    )
    durations = [estimate_units(activity, request.speed) for activity in pending]
    next_index = 0
    days = []

    for availability in sorted(request.availability, key=lambda day: day.date):
        capacity = floor(Fraction(str(availability.minutes)) * 100)
        used = 0
        items = []
        while next_index < len(pending):
            duration = durations[next_index]
            if used + duration > capacity:
                # Preserva a sequência: não tenta encaixar uma atividade posterior.
                break
            items.append(PlannedItem(
                activity_id=pending[next_index].id,
                planned_minutes=duration / 100,
            ))
            used += duration
            next_index += 1

        days.append(PlannedDay(
            date=availability.date,
            available_minutes=capacity / 100,
            planned_minutes=used / 100,
            remaining_minutes=(capacity - used) / 100,
            items=items,
        ))

    return StudyPlanPreview(
        objective=request.objective,
        speed=request.speed,
        days=days,
        unscheduled_activity_ids=[activity.id for activity in pending[next_index:]],
    )
