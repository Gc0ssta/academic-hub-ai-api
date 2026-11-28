"""Testes locais com credenciais fictícias e sem chamadas externas."""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from google.genai import errors

from app import check_gemini
from app.config import Settings, load_settings


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)


def test_missing_key_does_not_call_provider(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(check_gemini, "load_settings", lambda: load_settings(tmp_path / ".env"))
    client = MagicMock()
    monkeypatch.setattr(check_gemini.genai, "Client", client)
    assert check_gemini.main() == 2
    client.assert_not_called()
    assert "GEMINI_API_KEY" in capsys.readouterr().err


def test_env_file_and_process_precedence_hide_secret(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("GEMINI_API_KEY=ficticia-arquivo\nGEMINI_MODEL=modelo-teste\n", encoding="utf-8-sig")
    settings = load_settings(env_file)
    assert settings.api_key == "ficticia-arquivo"
    assert settings.model == "modelo-teste"
    assert "ficticia-arquivo" not in repr(settings)
    monkeypatch.setenv("GEMINI_API_KEY", "ficticia-processo")
    assert load_settings(env_file).api_key == "ficticia-processo"


@pytest.fixture
def provider(monkeypatch):
    monkeypatch.setattr(check_gemini, "load_settings", lambda: Settings("segredo-ficticio", "modelo-teste"))
    factory = MagicMock()
    monkeypatch.setattr(check_gemini.genai, "Client", factory)
    return factory.return_value.__enter__.return_value.models.generate_content


def test_success_requires_provider_text(provider, capsys):
    provider.return_value = SimpleNamespace(text="Revise o conteúdo com exercícios.")
    assert check_gemini.main() == 0
    assert "Revise o conteúdo" in capsys.readouterr().out
    provider.assert_called_once()


@pytest.mark.parametrize("text", [None, "", "   "])
def test_empty_response_is_not_success(provider, capsys, text):
    provider.return_value = SimpleNamespace(text=text)
    assert check_gemini.main() == 1
    assert "Chamada real" not in capsys.readouterr().out


@pytest.mark.parametrize("failure", [
    RuntimeError("segredo-ficticio"),
    errors.ClientError(429, {"error": {"message": "segredo-ficticio"}}),
])
def test_errors_never_print_provider_payload(provider, capsys, failure):
    provider.side_effect = failure
    assert check_gemini.main() == 1
    output = capsys.readouterr()
    assert output.err
    assert "segredo-ficticio" not in output.out + output.err
    assert "Chamada real" not in output.out
