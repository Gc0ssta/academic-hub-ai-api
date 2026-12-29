# Arquitetura

[Visão geral e instalação](../README.md) · [Regras de negócio](business-rules.md) ·
[Testes](testing.md) · [Decisões de arquitetura](decisions/README.md)

## Componentes e tecnologias

A aplicação é uma API FastAPI com módulos separados para validação, cálculo,
persistência e acesso ao Gemini. O planejador não depende de HTTP, banco ou rede.

| Arquivo | Responsabilidade |
|---|---|
| `app/main.py` | Fábrica `create_app`, inicialização, rotas e tratamento de erros HTTP |
| `app/schemas.py` | Modelos Pydantic de entrada, cálculo e resposta |
| `app/availability.py` | Cálculo local dos minutos por data a partir da rotina semanal e das exceções |
| `app/availability_api.py` | Rotas de configuração e de consulta por período |
| `app/planner.py` | Distribuição determinística de atividades por data |
| `app/database.py` | Conexões, consultas parametrizadas e transações SQLite |
| `app/schema.sql` | Tabelas, restrições e relacionamentos |
| `app/gemini.py` | Contexto, chamada ao SDK, validação das orientações e falhas |
| `app/config.py` | Configuração Gemini e caminho do banco |
| `app/check_gemini.py` | Verificação manual da integração externa |

Uvicorn recebe as conexões HTTP. Pydantic valida campos e restrições; o acesso ao
banco usa o módulo padrão `sqlite3`, sem ORM. O SDK `google-genai` realiza as
chamadas ao provedor e `python-dotenv` lê a configuração local.

As versões diretas estão fixadas em [requirements.txt](../requirements.txt) e
[requirements-dev.txt](../requirements-dev.txt). Não há lock completo de
dependências transitivas. O ambiente validado usa Python 3.12.0.

## Fluxo de geração

```mermaid
flowchart TD
    A[POST /study-plans] --> B[Validação Pydantic]
    B --> C[Consultar atividades no SQLite]
    C --> D[Calcular cronograma em Python]
    D --> E{Contexto elegível e configuração disponível?}
    E -->|Sim| F[Solicitar orientações ao Gemini]
    E -->|Não| G[Registrar indisponibilidade da IA]
    F --> H[Validar resposta ou registrar falha]
    H --> I[Salvar plano e itens em uma transação]
    G --> I
    I --> J[Responder com plano e estado da IA]
```

1. `StudyPlanCreate` valida objetivo, velocidade e disponibilidade.
2. A aplicação consulta as atividades e fecha a conexão de leitura antes da
   chamada externa.
3. `build_plan` filtra concluídas, ordena pendências e datas e distribui os itens.
4. `generate_guidance` monta o contexto, verifica limites e tenta obter orientações.
5. `validate_guidance` confere formato, tamanho e referências recebidas.
6. `save_study_plan` grava o resultado completo e devolve `StudyPlanRead`.

`GET /study-plans/{plan_id}` apenas recupera o resultado persistido. Cadastro,
listagem e conclusão de atividades não dependem do Gemini. Cada POST de plano
cria um novo registro; não há deduplicação automática de pedidos repetidos.

## Planejador determinístico

No [exemplo local](../examples/planner_demo.py), `gerar_disponibilidades_periodo`
converte a rotina de segunda (0) a domingo (6) em uma lista de `DayAvailability`.
O intervalo inclui as datas inicial e final. Uma exceção substitui os minutos
apenas na data indicada, inclusive quando vale zero. A rotina fica intacta.
O cálculo pode abranger várias semanas. A rota `GET /availability` lê a
rotina persistida e os ajustes do intervalo na mesma transação de leitura.
Ela chama a mesma função do exemplo e devolve até 366 datas por consulta.
A rota `POST /study-plans` continua recebendo até sete dias corridos por plano
no campo `availability`. O cadastro da rotina é independente dessa rota.

`build_plan` recebe modelos validados e não modifica seus argumentos. A mesma
entrada produz o mesmo cronograma. `estimate_units` calcula a duração efetiva:
divide somente vídeos pela velocidade e reserva centésimos de minuto para cima.
A disponibilidade diária é arredondada para baixo.

Os cálculos usam `Fraction` e unidades inteiras para evitar ultrapassar a
capacidade por aproximações de ponto flutuante. Uma atividade que não cabe
mantém sua vez na sequência; a busca continua na próxima data. Regras e exemplos
de arredondamento estão em [Regras de negócio](business-rules.md).

Essa separação permite testar as restrições sem depender de respostas variáveis
do LLM. O Gemini acrescenta texto sobre o resultado e não decide a distribuição.

## Persistência

SQLite mantém o banco em `academic_hub.sqlite3`, na raiz do projeto. O esquema é
inicializado no ciclo de vida da aplicação; importar `app.main` não cria o banco.
`create_app(database_path=...)` permite usar outro arquivo nos testes.

| Tabela | Conteúdo |
|---|---|
| `activities` | Dados das atividades, posição única e conclusão |
| `study_plans` | Objetivo, velocidade, capacidades, IDs sem espaço, resultado da IA e métricas |
| `plan_items` | Relação entre plano, atividade, data e minutos reservados |
| `weekly_availability` | Uma linha por dia da semana, com segunda-feira igual a 0 |
| `availability_exceptions` | Ajuste único por data no formato AAAA-MM-DD |

Ao iniciar sobre uma base 0.5.0, o SQLite cria as duas tabelas de disponibilidade
sem substituir as três anteriores. Uma semana ainda não configurada não tem
valores presumidos. O Pydantic exige os sete dias distintos. A aplicação usa
`executemany` em uma transação para inserir ou atualizar as sete linhas.
Uma falha no último dia também desfaz a alteração dos seis primeiros.
Cada ajuste por data usa `ON CONFLICT` para substituir apenas os minutos
daquela data. Remover um ajuste expõe novamente a rotina vigente.

Cada operação abre sua própria conexão, ativa `PRAGMA foreign_keys = ON` e a
fecha ao terminar. O contexto da conexão confirma a transação em sucesso ou
faz rollback em caso de exceção. Plano e itens são gravados juntos.

SQL parametrizado separa valores recebidos de comandos. `UNIQUE`, `CHECK`,
`NOT NULL` e chaves estrangeiras protegem os registros também em gravações
diretas no banco. A chave composta de `plan_items` impede repetir uma atividade
no mesmo plano.

Capacidades efetivas, IDs sem espaço e resultado validado da IA são armazenados
como JSON; os vínculos entre planos e atividades são relacionais. A data de
criação é devolvida em UTC, com sufixo `Z`. O progresso posterior não recalcula
o histórico. Sua ordenação depende de posições que não são editáveis pela API.

SQLite e SQL explícito reduzem dependências operacionais e tornam as consultas
inspecionáveis. `CREATE TABLE IF NOT EXISTS` preserva o esquema existente, mas
não substitui um sistema de migrações para futuras alterações de colunas.

## Integração com Gemini

`build_context` envia objetivo, velocidade, cronograma, quantidade de itens sem
espaço e ID/título/disciplina/tipo das atividades planejadas. Não envia os textos
de atividades concluídas ou não alocadas. Instruções fixas ficam separadas dos
dados do usuário.

O SDK recebe um JSON Schema de `Guidance`. A aplicação valida novamente a resposta
com Pydantic e exige IDs pertencentes ao plano, sem repetições. Campos extras são
rejeitados. Não é obrigatório obter uma dica para cada atividade.

| Limite | Valor configurado |
|---|---|
| Atividades no contexto | Até 50 |
| Contexto serializado em UTF-8 | Até 30.000 bytes |
| Resposta textual em UTF-8 | Até 32.000 bytes |
| Resumo | 1–1000 caracteres |
| Dicas | 1–50, com 1–500 caracteres cada |
| Requisição ao provedor | Uma tentativa, timeout de 30 segundos |
| Saída solicitada | Até 4096 tokens |

Os limites de contexto dispensam a chamada externa sem truncar o cronograma
persistido. A ausência de orientação não é substituída por texto simulado.

### Falhas e respostas

| `ai.reason` | Significado |
|---|---|
| `no_scheduled_activities` | Plano sem itens; nenhuma chamada |
| `context_limit` | Quantidade de itens ou contexto excede o limite; nenhuma chamada |
| `missing_configuration` | Configuração ausente ou ilegível; nenhuma chamada |
| `rate_limit` | Provedor devolveu limite de uso, HTTP 429 |
| `request_failed` | Falha de rede, timeout, acesso recusado ou outra exceção na interação |
| `invalid_response` | Resposta vazia, imprópria, fora do formato ou com IDs inválidos |

Nessas situações, `ai.status` fica `unavailable` e `guidance` fica nulo. Se a
gravação funcionar, a API retorna `201`. Erros operacionais do banco durante a
operação retornam `503`; não há confirmação de criação sem persistência.
GET não tenta novamente: outra tentativa exige um novo POST.

### Métricas

O resultado guarda modelo, `latency_ms`, `input_tokens` e `output_tokens` quando
disponíveis. A latência usa `perf_counter` e abrange a interação e o processamento
no serviço Gemini, não o tempo completo da rota ou da gravação no banco.
Contadores ausentes permanecem nulos. Os tokens de saída registrados são os de
candidatos retornados; podem não representar todo o consumo faturável.

## Segurança e limites operacionais

- `.env` mantém a configuração local; variáveis do processo têm prioridade.
  A chave é omitida da representação de `Settings` com `repr=False`, sem criptografia.
- A chave autentica a chamada ao provedor, mas não entra no contexto do modelo.
  O serviço rejeita resposta textual que contenha literalmente a chave configurada.
- Mensagens do provedor não são expostas diretamente. O tratamento de validação
  HTTP omite os valores de entrada da resposta de erro.
- Objetivo e dados das atividades planejadas saem da máquina na chamada ao Google.
  Não há persistência do prompt ou da resposta bruta do provedor na aplicação.
- JSON e IDs válidos não garantem a correção pedagógica do texto. A separação de
  instruções e dados não comprova resistência completa a prompt injection.
- A IA não possui ferramenta para alterar banco ou cronograma.
- A chamada externa precede a gravação: uma falha do banco pode ocorrer depois
  de consumir a API. Um novo pedido pode gerar outro consumo.
- A geração reflete as atividades lidas no início. Alterações simultâneas de
  progresso entram em uma nova geração, não no plano já calculado.
- Não há autenticação, isolamento por usuário, controle de frequência, fila de
  tarefas ou observabilidade completa. O tratamento amplo de exceções do SDK
  evita expor detalhes, mas limita o diagnóstico de falhas.
- Não há validação de capacidade em produção, recuperação automatizada de banco
  corrompido ou garantia de compatibilidade com alterações manuais de dados.

## Referências

- [FastAPI](https://fastapi.tiangolo.com/tutorial/)
- [Pydantic: campos e validação](https://docs.pydantic.dev/latest/concepts/fields/)
- [SQLite no Python](https://docs.python.org/3.12/library/sqlite3.html)
- [SQLite: chaves estrangeiras](https://www.sqlite.org/foreignkeys.html)
- [SDK Google Gen AI](https://github.com/googleapis/python-genai)
- [Gemini: saída estruturada](https://ai.google.dev/gemini-api/docs/structured-output)
