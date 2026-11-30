# Guia de estudo do Academic Hub AI

Explicações das etapas 3 a 6, preservadas da mentoria e revisadas em 30/11/2026.
Os títulos por etapa registram a sequência de aprendizado, não trabalho pendente.
Para instalação e uso,
consulte o [README](../README.md); para revisão de entrevista, o
[relatório final](final-report.md). Os nomes de arquivos são relativos à raiz
do repositório, e os comandos devem ser executados nessa raiz.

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
| `docs/business-rules.md` | Rastrear origem, regras implementadas e limites do MVP |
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
  Campos de disponibilidade e resultado da IA são texto JSON nas tabelas; os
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


## Entenda o caminho da chamada

- **API** é uma interface para um programa solicitar algo a outro. Na integração Gemini,
  nosso Python é o cliente e o Gemini é o serviço externo.
- **Chave** identifica e autoriza o acesso ao projeto Google e à sua cota.
- **SDK** é a biblioteca oficial `google-genai`, que monta a comunicação HTTP.
- **Requisição** contém o modelo e a instrução; a **resposta** traz o texto gerado.
- **Token** é uma unidade de texto processada pelo modelo; não equivale
  necessariamente a uma palavra.
- **Ambiente virtual** separa as bibliotecas deste projeto das do Academic Hub.
- **Commit** registra uma entrega no histórico local. Publicar no GitHub é outra operação.

O arquivo `app/config.py` lê a configuração. `app/check_gemini.py` faz a chamada.
FastAPI recebe pedidos do usuário; o Gemini é uma API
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

Arquivos da etapa 6: `tests/test_plan_integration.py` contém os cenários e recursos
de teste. As explicações estão neste guia; os resultados e o orçamento, no
[relatório final](final-report.md). Naquela etapa não foram alterados os arquivos
da aplicação nem o banco de uso local.
