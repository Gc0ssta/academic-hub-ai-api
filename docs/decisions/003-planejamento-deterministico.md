# ADR-003 · Calcular o cronograma em Python e usar o Gemini para orientações

**Decisão aceita** · Em uso na API 0.5.0 · [Índice de decisões](README.md)

## Contexto

Um vídeo de 30 minutos a 2× exige 15 minutos. Se restarem apenas 10 minutos
hoje, ele precisa aguardar uma data em que caiba inteiro. O resultado deve
ser reproduzível mesmo quando o provedor de IA estiver indisponível.

## Decisão

[O planejador](../../app/planner.py) aplica a ordem, a velocidade e a capacidade
de cada dia. O Gemini recebe o plano já calculado para produzir texto. A
[integração](../../app/gemini.py) valida o formato e confere os IDs das atividades
citadas. Uma orientação jamais modifica datas, sequência ou duração.

## Alternativas

Delegar também o cronograma ao modelo exigiria revalidar as mesmas restrições
em Python e decidir o que fazer a cada resposta inválida. Gerar apenas o
cronograma local dispensaria a chamada externa e também as dicas personalizadas.

## Consequências

A [API atual](../../app/main.py) tenta obter orientações durante a criação
quando o contexto e a configuração permitem. Isso pode acrescentar latência e
consumir tokens antes da gravação. Uma falha do provedor permite salvar o
cronograma sem dicas. Os [testes de integração](../../tests/test_plan_integration.py)
verificam essa separação com o provedor simulado. Uma resposta bem formada ainda
pode conter erros de conteúdo.

Na [evolução prevista](../requirements.md#orientações-do-gemini-sob-demanda),
o estudante solicitará orientações separadamente. A política de retenção dessas
respostas continua em avaliação.
