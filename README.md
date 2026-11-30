# Academic Hub AI

API de planejamento de estudos: **Python calcula o cronograma; Gemini oferece
orientações sobre o plano calculado**. SQLite mantém atividades, progresso e
histórico. Se a IA falhar, o plano continua disponível com a falha explicitada.

MVP local concluído em 29/11/2026. API `0.5.0`, **133 testes aprovados** e integração
real com Gemini validada. Projeto independente, desenvolvido com assistência de
IA e revisão guiada, sem modificar o [Academic Hub original](https://github.com/Gc0ssta/academic-hub-api).

## Funcionalidades

- Cadastrar vídeos e revisões com duração original e ordem explícita.
- Consultar atividades e marcar/desmarcar conclusão.
- Planejar pendências inteiras em até sete dias, respeitando capacidade e sequência.
  Velocidade afeta somente vídeos.
- Receber orientações estruturadas do Gemini, validando formato e IDs citados.
- Salvar e consultar planos sem recalcular ou chamar a IA novamente.
- Replanejar usando o progresso atual e preservar os planos anteriores.

## Executar no Windows / PowerShell

Ambiente validado: Python **3.12.0**. Para obter o projeto em outro computador:

```powershell
git clone https://github.com/Gc0ssta/academic-hub-ai-api.git
Set-Location academic-hub-ai-api
```

Se já tem o projeto, abra sua pasta existente. Dentro dela, prepare e execute:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Se o ambiente e as dependências já estão preparados, execute somente o último
comando. Abra [Swagger UI](http://127.0.0.1:8000/docs), use **Try it out** e
**Execute**. Ctrl+C encerra o servidor. O banco `academic_hub.sqlite3` é criado
na raiz do projeto e preservado entre reinícios. Não o apague para repetir uma
demonstração. Não é necessário instalar um servidor SQLite.

### Configurar Gemini

Sem chave, cadastro, consulta e cálculo funcionam; planos com itens ficam com
`ai.status: "unavailable"` e `ai.reason: "missing_configuration"`.

1. Obtenha a chave no [Google AI Studio](https://aistudio.google.com/apikey),
   seguindo a [documentação oficial](https://ai.google.dev/gemini-api/docs/api-key).
2. Crie o arquivo local somente se ainda não existir:

   ```powershell
   if (-not (Test-Path -LiteralPath .env)) { Copy-Item -LiteralPath .env.example -Destination .env }
   notepad .env
   ```

3. Preencha `GEMINI_API_KEY=` com sua chave, sem espaço depois de `=`; mantenha o
   modelo do exemplo. Salve como `.env`, não `.env.txt`. Se já configurou sua chave,
   não precisa repetir esses passos.
4. Opcionalmente, valide com **uma chamada real**, sujeita à cota da conta:

   ```powershell
   .\.venv\Scripts\python.exe -m app.check_gemini
   ```

Modelo padrão: `gemini-3.5-flash-lite`; `GEMINI_MODEL` permite configurá-lo.
Variáveis do processo têm prioridade sobre `.env`. Nunca coloque chaves no código,
Git ou capturas de tela. `.gitignore` exclui `.env`, bancos e `.venv`;
`.env.example` é apenas o modelo sem credencial. Uma chave preenchida não comprova
validade: uma chamada aceita verifica acesso naquele momento. Cotas e
disponibilidade dependem da conta/provedor; o fluxo local não exige cobrança.

## Rotas

| Método e caminho | Resultado |
|---|---|
| `GET /health` | `200`: aplicação responde; não verifica banco ou Gemini |
| `POST /activities` | `201`: atividade criada, inicialmente pendente |
| `GET /activities` | `200`: atividades ordenadas por posição |
| `PATCH /activities/{activity_id}` | `200`: conclusão atualizada |
| `POST /study-plans` | `201`: plano salvo; confira separadamente `ai.status` |
| `GET /study-plans/{plan_id}` | `200`: resultado histórico salvo |

Erros: `422` para entrada inválida, `409` para posição ocupada, `404` para ID
inexistente e `503` para erro operacional do banco. `201` confirma criação,
não apenas recebimento do pedido. Códigos HTTP diferem dos códigos de saída
`0`, `1` e `2` do comando `check_gemini`.

## Demonstração curta

Use dados fictícios. Consulte `GET /activities` e escolha uma posição livre.
O exemplo pressupõe uma base sem atividades; numa base existente, o plano
considera todas as pendentes. Anote os IDs retornados, sem presumir `1`.

**1. Cadastre** em `POST /activities`:

```json
{
  "title": "Introdução ao SQL",
  "subject": "Banco de Dados",
  "kind": "video",
  "duration_minutes": 30,
  "position": 1
}
```

**2. Gere** em `POST /study-plans` (pode consumir uma chamada real):

```json
{
  "objective": "Aprender SELECT e WHERE com exemplos simples",
  "speed": 2,
  "availability": [{"date": "2026-11-29", "minutes": 20}]
}
```

O vídeo reserva 15 minutos e deixa 5 livres. Com IA disponível, a resposta contém
`ai.guidance.summary` e `ai.guidance.tips`. Sem IA, preserva o cronograma e informa
`guidance: null` e o motivo. Datas passadas são aceitas para simulações.

**3. Consulte** `GET /study-plans/{plan_id}`: nenhuma nova chamada à IA.
**4. Conclua** a atividade com PATCH e `{"completed": true}`.
**5. Gere outro plano:** ele exclui a concluída; consultar o anterior preserva o
histórico. Reiniciar o servidor também preserva ambos.

Mais pedidos: [examples/requests.http](examples/requests.http).
Exemplo do cálculo sem banco ou rede:

```powershell
.\.venv\Scripts\python.exe -m examples.planner_demo
```

## Arquitetura e decisões

```mermaid
flowchart TD
    A[Pedido HTTP] --> B[FastAPI e validação Pydantic]
    B --> C[Consultar atividades no SQLite]
    C --> D[Planejador Python]
    D --> E[Gemini: orientações sobre o plano]
    E --> F[Validar resposta ou registrar indisponibilidade]
    F --> G[Salvar plano e itens em uma transação SQLite]
    G --> H[Resposta HTTP com plano e estado da IA]
```

| Arquivo | Responsabilidade |
|---|---|
| `app/main.py` | Rotas, inicialização e erros HTTP |
| `app/schemas.py` | Modelos Pydantic de entrada e saída |
| `app/planner.py` | Cálculo determinístico, independente de banco e IA |
| `app/database.py` | Conexões, SQL parametrizado, persistência e transações |
| `app/schema.sql` | Tabelas `activities`, `study_plans`, `plan_items` e restrições |
| `app/gemini.py` | Contexto, SDK oficial, validação de respostas e falhas |
| `app/config.py` | Configuração local e caminho do banco |
| `app/check_gemini.py` | Validação manual de acesso real ao provedor |
| `tests/` | Regras, API, persistência e integração com SDK simulado |

SQL explícito facilita aprender e inspecionar consultas. SQLite evita operar um
servidor de banco. O planejador reserva centésimos de minuto, arredondando duração
para cima e capacidade para baixo. A IA não decide a distribuição nem possui
ferramenta para alterar o banco.

## Testes e evidências

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
git check-ignore .env .venv/ exemplo.sqlite3
```

- **133 testes aprovados:** regras, validações, falhas da IA, transações,
  histórico e isolamento. Bancos temporários e respostas simuladas; sem chave
  real ou consumo de Gemini.
- **Chamada real validada separadamente:** plano com `201` e IA `available`,
  consulta e reabertura; também confirmada pelo usuário via Swagger.
- **Revisão final:** HTTP real com Uvicorn em porta isolada, banco temporário,
  configuração ausente e reinício do processo. Sem ler `.env` local ou chamar
  Gemini nessa revisão. Dependências consistentes.

Detalhes e limites das evidências: [relatório final](docs/final-report.md).

## Limitações e dados enviados

- Uso local, um estudante, sem autenticação, interface própria, hospedagem,
  paginação, exclusão ou edição de atividades além da conclusão.
- Até sete datas num período de sete dias. Atividades inteiras, sequência
  explícita, sem alternância automática, projetos/provas ou pré-requisitos.
- Objetivo, cronograma e títulos/disciplinas/tipos dos itens planejados vão ao
  Google. Use dados fictícios na demonstração. A chave autentica o SDK; não entra
  no contexto do modelo nem na resposta da API.
- Sem itens, acima de 50 itens ou contexto maior que 30.000 bytes, a IA não é
  chamada. O plano completo continua salvo. Timeout configurado de 30 segundos
  por requisição, uma tentativa e limite de 4096 tokens de saída.
- Motivos de indisponibilidade: `no_scheduled_activities`, `context_limit`,
  `missing_configuration`, `rate_limit`, `request_failed`, `invalid_response`.
  GET não tenta novamente; outro POST cria novo plano e pode chamar a IA.
- Validar JSON e IDs não garante correção do texto nem elimina instruções
  maliciosas. Orientações exigem revisão humana e nunca alteram o cronograma.
- Sem migrações de esquema, testes de carga ou garantia de produção.
  Publicar o código é diferente de expor o servidor na internet.

## Documentação e conclusão

- [Regras de negócio e referência original](docs/business-rules.md).
- [Guia de estudo: arquivos, funções, imports e sintaxes](docs/learning-guide.md).
- [Relatório final: testes, limitações, entrevista e currículo](docs/final-report.md).

As sete entregas de implementação estão concluídas e o código está publicado em
[Gc0ssta/academic-hub-ai-api](https://github.com/Gc0ssta/academic-hub-ai-api).
O relatório registra orçamento e validações. A API continua destinada à execução
local: publicar o repositório não hospeda o serviço nem executa chamadas ao Gemini.

Referências oficiais: [FastAPI](https://fastapi.tiangolo.com/tutorial/),
[Pydantic](https://docs.pydantic.dev/latest/concepts/fields/),
[sqlite3 no Python](https://docs.python.org/3.12/library/sqlite3.html),
[SDK Google Gen AI](https://github.com/googleapis/python-genai) e
[saída estruturada Gemini](https://ai.google.dev/gemini-api/docs/structured-output).
