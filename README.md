# Academic Hub AI

Planejador de estudos para um estudante, em desenvolvimento. Python calculará
o cronograma; Gemini produzirá orientações sobre esse plano. O orçamento total
é de **180 minutos de implementação**, com validação do usuário entre entregas.

## Entrega atual: etapa 2 — primeiras rotas HTTP

FastAPI recebe e valida atividades, permite cadastro temporário e consulta em
ordem. A documentação interativa está em `/docs`. **O armazenamento é em memória:
reiniciar o servidor apaga as atividades e reinicia os IDs.** Use um único processo
local; SQLite e conclusão de atividades chegam na etapa 3.

Nenhum arquivo do Academic Hub original é importado, alterado ou necessário para
executar este projeto. As rotas atuais não usam Gemini nem exigem sua chave.

### Etapa 1 — validada

Repositório Git e ambiente virtual próprios, configuração protegida, SDK oficial
do Gemini e comando de teste real preparados. **Chamada real validada pelo usuário
em 29/11/2026**, executando `python -m app.check_gemini` no ambiente virtual local.
O usuário informou a mensagem de sucesso e uma orientação textual recebida do
Gemini. A credencial foi configurada localmente e não foi compartilhada no chat.
Os testes automatizados usam respostas simuladas; a evidência de acesso real
é essa execução manual, separada dos oito testes locais.

## Preparação no Windows / PowerShell

Python usado nesta entrega: **3.12.0**. Abra o terminal nesta pasta:

```powershell
Set-Location G:\DEV\academic-hub-ai-api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

O ambiente `.venv` já foi criado nesta máquina. Os dois últimos comandos servem
para reproduzir a preparação em outro computador. Não é necessário ativar o
ambiente nem alterar a política de execução do PowerShell.

## Executar e testar a API — etapa 2

Com as dependências instaladas, execute na pasta do projeto:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Mantenha esse terminal aberto. Uvicorn é o servidor que recebe conexões HTTP e
encaminha os pedidos à aplicação FastAPI. `app.main:app` significa: use o objeto
`app` do módulo `app/main.py`. Para encerrar, pressione **Ctrl+C**.

Abra [a documentação interativa](http://127.0.0.1:8000/docs) no navegador. Ela é
gerada a partir das rotas e dos modelos de dados; permite fazer pedidos à API.

| Operação | Finalidade | Resposta esperada |
|---|---|---|
| `GET /health` | Verificar se nossa API responde | `200` e `{"status":"ok"}` |
| `POST /activities` | Cadastrar uma atividade pendente | `201` com a atividade criada |
| `GET /activities` | Consultar atividades por posição | `200` com uma lista, inicialmente `[]` |

`GET` é usado para consultar; `POST`, para criar. Método e caminho juntos
identificam a operação. JSON é o formato de texto usado para transportar os dados:
lembra um dicionário Python, mas é um formato de intercâmbio entre programas.

1. Em `/docs`, expanda **POST /activities** e clique **Try it out**.
2. Substitua o corpo do pedido pelo JSON abaixo e clique **Execute**:

   ```json
   {
     "title": "Introdução ao SQL",
     "subject": "Banco de Dados",
     "kind": "video",
     "duration_minutes": 30,
     "position": 1
   }
   ```

3. Espere `201` com esses dados, `id: 1` (no primeiro cadastro) e
   `completed: false`. O servidor atribui ID e conclusão inicial; não envie esses
   campos no cadastro. Em JSON, o booleano é `false`; em Python, é `False`.
4. Execute **GET /activities** e encontre a atividade na lista.
5. Tente cadastrar com duração `0`: espere `422`, indicando entrada inválida.
   Isso não altera a lista. Repetir uma posição com entrada válida retorna `409`.

Regras de entrada: título de 1 a 120 caracteres, disciplina de 1 a 80, sem espaços
nas extremidades; tipo `video` ou `review`; duração original numérica maior que
zero e até 1440 minutos; posição inteira positiva e única. Os limites de texto
e duração são limites técnicos do MVP. Não aceitamos campos extras, números como
texto (`"30"`) nem booleanos no lugar de números. A velocidade será aplicada
ao planejar vídeos, nunca ao cadastrar ou alterar a duração original.

`id` identifica a atividade; `position` define sua ordem. Se cadastrar posição 2
antes da posição 1, os IDs seguirão o cadastro, mas a listagem seguirá a posição.
A ordem explícita evita empates; não há alternância automática de disciplinas.

Os códigos HTTP `200`, `201`, `409` e `422` pertencem à resposta enviada ao cliente.
Eles são diferentes dos códigos de saída `0`, `1` e `2` do comando de teste Gemini.
`/health` verifica somente esta aplicação, não disponibilidade ou autenticação do Google.

Exemplos adicionais estão em `examples/requests.http`. O servidor não deve ser
publicado abertamente: ainda é um MVP local sem autenticação e sem persistência.

## Entenda o código da etapa 2

Fluxo: navegador → Uvicorn → FastAPI → validação Pydantic → função da rota →
memória temporária → resposta JSON. Entrada inválida é recusada antes do cadastro.

| Arquivo | Responsabilidade |
|---|---|
| `app/main.py` | Criar a aplicação, associar caminhos às funções e cadastrar/listar em memória |
| `app/schemas.py` | Definir e validar os campos recebidos e devolvidos |
| `tests/test_api.py` | Verificar cadastro, ordenação, erros, isolamento e contrato HTTP |
| `examples/requests.http` | Guardar pedidos reproduzíveis sem credenciais |
| `requirements*.txt` | Incluir as versões de FastAPI, Pydantic, Uvicorn e do cliente HTTP de testes |

**Obrigatório — entender antes de avançar:**

- `from fastapi import FastAPI` disponibiliza a classe da aplicação.
  `FastAPI(...)` cria o objeto que organiza nossas rotas.
- `@application.post("/activities", ...)` é um decorador que associa aquela
  operação HTTP à função logo abaixo. `create_activity()` recebe dados já validados;
  `list_activities()` consulta; `health()` informa que a API responde.
- `ActivityCreate(BaseModel)` herda os recursos de validação do Pydantic.
  Diferentemente de uma anotação Python isolada, aqui a biblioteca lê os tipos e
  verifica os dados em execução. `Field(gt=0)` exige um valor maior que zero.
- `Literal["video", "review"]`, importado de `typing`, limita o tipo a essas duas
  opções. `ConfigDict` configura rejeição de campos extras e remoção de espaços.
- `ActivityRead(ActivityCreate)` reaproveita os campos do cadastro e acrescenta
  `id` e `completed` à resposta. É uma aplicação simples de herança entre classes.
- `HTTPException` interrompe o cadastro com um erro HTTP intencional; usamos
  `409` para posição ocupada. A validação de entrada gera `422` automaticamente.

**Importante — conhecer o propósito e funcionamento básico:**

- `create_app()` reúne a criação e devolve uma aplicação independente. Suas
  funções internas conseguem acessar `activities`, o dicionário daquela aplicação.
  Isso evita compartilhar dados entre testes. `app = create_app()` cria a instância
  usada pelo Uvicorn.
- `activity.model_dump()` transforma o objeto validado em dicionário. O `**` em
  `ActivityRead(**activity.model_dump(), ...)` passa seus pares como argumentos
  nomeados, equivalente a escrever `title=...`, `subject=...` e os demais campos.
- `sorted(..., key=lambda activity: activity.position)` devolve uma lista ordenada.
  A pequena função `lambda` indica que a posição é o critério de ordenação.
- `response_model` define o formato da resposta. `status.HTTP_201_CREATED` é uma
  constante com valor `201`, cujo nome explica sua intenção.
- `invalid_request()` trata `RequestValidationError`, a exceção de entrada inválida.
  `Request` representa a requisição recebida; `JSONResponse` constrói a resposta
  HTTP. O tratamento devolve campo, motivo e tipo do erro, sem repetir os valores
  recebidos. Isso também evita erro interno ao rejeitar números enormes como `1e999`.
- `TestClient` faz pedidos à aplicação dentro dos testes, sem iniciar Uvicorn ou
  chamar Gemini. Os testes da API exercitam as rotas e a validação reais.

**Complementar — aprofundar depois:**

- `Lock`, de `threading`, com `with`, impede que duas requisições reservem ao mesmo
  tempo o mesmo ID/posição nessa memória temporária. Não é bloqueio entre processos;
  o comando documentado usa um único processo. Na etapa 3, restrições SQL e
  transações substituirão essa responsabilidade do armazenamento em memória.
- Fixtures com `yield` entregam o cliente ao teste e depois permitem encerrá-lo.
  `ThreadPoolExecutor` no teste verifica dois cadastros concorrentes na mesma posição.
- OpenAPI é a descrição estruturada da API, disponível em `/openapi.json` e usada
  pela página `/docs`. Detalhes do protocolo ASGI ficam para estudo posterior.

Para entrevista: explicar método/caminho/corpo/resposta, validação antes do cadastro,
códigos HTTP e diferença entre memória e persistência. Esta etapa ainda não comprova
SQL, geração de planos ou integração do Gemini às rotas.

## Configure sua chave Gemini

1. Abra a [página de chaves do Google AI Studio](https://aistudio.google.com/apikey)
   e entre com sua conta Google. Revise e aceite os termos se concordar.
2. Use a chave do projeto criado pelo AI Studio ou escolha **Create API key**
   para criar uma chave em um projeto seu. Projeto, aqui, é o agrupamento de
   permissões e cotas no Google; não é esta pasta Git.
3. Confira se a conta/projeto possui acesso ao nível gratuito e ao modelo escolhido.
   Alguns projetos exigem verificação. Não é necessário habilitar cobrança para
   seguir este guia; se a interface exigir pagamento, interrompa e informe apenas
   a mensagem, sem credenciais. Consulte [chaves](https://ai.google.dev/gemini-api/docs/api-key)
   e [cotas e preços](https://ai.google.dev/gemini-api/docs/pricing).
4. Prepare um arquivo local (o comando preserva um `.env` que já exista):

   ```powershell
   if (-not (Test-Path .env)) { Copy-Item .env.example .env }
   notepad .env
   ```

5. No editor, cole sua chave depois de `GEMINI_API_KEY=` e salve. Não coloque a
   chave em `.env.example`, comandos do terminal, capturas de tela ou no chat.
   O `.env` contém texto simples: mantenha-o privado. Ele está ignorado pelo Git.
6. Execute o teste real:

   ```powershell
   .\.venv\Scripts\python.exe -m app.check_gemini
   ```

O comando envia uma solicitação fictícia de uma frase de orientação ao Google.
Só apresenta sucesso se receber texto. A frase varia. Há limite de 256 tokens
de saída, timeout de 30 segundos por requisição e nenhuma repetição automática.
Cada execução manual solicita uma nova resposta e consome a cota do projeto.

O modelo configurável é `gemini-3.5-flash-lite`, listado na documentação oficial
consultada em 28/11/2026. O acesso efetivo depende da conta; em uma nova instalação,
confirme-o pela chamada real. Se necessário, altere somente `GEMINI_MODEL` no `.env` usando
um identificador disponível para sua conta na [lista oficial](https://ai.google.dev/gemini-api/docs/models).

Variáveis `GEMINI_API_KEY` e `GEMINI_MODEL` já definidas no processo têm prioridade
sobre o arquivo. A chave é passada explicitamente ao SDK; não usamos uma
`GOOGLE_API_KEY` de outro projeto por engano.

| Resultado | Como proceder |
|---|---|
| Chave ausente; saída 2 | Preencha o `.env` local. Nenhuma chamada foi feita. |
| Acesso recusado; saída 1 | Confira chave, projeto e permissões no AI Studio. |
| Modelo indisponível; saída 1 | Confira o identificador e o acesso da conta. |
| Limite de uso; saída 1 | Confira a cota e aguarde; não habilite cobrança automaticamente. |
| Falha de conexão; saída 1 | Confira internet/dependências e tente mais tarde. |
| Resposta sem texto; saída 1 | Ainda não é sucesso; tente novamente depois. |
| Chamada concluída; saída 0 | Conexão real validada; leia a orientação retornada. |

Se uma chave vazar, revogue-a no AI Studio e gere outra. Apagar a linha de um
commit não remove a credencial do histórico.

## Entenda o caminho da chamada

- **API** é uma interface para um programa solicitar algo a outro. Nesta etapa,
  nosso Python é o cliente e o Gemini é o serviço externo.
- **Chave** identifica e autoriza o acesso ao projeto Google e à sua cota.
- **SDK** é a biblioteca oficial `google-genai`, que monta a comunicação HTTP.
- **Requisição** contém o modelo e a instrução; a **resposta** traz o texto gerado.
- **Token** é uma unidade de texto processada pelo modelo; não equivale
  necessariamente a uma palavra.
- **Ambiente virtual** separa as bibliotecas deste projeto das do Academic Hub.
- **Commit** registra uma entrega no histórico local. Publicar no GitHub é outra operação.

O arquivo `app/config.py` lê a configuração. `app/check_gemini.py` faz a chamada.
FastAPI já recebe pedidos do usuário; o Gemini continuará sendo uma API
externa consultada pelo nosso código. Orientações geradas exigem leitura crítica.

## Verificação local, sem gastar chamadas

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
git check-ignore .env .venv/ exemplo.sqlite3
git status --short
```

Os testes verificam falta de chave, prioridade da configuração, respostas vazias
e mensagens de falha sem exposição da credencial. A suíte da API verifica os
cenários descritos na etapa 2. Respostas simuladas do Gemini existem
somente nos testes. O comando manual não tem modo simulado.

## Recorte aprovado e referência original

Referência consultada somente para leitura:
[Academic Hub, revisão ee0155b](https://github.com/Gc0ssta/academic-hub-api/tree/ee0155b4c1a985f300082193b19793244131dd70).
Foram consultados README, requisitos em `docs/levantamento-inicial.md`, regras e
backlog em `docs/backlog-terminal.md`, cálculos, planejamento, progresso,
dependências de desenvolvimento e testes de planejamento. Nenhum código do
original foi copiado nesta etapa; as regras servirão de referência para funções futuras.

O MVP preservará duração original, conclusão separada, IDs estáveis, velocidade
apenas nos vídeos, atividades inteiras, capacidade diária e sequência sem saltos.
A distribuição diária ainda não está implementada no original consultado.

Simplificações aprovadas: atividades de vídeo/revisão com ordem informada pelo
usuário e disponibilidade por data, em até sete dias. Sem hierarquia de aulas
neste recorte, o usuário deverá colocar revisões depois dos vídeos na sequência;
não haverá inferência automática desses vínculos. Alternância de disciplinas,
projetos, provas, prazos, antecipação, rotina semanal e controle de minutos já
consumidos hoje ficam fora do MVP. A passagem de um dia não conclui atividades.

Arquitetura planejada: FastAPI → validação Pydantic → SQLite com SQL explícito →
planejador Python → Gemini → validação da resposta → persistência.
Tabelas: `activities`, `study_plans`, `plan_items`, com chaves estrangeiras,
consultas parametrizadas e transação para plano e itens. Em falha da IA, o plano
calculado continuará disponível, com indisponibilidade das orientações explícita.
O MVP será local, sem autenticação nem publicação aberta.

## Próximas entregas — aguardar validação entre etapas

| Etapa | Orçamento planejado | Entrega |
|---|---:|---|
| 1 — validada | 15 min | Ambiente, configuração e validação real do Gemini |
| 2 — atual | 25 min | FastAPI, modelos Pydantic e primeiras rotas |
| 3 | 30 min | SQLite: cadastrar, consultar e concluir atividades |
| 4 | 30 min | Distribuição diária e testes das regras |
| 5 | 30 min | Contexto, resposta estruturada e tratamento de falhas do Gemini |
| 6 | 25 min | Testes essenciais da API e persistência |
| 7 | 25 min | Fluxo manual completo, exemplos e revisão final |

A validação técnica da etapa 1 foi concluída com a chamada real relatada pelo
usuário em 29/11/2026. A etapa 2 foi autorizada; a etapa 3 aguardará validação da
entrega atual e autorização para avançar.
Se o orçamento apertar, reduzir acabamento e métricas opcionais, preservando
Python, FastAPI, SQL, SQLite, Gemini real e testes essenciais. O tempo de espera
pela configuração/validação será separado do tempo de implementação.

Controle atualizado em 29/11/2026: etapa 1 contabilizada em 17 minutos (15 de
preparação e 2 de registro da validação, reservas conservadoras). A etapa 2 foi
iniciada às 11:29, horário de São Paulo, e consumiu aproximadamente 7 minutos,
arredondados para cima, incluindo implementação, documentação e verificação.
Total contabilizado: **24 minutos**; saldo máximo: **156 minutos**.
Verificação desta entrega: **31 testes aprovados** (8 da etapa 1 e 23 da API),
dependências consistentes e arquivos locais sensíveis ignorados pelo Git.
Também foi iniciado e encerrado um Uvicorn temporário para verificar por HTTP
real a saúde, a página de documentação, o cadastro e a listagem. A validação
manual e a compreensão da etapa 2 pelo usuário ainda estão pendentes.

## Documentação oficial

- [SDK Google Gen AI para Python](https://github.com/googleapis/python-genai)
- [Chaves da API Gemini](https://ai.google.dev/gemini-api/docs/api-key)
- [Modelo configurado](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite)
- [Ambientes virtuais Python](https://docs.python.org/3.12/library/venv.html)
- [FastAPI: corpo das requisições](https://fastapi.tiangolo.com/tutorial/body/)
- [FastAPI: testes](https://fastapi.tiangolo.com/tutorial/testing/)
- [Pydantic: campos e restrições](https://docs.pydantic.dev/latest/concepts/fields/)
