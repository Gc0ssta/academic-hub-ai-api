# Academic Hub — Requisitos do planejamento trimestral

**Rascunho para revisão.** Este documento descreve a evolução desejada para uso
local e individual na graduação a distância. As [regras da API atual](business-rules.md)
e a [arquitetura atual](architecture.md) documentam o que já funciona.

## Objetivo

Ao abrir o Academic Hub, o estudante deve conseguir responder a três perguntas.

1. O que preciso estudar hoje e quanto tempo isso vai consumir?
2. Qual é a próxima entrega e o que falta para começar a trabalhar nela?
3. Se eu perder um dia de estudo, o que preciso ajustar para cumprir os prazos?

A visão diária deve mostrar as microaulas em ordem, o tempo previsto e a sobra
do dia. A visão do trimestre deve manter visíveis os prazos das duas disciplinas,
mesmo quando o plano detalhado termina no primeiro projeto.

| Situação | Alcance |
|---|---|
| API atual, versão 0.5.0 | Cadastro manual de vídeos e revisões, progresso, sequência global, até sete dias por plano, histórico e orientações opcionais do Gemini. |
| Requisitos confirmados | Rotina semanal, sequência por disciplina, planejamento até o próximo projeto, recálculo e decisões sobre provas e prazos. |
| A validar | Leitura do portal e da imagem do calendário, sinais de entrega e demais propostas identificadas neste documento. |

## Como o planejamento deve funcionar

### 1. Organizar o trimestre

O cenário habitual tem duas disciplinas. Cada uma possui aulas divididas em
microaulas, duas fases de projeto e uma prova. São seis avaliações regulares no
total. O progresso e as entregas pertencem à respectiva disciplina, ainda que
os prazos coincidam.

- Registrar a ordem das aulas e das microaulas, a duração original de cada
  vídeo e sua marca de conclusão.
- Registrar quais aulas cada fase exige, conforme a descrição daquele projeto.
  Os intervalos podem variar. Se a fase 1 exige aulas 1 a 5 e a fase 2 exige
  aulas 1 a 7, restam apenas as aulas 6 e 7 após concluir as cinco primeiras.
- Respeitar a sequência pessoal de estudo. O portal permite assistir fora de
  ordem. Uma microaula já assistida continua concluída quando chegar sua vez.

### 2. Calcular o que cabe no dia

| Regra | Comportamento esperado |
|---|---|
| Disponibilidade | Repetir os minutos cadastrados para cada dia da semana, sem horários fixos. Uma exceção substitui o valor apenas naquela data, inclusive quando for zero. |
| Duração | Dividir o tempo original do vídeo pela velocidade escolhida. Alterar a velocidade afeta o planejamento das pendências e preserva a duração original. |
| Conteúdo | Contar apenas os vídeos. Checkpoints, mapas, PDFs, anotações e pausas ficam fora do cálculo automático e não bloqueiam a próxima aula. |
| Distribuição | Ocupar o tempo disponível o quanto antes, respeitando a sequência. Se a próxima microaula inteira não couber, retomá-la no próximo dia em que couber. Não pular vídeos nem acumular sobras. |
| Alternância | Terminar as microaulas pendentes de uma aula antes de trocar de disciplina. A mudança de dia, por si só, não muda a disciplina. |

**Exemplo.** A 2×, um vídeo de 30 minutos ocupa 15 minutos. Se restarem
10 minutos hoje, ele fica para outro dia, mesmo que o vídeo seguinte seja curto.

### 3. Avançar até o próximo projeto

1. Alternar aulas completas até cumprir os pré-requisitos da fase 1 de uma
   das disciplinas.
2. Parar o plano detalhado nesse projeto. Durante a dedicação exclusiva,
   suspender as aulas das duas disciplinas. O projeto pode ocupar vários dias,
   sem uma reserva fixa de horas ou dias.
3. Permitir que o estudante confirme a conclusão e gere o próximo plano com o
   progresso e o tempo disponíveis naquele momento. Se a outra disciplina ainda
   estiver na fase 1, estudar o que falta para o projeto dela e fazer a mesma pausa.
4. Depois de concluir a fase 1 das duas disciplinas, retomar a alternância e
   repetir o processo para a fase 2. A fase 1 sempre vem antes da fase 2 na
   mesma disciplina, mesmo que ambas estejam abertas no portal.
5. Incluir as aulas restantes depois dos projetos, caso a fase 2 termine antes
   da última aula. Manter o acompanhamento dos prazos durante todas as pausas.

**Exemplo de percurso.** A fase 1 de Banco de Dados exige as aulas 1 a 3.
A de Engenharia de Software exige as aulas 1 a 5. Começando por Banco de Dados,
com a fase 1 aberta nas duas disciplinas e sem progresso prévio, o plano avança
em três etapas.

| Momento | Sequência prevista |
|---|---|
| Primeiro plano | Banco 1 → Engenharia 1 → Banco 2 → Engenharia 2 → Banco 3 → projeto de Banco, fase 1 |
| Após concluir o primeiro projeto | Engenharia 3 → Engenharia 4 → Engenharia 5 → projeto de Engenharia, fase 1 |
| Após concluir os dois projetos | Banco 4 → Engenharia 6 → continuar conforme os requisitos de cada fase 2 |

### 4. Preparar e realizar as provas

Ao concluir as aulas e os projetos de uma disciplina, o estudante pode continuar
estudando a outra enquanto aguarda a prova. A abertura do período gera um aviso
e mantém o plano em andamento.

O estudante pode revisar os materiais quando quiser, sem duração obrigatória.
Dentro do período permitido, escolhe quando iniciar a dedicação exclusiva à
prova. Só então o sistema pausa as outras aulas. Ao registrar a realização da
prova, o sistema recalcula as pendências. As provas podem ocorrer em dias distintos.

## Recalcular e lidar com prazos

Ao retomar os estudos após dias perdidos, atualizar o progresso ou alterar a
disponibilidade, redistribuir as pendências a partir da data atual. Preservar as
conclusões e os planos anteriores. A passagem do tempo não conclui atividades.

### Tempo restante hoje

A cada recálculo durante o dia, perguntar ao estudante quanto tempo ainda tem
disponível hoje. Usar somente o saldo informado para agendar novas atividades
nessa data. O saldo já considera o tempo gasto. Não somá-lo à disponibilidade
do dia nem descontar novamente o tempo usado.

Se o estudante informar zero, manter o restante do dia livre. A partir de amanhã,
voltar a aplicar a rotina semanal e as exceções de cada data, respeitando os
prazos e a ordem das atividades.

### O que é possível afirmar

Mesmo quando o plano diário para no projeto de uma disciplina, a análise de
prazos deve considerar os vídeos pendentes das duas. Verificar se cabem inteiros
nos dias disponíveis até cada prazo, sem contar o mesmo tempo duas vezes. Exibir
o saldo de tempo e quais avaliações dependem dele. Como o esforço dos projetos
é desconhecido, essa sobra não garante a entrega.

| Exemplo até o prazo | Informação útil ao estudante |
|---|---|
| 6 h de vídeos e 4 h disponíveis | Faltam pelo menos 2 h para os vídeos, além do tempo do projeto. |
| Um vídeo de 40 min e dois dias de 25 min | É preciso acrescentar pelo menos 15 min a um dos dias para encaixar o vídeo inteiro. |
| 3 h de vídeos que cabem em 8 h disponíveis | Sobram 5 h compartilhadas entre as avaliações pendentes. |

### Alerta preventivo e escolha de prioridade

Antes de iniciar a dedicação exclusiva a um projeto, verificar se a outra
disciplina ainda exige aulas que precisam ser feitas hoje para cumprir o prazo
regular. Se houver risco, avisar enquanto ainda há tempo de mudar a sequência.
Repetir a verificação ao recalcular o plano durante o projeto.

O estudante pode manter o plano ou escolher uma das alternativas abaixo.
O aviso por si só não altera a sequência nem implica aceitar um atraso.

- **Antecipar aulas da outra disciplina.** Propor adiar ou interromper a
  dedicação exclusiva, respeitando os pré-requisitos de cada disciplina.
  Depois, retomar a pendência anterior.
- **Ampliar a disponibilidade.** Sugerir em quais datas acrescentar tempo,
  preservando a rotina semanal.
- **Priorizar uma entrega e aceitar o atraso da outra.** Se houver período de
  atraso, identificar qual entrega mantém o prazo regular e mostrar a nova
  data-limite e as consequências da entrega em atraso escolhida. Essa decisão
  vale somente para aquela avaliação e pode ser tomada antes do prazo regular.

Aplicar a mudança somente após confirmação. Recalcular as pendências das duas
disciplinas e avisar se o tempo continuar insuficiente, inclusive no período de
atraso. Preservar no calendário as datas oficiais de cada período.

### Recuperação

Avisar sobre a janela de recuperação. Distinguir a abertura do período da
elegibilidade individual. Se houver dúvida, pedir que o estudante confira o
portal. Incluir a recuperação no planejamento somente se ele optar por fazê-la.
Uma entrega já registrada continua no histórico.

## Sincronização desejada

O objetivo é iniciar a sincronização por um botão, com o próprio estudante
fazendo login no portal quando necessário. **A viabilidade técnica ainda precisa
ser demonstrada.** As fontes têm responsabilidades diferentes.

| Fonte | O que buscar | Como tratar a informação |
|---|---|---|
| Jornada da disciplina | Disciplina, aulas, partes, ordem, duração e marca de cada vídeo | Usar o progresso do portal como referência. Pedir confirmação antes de reabrir uma microaula já concluída. |
| Descrição do projeto | Aulas exigidas em cada fase | Usar o intervalo informado para aquela disciplina e fase. Evitar uma divisão fixa do conteúdo. |
| Imagem do calendário | Trimestre, períodos, horários, consequências e exceções | Proposta de leitura automática com conferência do estudante antes de aplicar as datas. |
| Projetos e provas | Evidência de entrega ou realização | Proposta de confirmação manual quando faltar evidência confiável. O desaparecimento do botão de envio, isoladamente, é inconclusivo. |
| Recuperações | Disponibilidade individual de reenvio ou prova | Verificar no portal quando possível. Uma nota isolada não determina a elegibilidade. |

Repetir a sincronização dos mesmos dados deve preservar os registros sem duplicá-los.
Se a leitura falhar ou vier incompleta, preservar o último progresso confirmado,
informar a falha e evitar interpretar dados ausentes como conclusões. Uma leitura
bem-sucedida que altere o progresso deve atualizar o planejamento das pendências.

O acesso ao portal é somente para leitura. O estudante envia os trabalhos e
realiza as provas no campus. Credenciais e dados de sessão devem ficar fora do
repositório, dos registros de execução e do contexto enviado ao Gemini.

### Microaula concluída que volta a aparecer como pendente

O portal pode marcar um vídeo ao iniciar a reprodução. Se o estudante interromper
o vídeo, pode desmarcá-lo na PUCRS. O Academic Hub não estima os minutos assistidos.

Se uma sincronização bem-sucedida mostrar como pendente uma microaula que o
Academic Hub já registrou como concluída, avisar o estudante antes de recolocá-la
no plano. Ter aparecido em um plano anterior, por si só, não indica conclusão.
Enquanto o estudante não decidir, preservar a conclusão anterior.

| Escolha | Efeito no planejamento |
|---|---|
| **Já assisti** | Guardar a confirmação no Academic Hub. Manter o vídeo concluído e não repetir o aviso nas próximas sincronizações enquanto persistir a mesma divergência. |
| **Quero assistir** | Recolocar a microaula na sequência de pendências uma única vez, com sua duração original para o cálculo de velocidade. |

As duas escolhas preservam os projetos entregues e as demais conclusões. O
estudante pode marcar o vídeo manualmente na PUCRS quando quiser. Quando a
sincronização confirmar que o vídeo está marcado nos dois sistemas, encerrar
a divergência. Uma desmarcação posterior no portal volta a gerar um aviso.

## Exemplo de calendário — PUCRS Online 2026/4

Referência fornecida para o trimestre iniciado em 19/10/2026. As datas abaixo
valem para esse exemplo e devem ser conferidas a cada período. O prazo final
indicado é às 23h59, no horário de Brasília.

| Avaliação | Regular | Atraso | Recuperação |
|---|---|---|---|
| Projeto, fase 1 | 19/10 a 12/11 | 13/11 a 19/11 | 20/11 a 10/12 |
| Projeto, fase 2 | 19/10 a 26/11 | 27/11 a 03/12 | 04/12 a 10/12 |
| Prova | 03/12 a 14/12 | 15/12 e 16/12 | 18/12 a 21/12 |

- O calendário prevê desconto de 20% na nota por atraso. Uma fase de projeto
  entregue em atraso perde a possibilidade de recuperação daquela fase.
- A entrega regular permite recuperar a fase quando a nota fica abaixo da máxima.
  Para a recuperação da prova, a média da disciplina deve ficar abaixo de 6 e
  a soma das notas das fases do projeto deve atingir pelo menos 3 pontos.
- As disciplinas extensionistas indicadas no calendário e a Disciplina Integradora
  de Desenvolvimento de Projetos seguem cronogramas próprios.

## Critérios de aceitação para a futura implementação

Estes cenários orientam a validação do produto. A [suíte atual](testing.md)
cobre o comportamento da API existente.

| Cenário | Resultado esperado |
|---|---|
| Segunda-feira costuma ter 120 min e recebe uma exceção de 0 min | Nada é agendado nessa data. A próxima segunda volta a ter 120 min. |
| Após dedicar 2 h de uma rotina de 3 h a um projeto, o estudante informa que resta 1 h | Agendar no máximo 60 min adicionais hoje e preservar a rotina semanal. |
| O estudante informa 0 min restantes na segunda-feira e tem 60 min disponíveis na terça | Manter a segunda livre de novas atividades e agendar a próxima microaula de 20 min na terça. |
| A aula tem cinco partes e somente a terceira já foi vista | Planejar 1, 2, 4 e 5 em ordem antes de alternar a disciplina. |
| O estudante perde dois dias no meio de uma aula | Retomar a primeira parte pendente, verificar novamente os prazos e preservar o plano anterior. |
| Os dois projetos vencem amanhã. Há 3 h hoje e 1 h amanhã. A está pronto para começar e B exige 2 h de vídeos pendentes | Antes de iniciar A, avisar que usar as 3 h de hoje no projeto deixaria pelo menos 1 h de vídeos de B sem espaço. Oferecer alternativas sem alterar o plano. |
| O estudante confirma que quer priorizar A e aceitar o atraso de B | Manter o prazo regular de A, usar a janela de atraso apenas para a entrega escolhida de B e verificar se as pendências cabem. |
| A prova de A abre enquanto ainda há aulas de B | Manter as aulas de B até o estudante iniciar a dedicação à prova de A. |
| Uma microaula concluída aparece desmarcada no portal após a entrega da fase 1 | Pedir confirmação antes de alterar o plano. Preservar a entrega em qualquer das escolhas. |
| O estudante escolhe **Já assisti** e sincroniza novamente com o vídeo ainda desmarcado | Manter a conclusão local sem repetir o aviso nem alterar o portal. |
| Após a confirmação local, o estudante marca o vídeo na PUCRS, sincroniza e depois desmarca de novo | Encerrar a divergência na primeira sincronização e avisar sobre a nova desmarcação na próxima. |
| O estudante escolhe **Quero assistir** e sincroniza duas vezes | Manter uma única pendência com a duração original do vídeo. |
| A sincronização falha após uma leitura anterior bem-sucedida | Preservar o progresso já conhecido e avisar que a atualização falhou. |
| O botão de envio desaparece sem confirmação de entrega | Manter a situação anterior e solicitar verificação ao estudante. |
| O período de recuperação abriu, sem confirmação individual | Avisar sobre o período sem agendar a recuperação automaticamente. |

## Decisões em aberto e limites

- Definir como escolher a primeira disciplina e desempatar fases prontas ao
  mesmo tempo. Decidir como tratar uma fase que perdeu também o prazo de atraso.
- Definir quando alertar sobre pouca folga se todos os vídeos couberem, mas o
  tempo necessário para os projetos ainda for desconhecido.
- Validar as propostas de salvar 2× como velocidade inicial editável, permitir
  uma data pretendida para a prova e adiar lembretes de recuperação.
- Verificar quais dados o portal permite ler e como confirmar as entregas.
  A escolha da ferramenta de integração e da arquitetura permanece aberta.

O cálculo do cronograma deve continuar funcionando sem o Gemini. Resumos ou
simulados com PDFs, cálculo automático de médias e acompanhamento de risco de
reprovação ficam para avaliação futura.
