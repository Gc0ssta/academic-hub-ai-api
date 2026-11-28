"""Teste manual: python -m app.check_gemini. Faz uma chamada real, sem simulação."""

import sys

from google import genai
from google.genai import errors, types

from app.config import load_settings


def main() -> int:
    try:
        settings = load_settings()
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    try:
        with genai.Client(
            api_key=settings.api_key,
            vertexai=False,
            http_options=types.HttpOptions(
                timeout=30_000,
                retry_options=types.HttpRetryOptions(attempts=1),
            ),
        ) as client:
            response = client.models.generate_content(
                model=settings.model,
                contents="Em português, dê uma dica de estudo em uma frase curta.",
                config=types.GenerateContentConfig(max_output_tokens=256),
            )
            reply = response.text
    except errors.APIError as exc:
        messages = {
            400: "Requisição rejeitada: confira a chave e o modelo no AI Studio.",
            401: "Autenticação recusada: confira a chave no AI Studio.",
            403: "Acesso negado: confira a chave e as permissões do projeto.",
            404: "Modelo indisponível: confira GEMINI_MODEL e o acesso da sua conta.",
            429: "Limite de uso atingido: confira a cota no AI Studio e tente depois.",
        }
        print(messages.get(exc.code, "Gemini indisponível. Tente novamente mais tarde."), file=sys.stderr)
        return 1
    except Exception:
        # Não imprimir a exceção: respostas HTTP podem conter informações sensíveis.
        print("Falha de conexão ou do SDK. Confira a rede e as dependências; prazo por requisição: 30 s.", file=sys.stderr)
        return 1

    if not reply or not reply.strip():
        print("Gemini respondeu sem texto; a conexão ainda não foi validada com sucesso.", file=sys.stderr)
        return 1

    print("Chamada real ao Gemini concluída.")
    print(reply.strip().replace(settings.api_key, "[credencial omitida]"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
