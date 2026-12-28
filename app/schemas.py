"""Formatos e regras de validação das entradas e respostas HTTP."""

from datetime import date
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

SQLITE_MAX_INTEGER = 9_223_372_036_854_775_807
DailyMinutes = Annotated[float, Field(ge=0, le=1440, allow_inf_nan=False, strict=True)]


class ActivityCreate(BaseModel):
    """Dados fornecidos pelo usuário ao cadastrar uma atividade pendente."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=120)
    subject: str = Field(min_length=1, max_length=80)
    kind: Literal["video", "review"]
    duration_minutes: float = Field(gt=0, le=1440, allow_inf_nan=False, strict=True)
    position: int = Field(gt=0, le=SQLITE_MAX_INTEGER, strict=True)


class ActivityRead(ActivityCreate):
    """Resposta: dados da atividade mais identificação e progresso."""

    id: int
    completed: bool


class ActivityUpdate(BaseModel):
    """Atualiza somente a conclusão, sem alterar duração ou identificação."""

    model_config = ConfigDict(extra="forbid")

    completed: bool = Field(strict=True)


class DayAvailability(BaseModel):
    """Minutos informados para uma data, incluindo dias sem tempo disponível."""

    model_config = ConfigDict(extra="forbid")

    date: date
    minutes: DailyMinutes


class StudyPlanCreate(BaseModel):
    """Entrada validada da rota de geração de planos e do cálculo independente."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    objective: str = Field(min_length=1, max_length=500)
    speed: float = Field(default=1.0, gt=0, allow_inf_nan=False, strict=True)
    availability: list[DayAvailability] = Field(min_length=1, max_length=7)

    @model_validator(mode="after")
    def validate_dates(self) -> Self:
        dates = [day.date for day in self.availability]
        if len(set(dates)) != len(dates):
            raise ValueError("Informe cada data uma única vez.")
        if (max(dates) - min(dates)).days > 6:
            raise ValueError("O período deve abranger no máximo sete dias corridos.")
        return self


class PlannedItem(BaseModel):
    activity_id: int
    planned_minutes: float


class PlannedDay(BaseModel):
    date: date
    available_minutes: float
    planned_minutes: float
    remaining_minutes: float
    items: list[PlannedItem]


class StudyPlanPreview(BaseModel):
    """Cálculo puro: ainda sem ID persistido ou orientações da IA."""

    objective: str
    speed: float
    days: list[PlannedDay]
    unscheduled_activity_ids: list[int]


class ActivityAdvice(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)

    activity_id: int = Field(gt=0)
    advice: str = Field(min_length=1, max_length=500)


class Guidance(BaseModel):
    """A IA só pode fornecer texto e referências, nunca editar o cronograma."""

    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)

    summary: str = Field(min_length=1, max_length=1000)
    tips: list[ActivityAdvice] = Field(min_length=1, max_length=50)


class AIResult(BaseModel):
    status: Literal["available", "unavailable"]
    reason: Literal[
        "no_scheduled_activities", "context_limit", "missing_configuration",
        "rate_limit", "request_failed", "invalid_response",
    ] | None = None
    guidance: Guidance | None = None
    model: str | None = None
    latency_ms: float | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None


class StudyPlanRead(StudyPlanPreview):
    id: int
    created_at: str
    ai: AIResult
