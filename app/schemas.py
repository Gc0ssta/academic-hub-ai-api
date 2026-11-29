"""Formatos e regras de validação das entradas e respostas HTTP."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

SQLITE_MAX_INTEGER = 9_223_372_036_854_775_807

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
