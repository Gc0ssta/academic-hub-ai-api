# Relatório final — Academic Hub AI

Entrega do MVP em 29/11/2026; status atualizado em 30/11/2026. MVP local concluído,
testado e documentado, com rodada essencial de revisão conceitual realizada.
Código publicado em [Gc0ssta/academic-hub-ai-api](https://github.com/Gc0ssta/academic-hub-ai-api),
com remoto `origin` configurado. O serviço continua sem hospedagem pública.
Este relatório não afirma aprovação em processo
seletivo nem domínio independente de todos os conceitos pelo autor.

## Funcionalidades e arquitetura final

Cadastro e consulta de vídeos/revisões, conclusão e reabertura, planejamento de
pendências por data e capacidade, orientações reais do Gemini, persistência e
consulta histórica, replanejamento sem modificar planos anteriores.

Fluxo de criação: HTTP → FastAPI/Pydantic → consultar atividades no SQLite →
calcular com `build_plan` → tentar obter orientações com `generate_guidance` →
validar formato e referências → salvar plano/itens em transação → responder JSON.
GET do histórico apenas lê o SQLite. Cadastro e conclusão não precisam do Gemini.

As tabelas são `activities` (cadastro/progresso), `study_plans` (dados gerais,
capacidades e resultado da IA) e `plan_items` (atividade, data e minutos de cada
plano). Chaves estrangeiras protegem vínculos; `UNIQUE` protege posições;
consultas parametrizadas separam comandos SQL de valores recebidos.

O cálculo usa ordem explícita, atividades inteiras, somente pendentes, velocidade
apenas em vídeos e arredondamento conservador em centésimos de minuto. Se a próxima
atividade não couber, não se tenta uma posterior naquele espaço. O modelo fornece
texto e referências, sem ferramenta para alterar cronograma ou banco.

Tecnologias validadas neste ambiente: Python 3.12.0, FastAPI 0.165.0, Pydantic
2.14.4, Uvicorn 0.55.0, módulo padrão `sqlite3` com SQL explícito,
google-genai 3.6.1, python-dotenv 1.2.4, pytest 9.2.0 e HTTPX 0.29.0 para testes.
Dependências diretas estão fixadas nos arquivos `requirements`; dependências
transitivas não têm arquivo de lock, portanto não há garantia de reprodução
binária idêntica em instalações futuras.

## Evidências e resultados

| Verificação | Resultado e alcance |
|---|---|
| Suíte automatizada, etapa 6 | **133 aprovados em 3,88 s** neste ambiente; regras, API, SQLite e falhas simuladas |
| Consistência de dependências | `pip check`: nenhuma dependência incompatível detectada |
| Integração externa, etapa 5 | Chamada real via aplicação: `201`, `ai.status=available`, modelo `gemini-3.5-flash-lite`, vídeo planejado de 15 minutos |
| Métricas dessa chamada | 269 tokens de entrada, 107 tokens de candidatos de saída, cerca de 2,1 s; amostra única, não benchmark ou custo total |
| Validação do usuário | Swagger: criação com IA disponível, consulta histórica, conclusão e novo plano; persistência após reinício validada nas etapas anteriores |
| Revisão final, etapa 7 | Uvicorn em processo/porta isolados, HTTP real: `/docs`, OpenAPI, cadastro `201`, conflito `409`, duração inválida `422`, plano sem chave, histórico, PATCH, replanejamento e reinício de processo aprovados |
| Dados da revisão final | SQLite temporário; `.env` local não lido; nenhuma chamada externa; servidor/banco do usuário preservados |
| Revisão Git | 45 blobs do histórico anterior à entrega documental final: nenhum padrão reconhecível de chave Google ou chave privada; nenhum `.env` privado, banco ou `.venv` versionado |

Os testes usam objetos simulados no lugar do SDK, sem uma chave verdadeira.
Comprovam os cenários verificados da lógica local; não comprovam disponibilidade
atual do Google. A chamada real é evidência separada daquele momento.
Não medimos percentual de cobertura, carga, qualidade pedagógica sistemática ou
resistência completa a ataques. A busca por padrões de segredos não é auditoria
exaustiva. Nenhum segredo foi exibido durante a revisão.

Não houve mudança no código executável na etapa 7; preservou-se o resultado da
suíte da etapa 6 e acrescentou-se a verificação de inicialização/HTTP/reinício.

## Limitações conhecidas

- Uso individual/local, sem autenticação, autorização, paginação ou controle de
  frequência de pedidos. Não expor o servidor publicamente neste estado.
- Sem exclusão, edição de posição/duração ou migrações do esquema; histórico
  pressupõe posições imutáveis pelas operações suportadas.
- Sem aulas hierárquicas, dependências entre vídeos/revisões, projetos, provas,
  rotina semanal, alternância automática ou tempo já consumido no dia.
- Disponibilidade explícita de até sete dias; datas passadas aceitas para
  simulação. O objetivo não muda prioridades do cálculo.
- O progresso é lido no início da geração. Uma alteração simultânea só entra em
  um novo plano; gerar plano não conclui atividades automaticamente.
- Sem itens, acima de 50 itens ou contexto acima de 30.000 bytes, não se chama
  Gemini. Orientações ausentes não são substituídas por texto inventado.
- Validação de JSON, limites e IDs não prova que o texto é correto. Resumo/dicas
  podem conter afirmações inadequadas mesmo com referências válidas.
- A chamada externa ocorre antes da gravação do plano. Se o banco falhar depois,
  pode haver consumo no provedor sem plano salvo. Novo POST pode gerar nova chamada;
  não há deduplicação automática de pedidos ou processamento em segundo plano.
- Sem hospedagem, CI remoto, testes de carga, recuperação automática de banco
  corrompido ou comprovação de prontidão para produção.

## Arquivos da entrega final

| Arquivo | Responsabilidade |
|---|---|
| `README.md` | Apresentação, instalação, configuração, rotas e demonstração |
| `docs/learning-guide.md` | Explicações técnicas preservadas da mentoria, por prioridade |
| `docs/final-report.md` | Este balanço, evidências e roteiro de preparação |
| `docs/business-rules.md` | Regras implementadas, simplificações e referência original |
| `examples/requests.http` | Pedidos HTTP para demonstração manual |

Não foram adicionadas funções, classes, imports ou bibliotecas na etapa 7.
Markdown organiza os documentos; o diagrama Mermaid no README representa o fluxo
da geração. A revisão final reorganizou documentação e verificou o sistema existente.

## Revisão técnica por prioridade

### Obrigatório — explicar antes da apresentação

- **Fluxo HTTP e códigos:** `POST /study-plans` pede criação, `GET` consulta.
  `201` confirma plano salvo; Gemini indisponível pode coexistir com `201`.
  Erro operacional do banco retorna `503`; validação inválida retorna `422`.
- **Modelos:** `ActivityCreate` define a entrada; `ActivityRead` inclui ID e
  conclusão. `BaseModel` vem do Pydantic; `Field(gt=0)` impõe limite. Anotação
  Python sozinha não substitui a validação de dados na entrada HTTP.
- **Cálculo:** localizar `build_plan`, explicar `for`, `while`, `break`, filtro
  de pendências e avanço de `next_index` somente quando a atividade cabe.
- **SQL e transação:** explicar `SELECT`, `INSERT`, `UPDATE ... WHERE id = ?`,
  os parâmetros e por que plano/itens devem ser confirmados ou desfeitos juntos.
- **IA e credencial:** `.env` local versus `.env.example`, configuração versus
  autenticação real, resposta validada versus texto verdadeiro, IDs permitidos.
- **Testes:** `assert`, resultado simulado, banco temporário e diferença entre
  testar lógica e validar acesso ao provedor.

### Importante — reconhecer e explicar o propósito

- `create_app` monta a aplicação; decoradores `@application.get/post/patch`
  associam método/caminho a funções. `TestClient` chama essa aplicação em teste.
- `load_settings`: `os.environ.get` consulta uma variável do processo;
  `values.get` consulta o dicionário lido do arquivo. O segundo argumento de
  `.get(chave, padrão)` é usado se a chave não existir.
- `Settings` é uma `dataclass`; `field(repr=False)` omite a chave da representação
  textual do objeto, sem criptografá-la. `frozen=True` impede atribuição comum
  de novos valores aos seus campos depois da criação.
- `model_dump()` transforma modelo em dicionário; `**dados` distribui pares como
  argumentos. `json.dumps/loads` convertem entre dados Python e texto JSON.
- `with`, `yield`, `finally` e gerenciadores de contexto coordenam recursos.
  O contexto da conexão controla transação; `close()` fecha a conexão.
- `build_context`, `validate_guidance` e `generate_guidance` delimitam envio,
  validação e tratamento de falhas. Conjuntos (`set`) verificam IDs e duplicatas.
- Fixtures preparam recursos; `MagicMock` simula chamadas; `side_effect` provoca
  falhas; `assert_called_once` verifica quantidade de chamadas.

### Complementar — aprofundar depois

`Fraction`, `ceil/floor`, JSON Schema, `Literal`/`Self`, `asynccontextmanager`,
detalhes internos do SDK, tokens e latência. Depois do MVP: autenticação,
migrações, CI, implantação, limites de uso e avaliação do texto gerado.
Não é necessário decorar cada import: localize sua origem, finalidade e exemplo
no [guia de estudo](learning-guide.md).

## Perguntas de entrevista e critérios de uma boa resposta

1. **Por que o Python planeja e o Gemini orienta?** Regras determinísticas e
   testáveis; a IA acrescenta texto, sem autoridade para mudar o cálculo.
2. **O que acontece se uma revisão não cabe hoje?** Ela espera a próxima data
   elegível e impede que uma atividade posterior seja encaixada antes dela.
3. **O que distingue ID e posição?** ID identifica; posição ordena. Conclusão
   não muda duração, identidade ou posição.
4. **Por que validar na API e no banco?** Pydantic valida pedidos; restrições SQL
   também protegem gravações diretas e conflitos concorrentes.
5. **Por que `201` pode vir com IA indisponível?** O plano local foi criado e
   salvo; orientações são um resultado adicional com estado próprio.
6. **E se só um item do plano não puder ser salvo?** A transação desfaz o conjunto;
   não confirmar criação de um plano parcialmente persistido.
7. **Como tratar um ID inventado pelo modelo?** Validar contra IDs do plano,
   rejeitar orientações e preservar o cronograma calculado.
8. **Por que GET não chama o Gemini?** Consulta recupera o resultado histórico;
   preserva conteúdo e evita novas chamadas durante leitura.
9. **O que os testes não provam?** Disponibilidade real, qualidade de todo texto,
   segurança absoluta ou capacidade de atender carga de produção.
10. **O que você melhoraria primeiro?** Depende do próximo uso: para hospedagem,
    proteger acesso e consumo; para evolução do banco, migrações. Justificar o
    problema antes de adicionar tecnologia.

## Competências demonstradas para o currículo

O repositório apresenta evidência de uso de Python modular, API REST com FastAPI,
validação Pydantic, SQL/SQLite, restrições e transações, consumo de API externa,
validação de resposta de LLM, tratamento de falhas, testes com pytest, Git e
documentação. A defesa oral deve mostrar o que o autor consegue explicar e
modificar; o código sozinho não comprova domínio autônomo.

Descrição possível, após revisar os conceitos:

> Desenvolvi, com assistência de IA e revisão guiada, uma API de planejamento de
> estudos em Python/FastAPI, com persistência SQL/SQLite, integração real com
> Gemini e 133 testes automatizados. Separei regras determinísticas das
> orientações da IA e tratei falhas preservando o plano local.

Não declarar experiência de produção, implantação em nuvem, treinamento de
modelos, domínio avançado de IA ou trabalho em equipe com base somente neste MVP.
O projeto fornece material técnico para a seleção Tech.AI; não foi realizada
nesta entrega uma análise dos critérios oficiais do programa.

## Orçamento, entregas e publicação

| Etapa | Tempo contabilizado | Estado |
|---|---:|---|
| 1 — ambiente e Gemini real | 17 min | Validada |
| 2 — API e validação | 7 min | Validada |
| 3 — SQLite e progresso | 7 min | Validada |
| 4 — planejador | 5 min | Validada |
| 5 — planos, Gemini e histórico | 10 min | Validada |
| 6 — testes integrados | 5 min | Validada, incluindo revisão conceitual |
| 7 — revisão final e documentação | 10 min | Implementada; rodada essencial de revisão conceitual realizada |
| Atualização documental após publicação | 5 min | Status, referências e descrições revisados |
| **Total / limite** | **66 / 180 min** | **114 min restantes** |

Contagem conservadora de implementação, incluindo verificações e commits;
mentoria e espera do usuário foram separadas. Não é uma medição automática de
todo o tempo de conversa. Etapa 7 iniciada às 20:38 de 29/11/2026, horário de São
Paulo. O prazo original de preparação era o fim desse dia. A revisão documental
de 30/11 foi contabilizada separadamente, com arredondamento conservador.
O próximo foco é praticar a demonstração e revisar os conceitos identificados
na conversa: commit/rollback, validação estrutural versus qualidade do texto da
IA, SQL via `sqlite3` e disponibilidade em minutos por data.

Commits anteriores: `290c292` (ambiente), `de6236e` (validação real), `cf4d3cf`
(API), `f9ebdbb` (SQLite), `4427588` (planejador), `f068939` (planos/Gemini),
`9fb3504` (integração) e `2b754ba` (documentação final do MVP).

O usuário publicou o repositório independente. Em 30/11/2026, a consulta ao
remoto confirmou `2b754ba` na branch `main`; o endereço de `origin` é
`https://github.com/Gc0ssta/academic-hub-ai-api.git`. O Academic Hub original
permanece separado. Publicação do código não equivale a hospedagem da API.
`.env` e banco local não fazem parte dos arquivos versionados.

As correções documentais posteriores são registradas em novo commit local;
o usuário realiza o envio com `git push`. Uma licença de distribuição ainda não
foi escolhida; não há concessão explícita de licença de código aberto neste projeto.
