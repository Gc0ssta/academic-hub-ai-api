# ADR-004 · Manter o progresso local após a primeira importação

**Decisão aceita** · Implementação futura · [Índice de decisões](README.md)

## Contexto

O portal pode marcar um vídeo como assistido ao iniciar a reprodução. O
estudante também pode corrigir uma marcação no Hub. Uma leitura posterior do
portal poderia desfazer essa correção.

## Decisão

Na primeira importação bem-sucedida de cada disciplina, oferecer a escolha de
aproveitar as marcações do portal. Preservar o progresso local quando já houver
um vínculo confirmado. Depois, somente o estudante marca ou reabre vídeos no Hub.
Reimportações atualizam o conteúdo e incluem novos vídeos como pendentes.

## Alternativas

Uma sincronização contínua exigiria resolver conflitos entre duas fontes de
progresso. Começar sempre do zero exigiria remarcar vídeos de disciplinas já
iniciadas.

## Consequências

O progresso pode divergir do portal de forma intencional. A importação precisa
reconhecer a mesma microaula e gravar uma disciplina inteira por transação.
Uma leitura incompleta ou ambígua mantém os dados anteriores e preserva a
opção inicial em caso de primeira tentativa. O acesso e os identificadores do
portal ainda precisam de validação.

**Cenário de aceitação.** Reabrir no Hub uma parte marcada no portal e importar
novamente. Essa parte deve continuar pendente, sem duplicação nem recálculo do
plano. Ver [regras de importação](../requirements.md#importação-da-pucrs-e-progresso-local).
