"""Configuração local; variáveis do processo têm prioridade sobre o .env."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
DEFAULT_MODEL = "gemini-3.5-flash-lite"
DATABASE_PATH = Path(__file__).resolve().parents[1] / "academic_hub.sqlite3"


@dataclass(frozen=True)
class Settings:
    api_key: str = field(repr=False)
    model: str


def load_settings(env_file: Path = ENV_FILE) -> Settings:
    values = dotenv_values(env_file, interpolate=False, encoding="utf-8-sig")
    api_key = (os.environ.get("GEMINI_API_KEY", values.get("GEMINI_API_KEY")) or "").strip()
    model = (os.environ.get("GEMINI_MODEL", values.get("GEMINI_MODEL")) or DEFAULT_MODEL).strip()
    if not api_key:
        raise ValueError("Configure GEMINI_API_KEY no arquivo .env local. Consulte o README.")
    if not model:
        raise ValueError("GEMINI_MODEL não pode conter apenas espaços.")
    return Settings(api_key=api_key, model=model)
