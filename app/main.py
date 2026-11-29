"""Primeiras rotas. Armazenamento temporário em memória, substituído na etapa 3."""

from threading import Lock

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.schemas import ActivityCreate, ActivityRead


def create_app() -> FastAPI:
    """Cria uma aplicação com dados independentes para execução e testes."""
    application = FastAPI(
        title="Academic Hub AI",
        version="0.2.0",
        description=(
            "Etapa 2: cadastro e consulta de atividades em memória. "
            "Os dados são perdidos ao reiniciar. Uso local, com um único processo."
        ),
    )
    activities: dict[int, ActivityRead] = {}
    activities_lock = Lock()

    @application.exception_handler(RequestValidationError)
    def invalid_request(_request: Request, exc: RequestValidationError) -> JSONResponse:
        # Não repetir valores recebidos: números infinitos não são JSON válido
        # e campos enviados por engano podem conter dados sensíveis.
        details = [
            {"loc": error["loc"], "msg": error["msg"], "type": error["type"]}
            for error in exc.errors()
        ]
        return JSONResponse(status_code=422, content={"detail": details})

    @application.get("/health", tags=["Status"])
    def health() -> dict[str, str]:
        """Confirma que esta API responde; não verifica acesso ao Gemini."""
        return {"status": "ok"}

    @application.post(
        "/activities",
        response_model=ActivityRead,
        status_code=status.HTTP_201_CREATED,
        tags=["Atividades"],
        responses={409: {"description": "Posição já ocupada por outra atividade."}},
    )
    def create_activity(activity: ActivityCreate) -> ActivityRead:
        """Cadastra uma atividade pendente. A posição deve ser única."""
        # Evita duas requisições simultâneas reservarem o mesmo ID ou posição.
        with activities_lock:
            for existing in activities.values():
                if existing.position == activity.position:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Já existe uma atividade nessa posição.",
                    )
            activity_id = len(activities) + 1
            saved = ActivityRead(
                **activity.model_dump(), id=activity_id, completed=False,
            )
            activities[activity_id] = saved
        return saved

    @application.get(
        "/activities", response_model=list[ActivityRead], tags=["Atividades"],
    )
    def list_activities() -> list[ActivityRead]:
        """Lista atividades pela posição informada, incluindo seu progresso."""
        with activities_lock:
            return sorted(activities.values(), key=lambda activity: activity.position)

    return application


app = create_app()
