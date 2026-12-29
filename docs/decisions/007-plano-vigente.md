# ADR-007 · Substituir o plano vigente por trimestre apenas a pedido

**Decisão aceita** · Implementação futura · [Índice de decisões](README.md)

## Contexto

O estudante pode assistir na segunda a uma aula prevista para sexta ou passar
dias sem estudar. Ele quer consultar a distribuição original até decidir
recalcular. Para acompanhar sua evolução, precisa do histórico dos simulados.

## Decisão

Manter no máximo um plano vigente por trimestre. Ler a conclusão atual da
microaula separadamente da data, da ordem e dos minutos planejados. Recalcular
apenas a pedido e substituir o plano e seus itens em uma única transação.
O histórico de simulados independe da existência do plano.

## Alternativas

Recalcular a cada conclusão mudaria a agenda sem uma ação explícita. Conservar
todas as versões facilitaria comparar previsões, mas exigiria definir o que
preservar quando títulos, durações e posições mudassem após a importação.

## Consequências

O novo modelo abre mão da consulta a cronogramas substituídos. O
[contrato atual](../../tests/test_study_plans.py) preserva planos anteriores.
A transição precisa proteger esses registros e definir a compatibilidade da
consulta por ID. A estratégia de migração ainda está [em revisão](../roadmap.md#transição-e-decisões-pendentes).

**Cenário de aceitação.** Se a gravação de um item falhar durante o recálculo,
o plano e as orientações anteriores devem permanecer disponíveis. Se o recálculo
tiver sucesso, uma resposta atrasada da IA para o plano anterior deve ser descartada.
