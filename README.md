# Academic Hub AI

API para organizar atividades de estudo conforme a sequência e o tempo disponível
em cada dia. **Python calcula o cronograma; Gemini fornece orientações sobre o
plano.** Atividades, progresso e resultados são persistidos em SQLite.

O projeto usa Python, FastAPI, Pydantic, SQLite e o SDK oficial Google Gen AI.
A [interface local](#interface-local) de disponibilidade usa React e TypeScript.

[Funcionalidades](#funcionalidades) · [Instalação](#instalação) ·
[Uso](#uso) · [API](#api) · [Testes](#testes) ·
[Segurança e limitações](#segurança-e-limitações) ·
[Decisões de arquitetura](docs/decisions/README.md) · [Documentação](#documentação)

## Funcionalidades

- Cadastro de vídeos e revisões com duração original e posição na sequência.
- Consulta de atividades e atualização da conclusão.
- Rotina semanal persistente, ajustes por data e consulta dos minutos disponíveis
  em períodos de até 366 dias.
- Planejamento de pendências inteiras em até sete dias, respeitando ordem e
  capacidade diária. A velocidade de reprodução afeta somente vídeos.
- Orientações do Gemini com validação de formato e referências às atividades.
- Consulta de planos salvos sem recalcular ou chamar a IA novamente.
- Replanejamento com o progresso atual, preservando os planos anteriores.

Se o Gemini estiver indisponível, o cronograma calculado pode ser salvo normalmente,
com `ai.status: "unavailable"` e o motivo da ausência de orientações.

## Instalação

Ambiente validado: **Python 3.12.0 e Windows/PowerShell**. Git é necessário para
clonar o repositório. Na pasta em que deseja manter o projeto:

```powershell
git clone https://github.com/Gc0ssta/academic-hub-ai-api.git
Set-Location academic-hub-ai-api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

O arquivo `requirements-dev.txt` inclui as dependências da aplicação e dos testes.
Para executar apenas a aplicação, use `requirements.txt` na instalação.

Inicie o servidor local:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Abra [Swagger UI](http://127.0.0.1:8000/docs) para enviar pedidos com **Try it out**
e **Execute**. O contrato OpenAPI está em
[/openapi.json](http://127.0.0.1:8000/openapi.json). Ctrl+C encerra o servidor.

O arquivo `academic_hub.sqlite3` é criado automaticamente na raiz do projeto.
Os dados permanecem entre reinícios. O SQLite funciona sem servidor separado.

### Interface local

Com a API na porta 8000 e o Node.js 24 instalado, abra outro terminal na raiz
do projeto e execute os comandos abaixo. O front-end é opcional.

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

Abra [Academic Hub AI](http://127.0.0.1:5173). Em **Disponibilidade**, cadastre a
rotina ou edite os sete dias juntos. Selecione uma data no calendário ou use
**Nova exceção**. Registrar zero deixa a data sem tempo de estudo. Remover o
ajuste restaura a rotina. **Hoje** mostra o tempo disponível na data atual.
As alterações são gravadas pela API na mesma base usada pelo Swagger.

O servidor de desenvolvimento do Vite encaminha apenas as rotas de disponibilidade
para a API local. A interface não requer chave do Gemini. Dentro de `frontend`,
`npm.cmd test` executa os testes de calendário e de chamadas HTTP simuladas.
`npm.cmd run build` verifica os tipos e gera a versão estática em `dist`.
Para servir essa versão, o servidor precisa encaminhar `/availability` à API.

### Configurar Gemini

Cadastro, consulta e cálculo funcionam sem chave. Para habilitar as orientações:

1. Obtenha uma chave no [Google AI Studio](https://aistudio.google.com/apikey),
   conforme a [documentação oficial](https://ai.google.dev/gemini-api/docs/api-key).
2. Crie a configuração local sem sobrescrever um arquivo existente:

   ```powershell
   if (-not (Test-Path -LiteralPath .env)) { Copy-Item -LiteralPath .env.example -Destination .env }
   notepad .env
   ```

3. Preencha `GEMINI_API_KEY` e salve como `.env`, não `.env.txt`.
   O modelo padrão é `gemini-3.5-flash-lite`, configurável por `GEMINI_MODEL`.
   Variáveis do processo têm prioridade sobre o arquivo.
4. Opcionalmente, verifique o acesso com uma chamada real:

   ```powershell
   .\.venv\Scripts\python.exe -m app.check_gemini
   ```

Chamadas reais estão sujeitas às cotas e condições da conta no provedor.
Não compartilhe a chave ou inclua o `.env` em commits.

## Uso

O exemplo considera uma base vazia. Em uma base existente, consulte
`GET /activities`, escolha uma posição livre e use os IDs retornados pela API.
O planejamento considera todas as atividades pendentes.

**1. Cadastre uma atividade** com `POST /activities`:

```json
{
  "title": "Introdução ao SQL",
  "subject": "Banco de Dados",
  "kind": "video",
  "duration_minutes": 30,
  "position": 1
}
```

**2. Gere um plano** com `POST /study-plans`:

```json
{
  "objective": "Aprender SELECT e WHERE com exemplos simples",
  "speed": 2,
  "availability": [{"date": "2026-11-29", "minutes": 20}]
}
```

O vídeo ocupa 15 minutos e deixa 5 disponíveis. A resposta `201` contém o ID do
plano, os dias, as atividades sem espaço e o resultado da IA. Datas passadas são
aceitas para simulações; a disponibilidade é informada em minutos por data.

Com IA disponível, as orientações estão em `ai.guidance.summary` e
`ai.guidance.tips`. Sem IA, `guidance` é nulo e `ai.reason` informa o motivo.

**3. Consulte o resultado** em `GET /study-plans/{plan_id}`. **4. Atualize o
progresso** em `PATCH /activities/{activity_id}` com `{"completed": true}`.
**5. Gere outro plano**: a atividade concluída é excluída do novo cálculo, mas o
plano anterior permanece igual. Use `{"completed": false}` para reabrir a atividade.

Outros pedidos estão em [examples/requests.http](examples/requests.http).
O [exemplo local](examples/planner_demo.py) calcula os minutos por data a partir
de uma rotina semanal com uma exceção e gera o plano sem banco nem rede.
Para executá-lo, use o comando abaixo.

```powershell
.\.venv\Scripts\python.exe -m examples.planner_demo
```

### Disponibilidade semanal

Em [Swagger UI](http://127.0.0.1:8000/docs), abra **Disponibilidade**.
Use `PUT /availability/weekly` para salvar os sete dias de uma vez. O exemplo
substitui uma rotina anterior e mantém as exceções cadastradas.

```json
{
  "days": [
    {"weekday": 0, "minutes": 120},
    {"weekday": 1, "minutes": 60},
    {"weekday": 2, "minutes": 60},
    {"weekday": 3, "minutes": 60},
    {"weekday": 4, "minutes": 60},
    {"weekday": 5, "minutes": 0},
    {"weekday": 6, "minutes": 0}
  ]
}
```

1. Envie `{"minutes": 0}` em `PUT /availability/exceptions/2026-12-14`.
2. Consulte `GET /availability?start=2026-12-14&end=2026-12-21`. A primeira
   segunda-feira tem 0 minutos e a seguinte continua com 120.
3. Remova a exceção com `DELETE /availability/exceptions/2026-12-14`.
   Ao repetir a consulta, ambas as segundas têm 120 minutos.

Essas operações funcionam sem Gemini. Para criar um plano, consulte até sete
dias e use a lista retornada no campo `availability` de `POST /study-plans`.
A criação continua recebendo as datas explicitamente e pode chamar o Gemini.

## API

| Método e caminho | Finalidade | Sucesso |
|---|---|---|
| `GET /health` | Verificar se a aplicação responde; não verifica banco ou Gemini | `200` |
| `POST /activities` | Cadastrar uma atividade pendente | `201` |
| `GET /activities` | Listar atividades por posição | `200` |
| `PATCH /activities/{activity_id}` | Marcar ou desmarcar conclusão | `200` |
| `GET /availability/weekly` | Consultar a rotina de segunda (0) a domingo (6) | `200` |
| `PUT /availability/weekly` | Cadastrar ou substituir a semana completa | `200` |
| `GET /availability/exceptions` | Listar os ajustes por data | `200` |
| `PUT /availability/exceptions/{date}` | Definir os minutos de uma data específica | `200` |
| `DELETE /availability/exceptions/{date}` | Remover o ajuste e restaurar o padrão semanal | `204` |
| `GET /availability?start=...&end=...` | Calcular a disponibilidade com as exceções, incluindo as duas datas | `200` |
| `POST /study-plans` | Calcular e salvar um plano | `201` |
| `GET /study-plans/{plan_id}` | Recuperar um plano salvo | `200` |

Erros tratados incluem `422` para entrada inválida, `409` para posição ocupada ou
período solicitado sem rotina completa, `404` para recurso inexistente
e `503` para erro operacional do banco. `201` confirma que o plano foi salvo.
O sucesso da IA é informado separadamente em `ai.status`.

## Testes

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
```

A última execução registrada aprovou **179 testes**, com bancos temporários e SDK
simulado, sem chave real ou consumo do Gemini. A integração externa foi validada
separadamente, com criação e recuperação de um plano com orientações reais.
[Cenários, resultados e limites das verificações](docs/testing.md).

## Segurança e limitações

- Uso local e individual, sem autenticação ou hospedagem. As telas cobrem
  disponibilidade. As operações de atividades e planos ficam na API e no Swagger.
- `.env`, banco local e ambiente virtual são ignorados pelo Git;
  `.env.example` contém apenas a configuração de exemplo, sem credencial.
- Objetivo, cronograma e dados das atividades planejadas são enviados ao Google.
  Use dados fictícios em demonstrações. A chave autentica o SDK e não integra o
  contexto do modelo.
- Orientações exigem revisão humana: validar JSON e IDs não garante a veracidade
  do texto nem resistência completa a instruções maliciosas.
- Sem edição geral/exclusão de atividades, paginação, migrações de banco ou
  controle de frequência de chamadas. A consulta de planos é feita por ID.
- Sem faixas de horário, projetos/provas ou pré-requisitos
  automáticos. O planejador usa minutos por data e a ordem informada.

[Regras e limites funcionais](docs/business-rules.md) ·
[Tratamento de falhas, limites da IA e decisões técnicas](docs/architecture.md)

## Documentação

Os [registros de decisão arquitetural (ADRs)](docs/decisions/README.md)
explicam as escolhas e as alternativas consideradas, como
[por que o cronograma é calculado em Python](docs/decisions/003-planejamento-deterministico.md).

### API atual · 0.6.0

| Documento | Conteúdo |
|---|---|
| [Arquitetura](docs/architecture.md) | Componentes, fluxo, persistência, integração e segurança |
| [Regras de negócio](docs/business-rules.md) | Cadastro, progresso, sequência, capacidade e escopo |
| [Testes e validação](docs/testing.md) | Execução, cenários cobertos, evidências e limitações |
| [Exemplos HTTP](examples/requests.http) | Pedidos para uso com o servidor local |

### Evolução planejada

A API atual utiliza [cinco tabelas](app/schema.sql) e preserva os planos anteriores.
O modelo de 18 tabelas prevê um plano vigente por trimestre e histórico de
simulados. Essa mudança ainda não foi implementada.

| Documento | Conteúdo |
|---|---|
| [Requisitos](docs/requirements.md) | Planejamento trimestral, progresso, materiais e simulados |
| [Diagrama e entregas](docs/roadmap.md) | Relações entre as tabelas, ordem de implementação e critérios de validação |
| [Modelo de dados em DBML](docs/model.dbml) | Campos, chaves e restrições propostas |

O [Academic Hub original](https://github.com/Gc0ssta/academic-hub-api) serviu de
referência para regras de estudo. Este repositório é independente e não importa
nem modifica seu código. A referência consultada está nas regras de negócio.
