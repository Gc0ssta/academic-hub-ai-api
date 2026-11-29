# Regras de negócio e limites do MVP

Este documento registra o recorte aprovado do Academic Hub AI. Não é uma cópia
integral dos requisitos do Academic Hub original. Status atualizado na etapa 3.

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
| Somente pendentes no plano | GET continua exibindo todas; planejador filtrará concluídas | Planejado: etapa 4 |
| Velocidade só em vídeos | Duração do vídeo ÷ velocidade; revisão mantém duração | Planejado: etapa 4 |
| Atividades inteiras e capacidade diária | Não dividir nem ultrapassar os minutos disponíveis | Planejado: etapa 4 |
| Sequência sem saltos | Se a próxima não couber, procurar data posterior sem encaixar uma seguinte antes dela | Planejado: etapa 4 |
| Atividades sem espaço | Informar as não alocadas, mantendo a sequência | Planejado: etapa 4 |
| Replanejamento | Gerar novo plano a partir do progresso e disponibilidade atuais | Planejado: etapas 4 e 5 |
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
  será aplicada ao planejamento. Não há vínculo aula–microaulas para verificar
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
e transações são testadas; as validações de conteúdo do plano virão com suas rotas.
