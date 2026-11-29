# Academic Hub AI

Planejador de estudos para um estudante, em desenvolvimento. Python calcula
o cronograma; Gemini produz orientações sobre esse plano. O orçamento total
é de **180 minutos de implementação**, com validação do usuário entre entregas.

## Entrega atual: etapa 6 — revisão dos testes de integração

A API 0.5.0 cadastra atividades, atualiza progresso e gera planos de até sete dias.
Python distribui as pendências; Gemini recebe o cronograma e gera orientações
estruturadas. SQLite salva plano, itens e resultado da IA em uma transação.
Se a IA falhar, o plano é salvo com `ai.status: "unavailable"` e orientação nula.

Nenhum arquivo do Academic Hub original é importado, alterado ou necessário para
executar este projeto. A chave fica apenas na configuração local. Somente a geração
de planos com itens elegíveis tenta acessar o Gemini; cadastro e consulta são locais.
O recorte está em [Regras de negócio](docs/business-rules.md).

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

## Executar e testar a API

Com as dependências instaladas, execute na pasta do projeto:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Mantenha esse terminal aberto. Uvicorn é o servidor que recebe conexões HTTP e
encaminha os pedidos à aplicação FastAPI. `app.main:app` significa: use o objeto
`app` do módulo `app/main.py`. Para encerrar, pressione **Ctrl+C**.

Se ainda estiver executando a etapa 2, encerre o servidor e inicie com o mesmo
comando. Os dados temporários da etapa 2 não são migrados; cadastre-os novamente.
A partir da etapa 3, o banco `academic_hub.sqlite3` será criado na raiz deste
projeto, independentemente da pasta de execução. Não precisa instalar um servidor
SQLite: o módulo `sqlite3` já acompanha Python. O banco e seus arquivos auxiliares
estão ignorados pelo Git. Não apague o arquivo se quiser preservar seus dados.

Abra [a documentação interativa](http://127.0.0.1:8000/docs) no navegador. Ela é
gerada a partir das rotas e dos modelos de dados; permite fazer pedidos à API.

| Operação | Finalidade | Resposta esperada |
|---|---|---|
| `GET /health` | Verificar se nossa API responde | `200` e `{"status":"ok"}` |
| `POST /activities` | Cadastrar uma atividade pendente | `201` com a atividade criada |
| `GET /activities` | Consultar atividades por posição | `200` com uma lista, inicialmente `[]` |
| `PATCH /activities/{activity_id}` | Marcar ou desmarcar conclusão | `200` com a atividade atualizada; `404` se não existir |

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
zero e até 1440 minutos; posição inteira positiva e única, até 9223372036854775807. Os limites de texto
e duração são limites técnicos do MVP. Não aceitamos campos extras, números como
texto (`"30"`) nem booleanos no lugar de números. A velocidade será aplicada
ao planejar vídeos, nunca ao cadastrar ou alterar a duração original.

`id` identifica a atividade; `position` define sua ordem. Se cadastrar posição 2
antes da posição 1, os IDs seguirão o cadastro, mas a listagem seguirá a posição.
A ordem explícita evita empates; não há alternância automática de disciplinas.

Os códigos HTTP `200`, `201`, `404`, `409`, `422` e `503` pertencem à resposta enviada ao cliente.
Eles são diferentes dos códigos de saída `0`, `1` e `2` do comando de teste Gemini.
`/health` verifica somente esta aplicação, não disponibilidade ou autenticação do Google.

Exemplos adicionais estão em `examples/requests.http`. O servidor não deve ser
publicado abertamente: ainda é um MVP local sem autenticação.

## Conclusão e persistência — roteiro manual

1. Cadastre uma atividade pelo exemplo anterior e anote o `id` retornado.
2. Em **PATCH /activities/{activity_id}**, clique **Try it out**. Informe o ID no
   campo do caminho e use este corpo:

   ```json
   {"completed": true}
   ```

3. Execute. Espere `200`, `completed: true` e a duração original preservada.
4. Consulte **GET /activities**. A atividade continua na lista, agora concluída.
5. Encerre o servidor com **Ctrl+C**, reinicie com o mesmo comando e consulte
   novamente: a atividade, seu ID e a conclusão devem permanecer.
6. Para reabrir, envie `{"completed": false}` ao mesmo endereço. Repetir uma
   conclusão é permitido e não altera duração, ID ou posição.

`PATCH` atualiza parte do recurso. Neste MVP, somente `completed` é aceito.
Campo ausente, texto `"true"`, número `1` e campos adicionais geram `422`.
Um ID positivo inexistente gera `404`; banco indisponível durante uma operação,
`503`. A resposta não expõe caminhos internos do banco.

Concluir uma atividade não libera sua posição. O GET mostra pendentes e
concluídas; o planejador filtra as concluídas ao calcular a distribuição.
Não há verificação de pré-requisitos de aulas neste recorte. Consulte as
simplificações em [Regras de negócio](docs/business-rules.md).

## Entenda o código da etapa 3

Fluxo: navegador → Uvicorn → FastAPI → validação Pydantic → função da rota →
função de banco → SQL → SQLite → objeto de resposta → JSON.

| Arquivo | Responsabilidade |
|---|---|
| `app/database.py` | Abrir conexões, inicializar tabelas, inserir, consultar e atualizar com SQL |
| `app/schema.sql` | Definir as três tabelas, colunas, restrições e relacionamentos |
| `app/main.py` | Receber pedidos, chamar a persistência e traduzir resultados em respostas HTTP |
| `app/schemas.py` | Validar entrada, conclusão e resposta; não é o esquema físico do banco |
| `app/config.py` | Definir o caminho fixo do banco local, além da configuração Gemini existente |
| `tests/test_database.py` | Verificar restrições SQL, parâmetros, transações e chaves estrangeiras |
| `tests/test_api.py` | Verificar contratos HTTP, conclusão e persistência em bancos temporários |
| `docs/business-rules.md` | Rastrear origem, regras implementadas, planejadas e fora do MVP |
| `examples/requests.http` | Exemplos de cadastro, consulta, conclusão e reabertura |

Nenhuma biblioteca nova foi necessária: `sqlite3`, `contextlib`, `pathlib` e
`typing` fazem parte da biblioteca padrão do Python. Mantivemos SQL explícito
para tornar visíveis as operações e evitar outra camada de aprendizado agora.

**Obrigatório — compreender antes de avançar:**

- SQLite guarda o banco em um arquivo. SQL é a linguagem de comandos usada para
  criar tabelas e manipular seus registros. Uma tabela reúne linhas (registros)
  e colunas (campos), como `title` e `completed`.
- `CREATE TABLE IF NOT EXISTS` cria a estrutura apenas se ela não existir.
  `INTEGER PRIMARY KEY` define a identificação principal; SQLite atribui o ID
  quando fazemos INSERT sem fornecer essa coluna. Não calculamos mais `len + 1`.
- `INSERT` cadastra; `SELECT` consulta; `UPDATE` modifica. `ORDER BY position`
  substitui a ordenação Python anterior. `WHERE id = ?` seleciona a atividade
  específica a atualizar, evitando alterar todas as linhas.
- Consultas parametrizadas usam `?` e valores separados. Exemplo:
  `connection.execute("UPDATE activities SET completed = ? WHERE id = ?", (1, 2))`.
  Isso conclui a atividade 2. Os dados não viram comandos SQL, mesmo contendo aspas.
- `UNIQUE` impede posições duplicadas também no banco; `CHECK` protege duração e
  outros limites; `NOT NULL` exige valores presentes. Essas restrições complementam
  a validação de entrada do Pydantic.
- Uma transação confirma um conjunto de alterações quando tudo dá certo e desfaz
  o conjunto se houver erro. Nosso `with connection` controla esse comportamento.
  Há um teste que tenta gravar um plano e itens: um vínculo inválido desfaz ambos.

**Importante — conhecer propósito e funcionamento básico:**

- `connect()` é nossa função que abre uma conexão por operação, habilita chaves
  estrangeiras e fecha a conexão no `finally`, mesmo se ocorrer erro.
  `@contextmanager` permite usar essa função com `with`; `yield` entrega a conexão
  ao bloco e a execução retorna à função quando esse bloco termina.
- `initialize_database()` lê `schema.sql` e executa seus comandos na inicialização.
  Repetir a inicialização preserva os dados. É o esquema inicial, não um sistema
  de migrações para futuras alterações de colunas.
- `create_activity()` faz INSERT e recupera a linha por `cursor.lastrowid`.
  `list_activities()` faz SELECT ordenado; `update_completion()` faz UPDATE e
  devolve a linha, ou `None` se não houver o ID. `ActivityRead | None` indica essas
  duas possibilidades de retorno; `int(completed)` converte False/True em 0/1.
- `sqlite3.Row` permite ler colunas pelos nomes. `fetchone()` busca uma linha;
  `fetchall()` busca todas. `dict(row)` converte a linha em dicionário;
  `ActivityRead(**dict(row))` usa os pares como argumentos para o objeto de resposta.
- `PositionConflict` representa a posição ocupada. A rota traduz esse erro em 409.
  `database_unavailable()` traduz `sqlite3.OperationalError` em 503 sem expor detalhes.
- `ActivityUpdate` valida somente `completed` como booleano estrito.
  `PathParameter` é um apelido do `Path` do FastAPI, para não confundir com o
  `Path` de arquivos. Ele valida o ID recebido em `/activities/{activity_id}`.
- `create_app(database_path=...)` recebe um caminho alternativo nos testes.
  Testes usam `tmp_path`; não leem nem alteram `academic_hub.sqlite3` do usuário.
- `plan_items` relaciona um plano com uma atividade por suas chaves estrangeiras.
  `PRAGMA foreign_keys = ON` ativa essa verificação em cada conexão. Essas tabelas
  são utilizadas pelas rotas de planos implementadas na etapa 5.

**Complementar — aprofundar depois:**

- `lifespan`, com `@asynccontextmanager` e `async def`, é o ponto de inicialização
  usado pelo FastAPI. O trecho anterior ao `yield` cria/verifica as tabelas antes
  de receber pedidos. Apenas importar `app.main` não cria o banco local.
- O contexto `with connection` não fecha sozinho a conexão SQLite: por isso há
  `connection.close()` no `finally`. Não compartilhamos conexões entre threads.
- A chave primária composta `(plan_id, activity_id)` impede planejar a mesma
  atividade duas vezes no mesmo plano; a atividade pode aparecer em novos planos.
- SQLite usa 0/1 para conclusão; a resposta Pydantic converte para booleano JSON.
  Campos de disponibilidade e resultado da IA serão texto JSON nas tabelas; os
  vínculos entre planos e atividades permanecem relacionais.

Para entrevista: distinguir SQL de SQLite, explicar persistência, chave primária,
chave estrangeira, consulta parametrizada e transação. Uma frase defensável:
"Separei as rotas das consultas SQL e testei que o progresso permanece após
reabrir a aplicação, sem alterar a duração cadastrada."

## Etapa 4 — experimentar o cálculo do plano

Não é necessário reiniciar o servidor. Em outro terminal, na pasta do projeto:

```powershell
.\.venv\Scripts\python.exe -m examples.planner_demo
```

Esse exemplo é fictício: não usa nem altera seu banco, não chama Gemini e não
salva um plano. O resultado é JSON calculado pelo nosso Python, sem conteúdo de
IA simulado. O comando pode ser repetido e produz o mesmo resultado.

Cenário: vídeo de 30 minutos, revisão de 10 e outro vídeo de 20, nessa ordem;
velocidade 2×; disponibilidade de 20 minutos no dia 29/11 e 10 no dia 30/11.

| Data | Atividade | Minutos planejados | Sobra |
|---|---|---:|---:|
| 29/11/2026 | Vídeo 1: 30 ÷ 2 | 15 | 5 |
| 30/11/2026 | Revisão: velocidade não se aplica | 10 | 0 |

O vídeo 3 fica em `unscheduled_activity_ids: [3]`. A revisão não cabe nos cinco
minutos restantes do primeiro dia e não pode ser dividida. Ela mantém sua vez na
sequência. A soma de sobras não é uma capacidade que possamos mover entre datas.

### Arquivos e fluxo

| Arquivo | Responsabilidade nesta etapa |
|---|---|
| `app/planner.py` | Calcular duração e distribuir atividades pendentes em datas |
| `app/schemas.py` | Validar objetivo, velocidade e datas; representar itens e resultado |
| `tests/test_planner.py` | Verificar capacidade, sequência, progresso, revisão, calendário e precisão |
| `examples/planner_demo.py` | Executar um cenário fictício reproduzível |
| `docs/business-rules.md` | Relacionar regras implementadas às decisões do MVP |

Fluxo: atividades + disponibilidade validadas → filtrar concluídas → ordenar →
calcular durações → percorrer datas → reservar a próxima atividade se couber →
informar as não alocadas. Nenhum dos objetos recebidos é modificado.

### Conceitos para a revisão

**Obrigatório:**

- `build_plan(activities, request)` recebe os dados e devolve `StudyPlanPreview`.
  É uma função determinística: mesmos dados produzem o mesmo resultado, sem efeitos
  no banco ou na rede. Separá-la facilita testar regras sem depender do Gemini.
- O laço `for` percorre as datas; `while` tenta colocar a próxima atividade naquele
  dia. `next_index` indica a próxima pendência; só avança quando ela foi alocada.
- `break` encerra o `while` quando a atividade não cabe. O `for` segue para outra
  data. Não pulamos para uma atividade posterior para preencher a sobra.
- `if not activity.completed` filtra as pendências. `sorted(..., key=...)` ordena
  atividades por posição e disponibilidades por data, sem mudar os IDs.
- Gerar um novo plano usa o progresso e a disponibilidade atuais. Conclusão
  continua dependendo de PATCH; estar no cronograma não significa estar concluída.

**Importante:**

- `DayAvailability` representa uma data e seus minutos. `StudyPlanCreate` contém
  objetivo, velocidade e calendário. `PlannedItem` vincula ID a minutos reservados;
  `PlannedDay` reúne os itens e totais de uma data; `StudyPlanPreview` reúne tudo.
- `@model_validator(mode="after")` permite validar o conjunto depois dos campos:
  `validate_dates()` rejeita datas repetidas e um período maior que sete dias.
  `set(dates)` remove repetições; comparar seus tamanhos detecta duplicatas.
- `date`, de `datetime`, representa uma data. Subtrair datas permite medir a
  distância em dias; `Self` é uma anotação indicando o tipo da própria classe.
- `pending[next_index:]` seleciona da próxima atividade até o fim da lista: são
  as pendências sem espaço depois de percorrer todas as datas.
- `next_index += 1` equivale a `next_index = next_index + 1`; avança uma posição.
  `duration /= velocidade` divide o valor e o guarda novamente em `duration`.
- `StudyPlanCreate.model_validate(...)` valida um dicionário. O método
  `model_dump_json(indent=2)` transforma a saída em JSON com indentação legível.

**Complementar:**

- `Fraction`, da biblioteca padrão `fractions`, representa números como frações
  exatas. `Fraction(str(valor))` usa a escrita decimal do valor; evita que a
  aproximação binária de um float afete a comparação de capacidade.
- `ceil` e `floor`, de `math`, arredondam para cima e para baixo. `estimate_units()`
  divide apenas vídeos pela velocidade e reserva centésimos de minuto para cima.
  A capacidade diária é arredondada para baixo. A resposta volta a expressar minutos.
- Compreensões e expressões geradoras selecionam ou transformam elementos de uma
  coleção. São usadas para reunir durações, IDs e datas sem alterar as entradas.

Limites explícitos: objetivo não determina prioridades; datas passadas podem ser
usadas em simulações; disponibilidade não informada não é inventada. Não há
regras de projetos/provas, antecipação ou aproveitamento de tempo já consumido hoje.

Para entrevista: explicar por que ter minutos suficientes no total não garante
um encaixe respeitando a sequência, e por que o cronograma é calculado por Python
em vez de depender das contas de uma LLM. Os testes incluem um cenário do backlog
original e verificam que a entrada é preservada.

## Etapa 5 — gerar e consultar um plano com IA

Reinicie o servidor pelo comando já documentado e atualize `/docs`. Não apague o
banco: o esquema existente é reutilizado e as atividades permanecem.

1. Consulte **GET /activities**. É necessário ter uma atividade pendente que caiba
   na disponibilidade. Se a atividade de teste estiver concluída, use PATCH com
   `{"completed": false}` no ID correto, ou cadastre outra atividade fictícia.
2. Em **POST /study-plans**, clique **Try it out** e envie:

   ```json
   {
     "objective": "Aprender SELECT e WHERE com exemplos simples",
     "speed": 2,
     "availability": [
       {"date": "2026-11-29", "minutes": 30},
       {"date": "2026-11-30", "minutes": 20}
     ]
   }
   ```

3. Espere `201`, um `id` de plano, `days`, `unscheduled_activity_ids` e `ai`.
   `201` significa **plano salvo**, não garante sucesso da IA. Confira `ai.status`.
4. Com IA disponível, `ai.guidance.summary` contém o resumo e `tips` contém dicas
   com `activity_id` e `advice`. São orientações reais recebidas e validadas.
5. Informe o ID retornado em **GET /study-plans/{plan_id}**. O `200` devolve o
   resultado salvo, sem nova chamada ao Gemini. Plano inexistente retorna `404`.
6. Conclua uma atividade e gere outro plano: o novo exclui a concluída; o anterior
   continua igual. Cada POST cria um novo ID, mesmo com entrada repetida.

Use dados fictícios: objetivo, títulos e disciplinas das atividades planejadas
serão enviados ao Google. A chave não entra no contexto enviado ao modelo.
Sem itens planejados, não fazemos chamada externa. Não há conteúdo de IA inventado
para substituir uma resposta ausente.

### Falhas e limites da chamada

| `ai.reason` quando indisponível | Significado |
|---|---|
| `no_scheduled_activities` | Nenhuma atividade entrou no plano; nenhuma chamada feita |
| `context_limit` | Mais de 50 itens planejados ou contexto acima de 30.000 bytes; nenhuma chamada feita |
| `missing_configuration` | Chave/configuração local ausente ou ilegível; nenhuma chamada feita |
| `rate_limit` | Provedor retornou limite de uso (429) |
| `request_failed` | Falha de conexão, timeout, acesso recusado ou outra falha do SDK/provedor |
| `invalid_response` | Texto vazio, JSON inválido, campos/tipos/IDs incorretos ou resposta acima do limite |

O cronograma permanece disponível, com `guidance: null`. Corrija a causa e faça
um novo POST para uma nova tentativa. GET nunca tenta novamente. Não há repetição
automática de chamadas; timeout de 30 segundos por requisição e limite de 4096
tokens de saída. O consumo da conta é independente do orçamento de implementação.

A validação exige resumo de até 1000 caracteres e de 1 a 50 dicas de até 500
caracteres. IDs devem pertencer ao plano, sem repetições. Campos extras que tentem
alterar datas ou minutos são rejeitados; as orientações nunca são aplicadas ao
cronograma. Não é obrigatório gerar uma dica para cada item.

Validar a estrutura **não comprova a correção pedagógica do texto**. As instruções
separam o papel do sistema dos textos do usuário, mas não garantem resistência
absoluta a instruções maliciosas. Leia criticamente as orientações. O modelo não
possui ferramentas de alteração do banco e não controla o planejamento.

### Arquivos, funções e fluxo da etapa 5

Fluxo: POST → validação → atividades do SQLite → `build_plan()` →
`generate_guidance()` → validação da resposta → transação do plano/itens → JSON.
A conexão de leitura do banco é fechada antes da chamada externa. O plano reflete
as atividades lidas no início; alterações de progresso feitas durante a chamada
serão consideradas na próxima geração.

| Arquivo | Responsabilidade adicionada |
|---|---|
| `app/gemini.py` | Montar contexto limitado, chamar o SDK e validar orientações, tratando falhas |
| `app/main.py` | Coordenar POST /study-plans e GET /study-plans/{plan_id} |
| `app/schemas.py` | Definir `ActivityAdvice`, `Guidance`, `AIResult` e `StudyPlanRead` |
| `app/database.py` | Salvar plano/itens atomicamente e reconstruir a resposta persistida |
| `tests/test_gemini.py` | Verificar contexto, formato, IDs, métricas e falhas com SDK simulado |
| `tests/test_study_plans.py` | Verificar geração, recuperação, novo progresso e rollback por HTTP/SQL |
| `examples/requests.http` | Pedidos de geração e consulta reproduzíveis |

**Obrigatório — compreender antes de avançar:**

- `build_context()` seleciona somente as atividades presentes no cronograma, além
  do objetivo e dos dias. Concluídas e pendências sem espaço não enviam seus textos;
  enviamos apenas a quantidade de itens sem espaço. Não há histórico de conversa.
- `system_instruction` contém orientações fixas da aplicação. `contents` contém
  JSON com dados do usuário e do plano. Essa separação ajuda a identificar dados
  como dados, sem misturá-los às instruções fixas.
- `Guidance.model_json_schema()` descreve o formato esperado para o Google.
  `Guidance.model_validate_json()` verifica novamente a resposta no Python.
  `validate_guidance()` também verifica se os IDs pertencem ao plano e são únicos.
- `generate_guidance()` devolve `AIResult`, com `status`, motivo e orientação.
  Falha da IA não é falha do cálculo. Um erro no banco, porém, impede confirmar
  que o plano foi salvo: nessa situação não devolvemos sucesso de criação.
- `save_study_plan()` grava o cabeçalho e todos os itens na mesma transação.
  `get_study_plan()` lê o resultado histórico, sem chamar IA ou recalcular.

**Importante — conhecer propósito e funcionamento básico:**

- `json.dumps()` transforma dicionários em texto JSON; `json.loads()` faz o caminho
  inverso. `ensure_ascii=False` preserva acentos; `allow_nan=False` recusa números
  que não pertencem ao formato JSON. `encode("utf-8")` permite medir bytes.
- `perf_counter()`, de `time`, mede o tempo decorrido; a diferença é gravada em
  milissegundos. `input_tokens` e `output_tokens` vêm dos contadores do provedor.
  Sem contador, o valor é `null`, não um zero inventado. Tokens de saída registrados
  são os de candidatos retornados; não representam necessariamente todo o consumo
  faturável, que pode incluir raciocínio e outros componentes.
- `getattr(objeto, nome, None)` lê um atributo ou devolve None se ele não existir.
  `token_count()` aceita somente contadores inteiros válidos.
- `set` reúne IDs únicos. A comparação `ids_recebidos <= ids_permitidos` verifica
  se todos os IDs recebidos pertencem ao conjunto permitido.
- `executemany()` executa um INSERT parametrizado para vários itens. O JOIN na
  leitura relaciona os itens às atividades, cuja posição não é editável neste MVP.
- `availability_json` guarda as capacidades efetivas (arredondadas) por data;
  `unscheduled_ids_json` guarda os IDs sem espaço. `ai_response_json` guarda o
  envelope validado completo, incluindo motivo da indisponibilidade. A saída não
  armazena payload bruto, prompt ou chave. `created_at` é expresso em UTC, com `Z`.

**Complementar:** detalhes do JSON Schema, anotações `Literal`, latência e consumo
não precisam ser decorados. Conheça seu propósito e localize-os no código. A ordem
cronológica e os totais do plano salvo são reconstruídos pelos itens persistidos,
sem aplicar o progresso atual; os minutos permanecem os da geração original.

Para entrevista: explicar por que `201` pode coexistir com IA indisponível, por que
GET não chama o Gemini e como evitamos aceitar IDs inventados ou alterar o cronograma.

### Evidência real desta entrega

Em 29/11/2026 foi executado o fluxo pela aplicação FastAPI (TestClient), usando
atividades fictícias e um SQLite temporário, com chamada externa real ao Gemini.
Resultado: HTTP 201, `ai.status: available`, modelo `gemini-3.5-flash-lite`, plano
com vídeo de 15 minutos, 269 tokens de entrada, 107 de saída e aproximadamente
2,1 segundos na chamada/validação. O GET e a reabertura da aplicação recuperaram o
mesmo resultado. Esses números descrevem somente essa execução, não uma garantia.
O banco real do usuário foi preservado; a chave foi lida localmente pelo programa.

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

## Etapa 6 — verificar as partes trabalhando juntas

A suíte passou de **124 para 133 testes**, sem mudança no comportamento da API.
O novo `tests/test_plan_integration.py` executa as rotas, o cálculo, o tratamento
real das respostas da IA e a persistência em SQLite temporário. A configuração
é fictícia e o cliente do SDK é substituído; nenhum teste novo lê o `.env` ou
acessa o Gemini real.

Os nove cenários acrescentados verificam:

- Sucesso, tempo de resposta excedido, cota excedida, ID inventado e falta de
  chave: o cronograma permanece correto e o resultado salvo sobrevive à
  reabertura da aplicação. Consultar o histórico não chama a IA novamente.
- Plano vazio: salva sem carregar a credencial nem criar o cliente do SDK.
- Limite de 50/51 atividades: 50 permite a chamada; 51 mantém todas as atividades
  no plano, mas deixa as orientações indisponíveis com `context_limit`.
- Falha do banco depois das inserções e antes da confirmação: responde `503`,
  desfaz plano e itens e preserva as atividades. Uma nova tentativa explícita
  funciona quando a falha é removida.

**Fluxo do teste:** preparação → `TestClient.post()` → rota FastAPI → planejador
→ serviço Gemini com SDK simulado → SQLite temporário → verificações com `assert`
→ consulta do resultado salvo. `TestClient` chama a aplicação em teste; não é
necessário iniciar o Uvicorn ou usar o servidor aberto no navegador.

### O que compreender para explicar esta entrega

**Obrigatório:** `assert condição` faz o teste falhar se a condição for falsa.
Por exemplo, `assert response.status_code == 201` verifica a criação do plano.
Teste de integração verifica componentes trabalhando juntos. Simular o SDK
permite provocar falhas de forma repetível; não comprova acesso real ao Gemini.
Falha da IA permite salvar o plano; falha da gravação impede confirmar a criação.

**Importante:** `@pytest.fixture` prepara recursos que o pytest entrega ao teste
pelo nome do parâmetro. `tmp_path` fornece uma pasta temporária; a fixture `path`
escolhe ali o banco. `yield client` disponibiliza o cliente e depois permite
encerrar seu contexto. `@pytest.mark.parametrize` executa a mesma função com
diferentes entradas — cinco cenários reutilizam as mesmas verificações.

`MagicMock`, importado de `unittest.mock`, simula um objeto e registra chamadas.
`return_value` define o que a chamada devolve; `side_effect` pode provocar uma
exceção, como `TimeoutError`. `monkeypatch.setattr` substitui temporariamente um
atributo e desfaz a substituição depois do teste. Assim, a função
`gemini.generate_guidance` continua real e apenas o cliente externo é simulado.

**Complementar:** `SimpleNamespace`, importado de `types`, cria um objeto simples
com atributos, como `text` e `usage_metadata`. `json.dumps` converte um dicionário
em texto JSON, imitando a resposta do provedor. O teste de transação substitui
temporariamente `_read_study_plan` para provocar um erro antes do commit, depois
de confirmar que plano e itens foram inseridos. Isso é uma falha controlada de
teste, não uma modificação da aplicação.

Arquivos desta entrega: `tests/test_plan_integration.py` contém os cenários e
recursos de teste; `README.md` registra resultados, explicação e orçamento.
Não foram alterados os arquivos da aplicação nem o banco de uso local.

## Verificação local, sem gastar chamadas

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
git check-ignore .env .venv/ exemplo.sqlite3
git status --short
```

Os testes verificam falta de chave, prioridade da configuração, respostas vazias
e mensagens de falha sem exposição da credencial. A suíte da API verifica os
cenários descritos nas etapas 2 e 3; a suíte do planejador verifica a etapa 4. Respostas simuladas do Gemini existem
somente nos testes. O comando manual não tem modo simulado.

## Recorte aprovado e referência original

Referência consultada somente para leitura:
[Academic Hub, revisão ee0155b](https://github.com/Gc0ssta/academic-hub-api/tree/ee0155b4c1a985f300082193b19793244131dd70).
Foram consultados README, requisitos em `docs/levantamento-inicial.md`, regras e
backlog em `docs/backlog-terminal.md`, cálculos, planejamento, progresso,
dependências de desenvolvimento e testes de planejamento. Nenhum código do
original foi copiado nesta etapa; as regras servirão de referência para funções futuras.

O MVP preserva duração original, conclusão separada, IDs estáveis, velocidade
apenas nos vídeos, atividades inteiras, capacidade diária e sequência sem saltos.
A distribuição diária ainda não está implementada no original consultado.

Simplificações aprovadas: atividades de vídeo/revisão com ordem informada pelo
usuário e disponibilidade por data, em até sete dias. Sem hierarquia de aulas
neste recorte, o usuário deverá colocar revisões depois dos vídeos na sequência;
não haverá inferência automática desses vínculos. Alternância de disciplinas,
projetos, provas, prazos, antecipação, rotina semanal e controle de minutos já
consumidos hoje ficam fora do MVP. A passagem de um dia não conclui atividades.

Arquitetura implementada: FastAPI → validação Pydantic → SQLite com SQL explícito →
planejador Python → Gemini → validação da resposta → persistência.
Tabelas: `activities`, `study_plans`, `plan_items`, com chaves estrangeiras,
consultas parametrizadas e transação para plano e itens. Em falha da IA, o plano
calculado continuará disponível, com indisponibilidade das orientações explícita.
O MVP será local, sem autenticação nem publicação aberta.

## Próximas entregas — aguardar validação entre etapas

| Etapa | Orçamento planejado | Entrega |
|---|---:|---|
| 1 — validada | 15 min | Ambiente, configuração e validação real do Gemini |
| 2 — validada | 25 min | FastAPI, modelos Pydantic e primeiras rotas |
| 3 — validada | 30 min | SQLite: cadastrar, consultar e concluir atividades |
| 4 — validada | 30 min | Distribuição diária e testes das regras |
| 5 — validada | 30 min | Contexto, resposta estruturada e tratamento de falhas do Gemini |
| 6 — atual | 25 min | Testes essenciais da API e persistência |
| 7 | 25 min | Fluxo manual completo, exemplos e revisão final |

A validação técnica da etapa 1 foi concluída com a chamada real relatada pelo
usuário em 29/11/2026. Na etapa 2, o usuário confirmou manualmente saúde, cadastro,
consulta, rejeição de duração inválida e conflito de posição, e revisou os conceitos.
Na etapa 3, o usuário confirmou cadastro, conclusão e recuperação após reiniciar,
e revisou SQL, restrições e transações. Na etapa 4, confirmou o exemplo e explicou
sequência, atividades inteiras e separação entre cálculo e IA. Na etapa 5,
confirmou criação com `201` e IA disponível, consulta do histórico e
replanejamento após concluir a atividade. A etapa 6 foi autorizada e está
implementada, aguardando revisão conceitual; a etapa 7 aguarda autorização.
Se o orçamento apertar, reduzir acabamento e métricas opcionais, preservando
Python, FastAPI, SQL, SQLite, Gemini real e testes essenciais. O tempo de espera
pela configuração/validação será separado do tempo de implementação.

Controle atualizado em 29/11/2026: etapas anteriores contabilizadas em 36 minutos
(17 + 7 + 7 + 5). Etapa 5 iniciada às 19:02, horário de São Paulo, contabilizada em
10 minutos com arredondamento conservador, incluindo documentação, testes, chamada
real e commit. Etapa 6 contabilizada em mais 5 minutos, com arredondamento
conservador para revisão, testes, documentação e commit.
Total contabilizado: **51 minutos**; saldo máximo: **129 minutos**.
Mentoria e espera entre entregas são
separadas do orçamento de implementação. Prazo de preparação: final de 29/11/2026.
Como as revisões conceituais também consomem o tempo disponível até o prazo,
priorizar o fluxo principal e a defesa técnica nas próximas conversas.

Verificação atual: **133 testes aprovados**, dependências consistentes e chamada
estruturada real validada conforme registro acima. Testes automatizados usam SDK
simulado e bancos temporários. A validação manual da etapa 5 pelo usuário foi concluída.

## Documentação oficial

- [SDK Google Gen AI para Python](https://github.com/googleapis/python-genai)
- [Chaves da API Gemini](https://ai.google.dev/gemini-api/docs/api-key)
- [Modelo configurado](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite)
- [Ambientes virtuais Python](https://docs.python.org/3.12/library/venv.html)
- [FastAPI: corpo das requisições](https://fastapi.tiangolo.com/tutorial/body/)
- [FastAPI: testes](https://fastapi.tiangolo.com/tutorial/testing/)
- [Pydantic: campos e restrições](https://docs.pydantic.dev/latest/concepts/fields/)
- [SQLite na biblioteca padrão Python](https://docs.python.org/3.12/library/sqlite3.html)
- [SQLite: chaves estrangeiras](https://www.sqlite.org/foreignkeys.html)
- [FastAPI: atualizações parciais](https://fastapi.tiangolo.com/tutorial/body-updates/)
- [Gemini: saída estruturada](https://ai.google.dev/gemini-api/docs/structured-output)
