"""Execute: python -m examples.planner_demo. Dados fictícios, sem acesso ao banco."""

from datetime import date

from app.availability import gerar_disponibilidades_periodo
from app.planner import build_plan
from app.schemas import ActivityRead, StudyPlanCreate


def main() -> None:
    activities = [
        ActivityRead(id=1, title="Vídeo SQL", subject="BD", kind="video",
                     duration_minutes=30, position=1, completed=False),
        ActivityRead(id=2, title="Revisão SQL", subject="BD", kind="review",
                     duration_minutes=10, position=2, completed=False),
        ActivityRead(id=3, title="Vídeo JOIN", subject="BD", kind="video",
                     duration_minutes=20, position=3, completed=False),
    ]
    sunday = date(2026, 11, 29)
    monday = date(2026, 11, 30)
    weekly = {0: 120, 1: 120, 2: 60, 3: 60, 4: 90, 5: 180, 6: 20}
    # Só nesta segunda-feira há 10 minutos disponíveis em vez dos 120 habituais.
    days = gerar_disponibilidades_periodo(sunday, monday, weekly, {monday: 10})
    request = StudyPlanCreate(objective="Aprender SQL", speed=2, availability=days)
    result = build_plan(activities, request)
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
