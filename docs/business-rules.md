# Regras de negócio e limites do MVP

Este documento registra o recorte aprovado do Academic Hub AI. Não é uma cópia
integral dos requisitos do Academic Hub original. Status atualizado na etapa 4.

## Origem e escopo da consulta

Referência somente para leitura: [Academic Hub, revisão ee0155b](https://github.com/Gc0ssta/academic-hub-api/tree/ee0155b4c1a985f300082193b19793244131dd70).
Foram consultados README, `docs/levantamento-inicial.md`,
`docs/backlog-terminal.md`, `calculos.py`, `planejamento.py`, `progresso.py`,
`requirements-dev.txt` e testes de planejamento. Essa referência é uma revisão
específica; não afirmamos ter incorporado todos os arquivos ou futuras mudanças.
O original não é importado nem modificado pelo novo projeto.

A proposta aprovada limita o MVP a um estudante, vídeos/revisões, ordem explícita
e até sete dias por geração. Python calculará o plano; Gemini orientará o estudo
sem controlar datas, duração ou capacidade.

## Regras e evidência de implementação

| Regra | Aplicação no MVP | Estado / localização |
|---|---|---|
| Duração distinta da conclusão | Concluir não zera nem apaga a duração | Implementado: `ActivityUpdate`, SQL `UPDATE`, testes de API |
| Identificação estável | SQLite atribui IDs, preservados entre reinícios | Implementado: `activities.id`, teste de reabertura |
| Ordem explícita | `position` positiva e única, listagem em ordem crescente | Implementado: validação, `UNIQUE`, `ORDER BY` |
| Progresso informado | Cadastro começa pendente; só PATCH altera conclusão | Implementado: `completed` padrão 0, PATCH booleano |
| Somente pendentes no plano | GET continua exibindo todas; planejador filtra concluídas | Implementado: `build_plan`, testes |
| Velocidade só em vídeos | Duração do vídeo ÷ velocidade; revisão mantém duração | Implementado: `planner.py`, testes |
| Atividades inteiras e capacidade diária | Não dividir nem ultrapassar os minutos disponíveis | Implementado: `planner.py`, testes |
| Sequência sem saltos | Se a próxima não couber, procurar data posterior sem encaixar uma seguinte antes dela | Implementado: `planner.py`, testes |
| Atividades sem espaço | Informar as não alocadas, mantendo a sequência | Implementado: `planner.py`, testes |
| Replanejamento | Gerar novo plano a partir do progresso e disponibilidade atuais | Recálculo implementado na etapa 4; integração HTTP/persistência na etapa 5 |
| IA não altera o cronograma | Validar formato e IDs da resposta; falha mantém o plano Python | Planejado: etapa 5; teste real isolado já validado na etapa 1 |

## Decisões do cadastro e progresso

- `POST /activities` aceita título, disciplina, tipo, duração e posição. ID e
  conclusão inicial são responsabilidade da aplicação/banco, não do cliente.
- `PATCH /activities/{id}` aceita somente `completed`, obrigatoriamente booleano.
  `true` conclui e `false` reabre. Repetir o mesmo valor mantém o mesmo estado.
- A posição continua reservada mesmo após concluir uma atividade. Não existe
  exclusão nem renumeração automática neste MVP.
- O cadastro posterior pode ocupar uma posição livre anterior às existentes.
  A sequência de estudo é definida pela posição, não pelo ID ou instante de cadastro.
- A conclusão é um registro do que o usuário informa ter feito. Neste recorte,
  PATCH não exige a conclusão de posições anteriores. A sequência obrigatória
  é aplicada ao cálculo do planejamento. Não há vínculo aula–microaulas para verificar
  pré-requisitos de uma revisão; o usuário organiza vídeos e revisão pela posição.
  Isso é uma simplificação explícita em relação ao produto original.

## Validações técnicas

Não são regras acadêmicas universais: título de 1–120 caracteres, disciplina de
1–80, duração maior que zero e até 1440 minutos, posição no intervalo de inteiro
positivo do SQLite (até 9223372036854775807). Espaços externos são removidos.
Campos extras, booleanos como números e textos como `"30"` são recusados.

Entradas inválidas retornam 422; posição ocupada, 409; atividade inexistente no
PATCH, 404; banco indisponível durante a operação, 503. Nenhum desses erros deve
ser apresentado como cadastro ou atualização bem-sucedida.

## Fora do recorte aprovado

Alternância automática de disciplinas, hierarquia de aulas e dependências entre
revisões/vídeos, projetos, provas, prazos de entrega, antecipação, rotina semanal,
controle de tempo já consumido hoje, autenticação, interface própria e publicação
aberta. A passagem do tempo não conclui atividades.

As tabelas `study_plans` e `plan_items` já existem para a arquitetura aprovada,
mas não há rotas de geração/consulta de planos nesta entrega. Chaves estrangeiras
e transações são testadas. A entrada do cálculo é validada na etapa 4; a validação
das orientações da IA e a gravação pela API virão com as rotas da etapa 5.

## Distribuição diária — etapa 4

- A entrada contém objetivo (1–500 caracteres), velocidade positiva e finita e
  de uma a sete datas únicas. A diferença entre a primeira e a última data não
  pode superar seis dias, limitando o período a sete dias corridos, inclusive.
- Cada data recebe de 0 a 1440 minutos. Datas não informadas não recebem atividades.
  A entrada pode estar fora de ordem: a distribuição ordena por data e por posição.
- Datas passadas são aceitas para simulações reproduzíveis; nesta etapa não há
  inferência de "hoje" nem desconto de tempo já consumido. A disponibilidade é a
  informada para cada novo cálculo, conforme o recorte aprovado.
- Filtrar concluídas preserva os IDs, durações e posições originais. Gerar o plano
  não registra conclusão nem altera a lista recebida.
- Para vídeos, dividir duração original por velocidade; para revisões, manter
  duração. Reservar cada atividade inteira no primeiro dia elegível em que couber.
- Se não couber, passar ao próximo dia sem testar uma atividade posterior para
  preencher a sobra. Se não houver data em que caiba, essa atividade e todas as
  posteriores ficam sem alocação. A disponibilidade não utilizada não é transferida.
- Precisão técnica: reservar centésimos de minuto, arredondando cada duração para
  cima e cada disponibilidade para baixo. Exemplo: 10 minutos em 3× reservam 3,34;
  disponibilidade 3,339 é considerada como 3,33. `available_minutes` na resposta
  representa essa capacidade efetiva. Os valores originais não são alterados.
- Cálculos internos usam frações exatas e unidades inteiras para evitar exceder
  capacidade por erro de ponto flutuante. As respostas expressam minutos numéricos.
- O resultado contém todas as datas informadas, seus itens, minutos planejados,
  sobra e IDs sem espaço. O objetivo é transportado como contexto para a futura IA;
  ele não reordena atividades nem muda as regras do cálculo.

`build_plan()` é uma função independente de HTTP, banco e Gemini. O exemplo
`python -m examples.planner_demo` usa dados fictícios, não grava planos e não lê
atividades reais. A rota de geração e o salvamento do resultado vêm na etapa 5.
