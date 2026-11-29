"""Execute: python -m examples.planner_demo. Dados fictícios, sem acesso ao banco."""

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
    request = StudyPlanCreate.model_validate({
        "objective": "Aprender SQL", "speed": 2,
        "availability": [
            {"date": "2026-11-29", "minutes": 20},
            {"date": "2026-11-30", "minutes": 10},
        ],
    })
    result = build_plan(activities, request)
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
