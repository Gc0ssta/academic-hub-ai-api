# Regras de negócio

[Visão geral](../README.md) · [Arquitetura](architecture.md) · [Testes](testing.md)

O Academic Hub AI organiza vídeos e revisões de um estudante em até sete dias.
O usuário informa a sequência e os minutos disponíveis por data. Python calcula
o cronograma; Gemini fornece orientações sem controlar datas, duração ou capacidade.

## Cadastro e progresso

- Uma atividade contém título, disciplina, tipo (`video` ou `review`), duração
  original em minutos e posição na sequência.
- O cadastro recebe um ID atribuído pelo banco e começa com `completed: false`.
  ID identifica o registro; posição define sua ordem de estudo.
- A posição deve ser positiva e única. Continua reservada após a conclusão;
  não há exclusão ou renumeração automática.
- O cadastro posterior pode ocupar uma posição livre anterior às existentes.
  A listagem segue a posição, não a ordem de cadastro.
- `PATCH /activities/{activity_id}` aceita somente `completed`: `true` conclui
  e `false` reabre. Repetir o mesmo valor mantém o estado. Duração, ID e posição
  não são alterados.
- A conclusão é informada pelo usuário, não inferida pela passagem do tempo.
  PATCH não exige concluir posições anteriores; a sequência é aplicada ao cálculo.
- `GET /activities` inclui pendentes e concluídas. Somente pendentes entram no plano.

## Validações de entrada

| Campo | Restrição |
|---|---|
| Título | 1–120 caracteres |
| Disciplina | 1–80 caracteres |
| Duração original | Número finito maior que zero e até 1440 minutos |
| Posição | Inteiro positivo, único, até 9223372036854775807 |
| Conclusão | Booleano estrito |
| Objetivo do plano | 1–500 caracteres |
| Velocidade | Número positivo e finito; padrão 1× |
| Disponibilidade | Uma a sete datas únicas; 0–1440 minutos finitos por data |

Espaços externos dos textos são removidos. Campos extras, booleanos no lugar de
números e números enviados como texto são recusados. Os limites de texto e
valores são restrições técnicas do MVP, não regras acadêmicas universais.

A diferença entre a primeira e a última data não pode exceder seis dias: o
intervalo abrange no máximo sete dias corridos, inclusive. Datas passadas são
aceitas para simulações reproduzíveis. A entrada pode estar fora de ordem.

## Disponibilidade semanal

- A rotina tem sete dias distintos, numerados de 0 (segunda) a 6 (domingo).
  Substituir a semana exige os sete valores, inclusive dias sem tempo. Tanto
  a rotina quanto as exceções aceitam frações de minuto entre 0 e 1.440.
- Uma exceção substitui os minutos da data indicada, inclusive por zero.
  Pode ser registrada antes da rotina. Uma nova semana mantém as exceções.
  Remover o ajuste restaura o padrão vigente. Uma remoção sem ajuste retorna 404.
- A consulta da semana ausente ou incompleta retorna 404. Consultar o
  período nessa situação retorna 409 com instruções para configurar a rotina.
  Uma semana completa de zeros é válida.
- Usar datas de calendário no formato `AAAA-MM-DD`. O período inclui início e
  fim e aceita até 366 dias por pedido para limitar o tamanho da resposta.
  As datas podem ser iguais. Datas inválidas e intervalos invertidos retornam 422.
- Consultar o período não grava datas calculadas, não altera planos e não chama
  o Gemini. O limite de sete dias permanece na entrada dos planos de estudo.

## Distribuição diária

1. Filtrar atividades concluídas e ordenar as pendentes por posição.
2. Ordenar as datas informadas. Não criar disponibilidade para datas omitidas.
3. Para vídeos, dividir a duração original pela velocidade; para revisões,
   preservar a duração. A duração cadastrada não é modificada.
4. Reservar cada atividade inteira no primeiro dia elegível em que couber.
5. Se a próxima não couber, seguir para outra data, sem tentar uma atividade
   posterior para preencher a sobra.
6. Se nenhuma data restante comportar a próxima atividade, ela e todas as
   posteriores ficam em `unscheduled_activity_ids`.

A sobra de um dia não é transferida a outro. O resultado inclui todas as datas,
seus itens, os minutos planejados e restantes. Gerar um plano não conclui
atividades. O objetivo textual é contexto para a IA; não redefine prioridades.
A disponibilidade representa o total informado para cada novo cálculo, sem
faixas de horário ou desconto automático de tempo já consumido.

### Precisão

Cada duração efetiva é arredondada para cima em centésimos de minuto, e cada
capacidade diária, para baixo. Por exemplo, um vídeo de 10 minutos em 3× reserva
3,34 minutos; disponibilidade de 3,339 minutos é considerada como 3,33 e não
comporta esse vídeo. `available_minutes` representa essa capacidade efetiva.

### Exemplo

Sequência: vídeo de 30 minutos, revisão de 10 e vídeo de 20. Com velocidade 2×
e disponibilidade de 20 minutos na primeira data e 10 na segunda:

| Data | Atividade alocada | Minutos planejados | Sobra |
|---|---|---:|---:|
| 29/11/2026 | Primeiro vídeo | 15 | 5 |
| 30/11/2026 | Revisão | 10 | 0 |

O último vídeo fica sem alocação. A revisão não cabe na primeira sobra e não pode
ser dividida ou ultrapassada pelo vídeo seguinte. Esse cenário pode ser executado
com `python -m examples.planner_demo` a partir da raiz, usando o ambiente do projeto.

## Planos, histórico e orientações

- Cada `POST /study-plans` calcula e salva um novo resultado com ID próprio.
- `GET /study-plans/{plan_id}` recupera o resultado salvo, sem recálculo ou chamada
  externa. Alterar o progresso não modifica planos anteriores.
- A geração usa as atividades lidas no início da operação. Atualizações
  simultâneas de progresso são consideradas em uma nova geração.
- Plano e itens são gravados na mesma transação. Falha na gravação impede
  confirmar a criação de um resultado parcial.
- Gemini recebe apenas o contexto do plano e pode fornecer resumo e dicas.
  IDs citados devem pertencer ao plano e não se repetir. Campos extras que tentem
  alterar o cronograma não são aceitos; texto livre exige revisão humana.
- Sem orientações válidas, o plano pode ser salvo com `ai.status: "unavailable"`,
  motivo explícito e `guidance: null`. `201` confirma plano salvo, não sucesso da IA.

Os limites de contexto, formatos e motivos de indisponibilidade estão em
[Integração com Gemini](architecture.md#integração-com-gemini).

## Fora do escopo

Não há alternância automática de disciplinas, hierarquia de aulas, dependências
entre revisões e vídeos, projetos, provas, prazos de entrega ou antecipação.
O usuário coloca revisões depois dos vídeos pela posição informada;
o sistema não infere esses vínculos.

A interface local permite configurar e consultar a disponibilidade. Atividades
e planos permanecem acessíveis pela API. Não há edição geral ou exclusão de
atividades, autenticação ou hospedagem pública da API.

## Referência

As regras de duração, progresso e sequência têm como referência o
[Academic Hub, revisão ee0155b](https://github.com/Gc0ssta/academic-hub-api/tree/ee0155b4c1a985f300082193b19793244131dd70),
incluindo seus requisitos, cálculos e testes de planejamento. A distribuição por
data é uma implementação deste projeto. O Academic Hub AI não incorpora todos
os requisitos do original, não importa seus módulos e mantém repositório próprio.
