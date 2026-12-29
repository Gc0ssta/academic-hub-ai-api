# ADR-006 · Calcular o desempenho pelas últimas 20 respostas por tópico

**Decisão aceita** · Implementação futura · [Índice de decisões](README.md)

## Contexto

Um estudante que melhorou nas últimas semanas pode manter uma média histórica
baixa. Ele precisa de uma medida recente para orientar a próxima revisão e dos
dados completos para acompanhar sua evolução.

## Decisão

Guardar a primeira resposta confirmada de cada questão. Para cada tópico da
disciplina, selecionar as respostas já liberadas, ordenar por `answered_at` e
`id` decrescentes e usar até 20. Comparar as alternativas com o gabarito
preservado. Exibir o tamanho da amostra e classificar somente a partir de cinco
respostas. Preservar todo o histórico.

## Alternativas

A média de todas as respostas carrega o peso das tentativas antigas. Uma média
ponderada permitiria uma transição mais gradual, mas exigiria definir e explicar
os pesos. Uma janela de tamanho fixo facilita reproduzir a nota.

## Consequências

Na 21ª resposta, apenas a mais antiga sai do cálculo. O tamanho da janela é uma
escolha de produto, sujeita a revisão. A pontuação mede o desempenho nas questões
respondidas. A dificuldade das questões e a qualidade do gabarito afetam a medida.

**Cenário de aceitação.** Um erro seguido de 20 acertos gera 20/20 no indicador
recente e 20/21 no histórico. Uma prova em andamento fica fora do indicador e do
contexto do Gemini até a finalização, para evitar revelar acertos. As faixas de
[classificação](../requirements.md#simulados-e-desempenho) ainda são propostas.
