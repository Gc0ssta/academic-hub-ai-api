"""API de atividades, disponibilidade e planos, com SQLite e orientações do Gemini."""

import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, status
from fastapi import Path as PathParameter
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app import database, gemini
from app.availability_api import create_availability_router
from app.planner import build_plan
from app.config import DATABASE_PATH
from app.schemas import (
    ActivityCreate, ActivityRead, ActivityUpdate, StudyPlanCreate, StudyPlanRead,
    SQLITE_MAX_INTEGER,
)


def create_app(database_path: Path = DATABASE_PATH) -> FastAPI:
    """Usa o banco local por padrão; testes fornecem um arquivo temporário."""
    @asynccontextmanager
    async def lifespan(_application: FastAPI):
        database.initialize_database(database_path)
        yield

    application = FastAPI(
        title="Academic Hub AI",
        version="0.6.0",
        lifespan=lifespan,
        description=(
            "Planos calculados em Python, orientações reais do Gemini e persistência SQLite. "
            "Se a IA falhar, o plano permanece disponível com ai.status=unavailable. "
            "Uso local, sem autenticação."
        ),
    )

    @application.exception_handler(sqlite3.OperationalError)
    def database_unavailable(_request: Request, _exc: sqlite3.OperationalError) -> JSONResponse:
        return JSONResponse(
            status_code=503,
            content={"detail": "Banco indisponível. Verifique o arquivo ou tente novamente."},
        )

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
        try:
            return database.create_activity(database_path, activity)
        except database.PositionConflict as exc:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from None

    @application.get(
        "/activities", response_model=list[ActivityRead], tags=["Atividades"],
    )
    def list_activities() -> list[ActivityRead]:
        """Lista atividades pela posição informada, incluindo seu progresso."""
        return database.list_activities(database_path)

    @application.patch(
        "/activities/{activity_id}", response_model=ActivityRead, tags=["Atividades"],
        responses={404: {"description": "Atividade não encontrada."}},
    )
    def update_activity(
        update: ActivityUpdate,
        activity_id: int = PathParameter(gt=0, le=SQLITE_MAX_INTEGER),
    ) -> ActivityRead:
        """Marca ou desmarca a conclusão, preservando os demais campos."""
        updated = database.update_completion(database_path, activity_id, update.completed)
        if updated is None:
            raise HTTPException(status_code=404, detail="Atividade não encontrada.")
        return updated

    @application.post(
        "/study-plans", response_model=StudyPlanRead,
        status_code=status.HTTP_201_CREATED, tags=["Planos"],
    )
    def create_study_plan(request: StudyPlanCreate) -> StudyPlanRead:
        """Calcula e salva um novo plano, mesmo se as orientações ficarem indisponíveis."""
        activities = database.list_activities(database_path)
        plan = build_plan(activities, request)
        ai = gemini.generate_guidance(plan, activities)
        return database.save_study_plan(database_path, plan, ai)

    @application.get(
        "/study-plans/{plan_id}", response_model=StudyPlanRead, tags=["Planos"],
        responses={404: {"description": "Plano não encontrado."}},
    )
    def get_study_plan(
        plan_id: int = PathParameter(gt=0, le=SQLITE_MAX_INTEGER),
    ) -> StudyPlanRead:
        """Consulta o resultado salvo, sem recalcular ou fazer outra chamada à IA."""
        saved = database.get_study_plan(database_path, plan_id)
        if saved is None:
            raise HTTPException(status_code=404, detail="Plano não encontrado.")
        return saved

    application.include_router(create_availability_router(database_path))
    return application


app = create_app()
