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
| API atual, versão 0.5.0 | Cadastro manual de vídeos e revisões, progresso, sequência global, até sete dias por plano e histórico. A criação do plano exige um objetivo textual e tenta obter orientações do Gemini quando há configuração e o plano atende aos limites da integração. |
| Requisitos confirmados | Cadastro manual do calendário e dos pré-requisitos por fase, rotina semanal, sequência por disciplina, planejamento até o próximo projeto, recálculo, confirmação manual das avaliações e orientações do Gemini somente a pedido. |
| A validar | Leitura das disciplinas, aulas, microaulas e marcas de conclusão no portal. |

## Como o planejamento deve funcionar

### 1. Organizar o trimestre

O cenário habitual tem duas disciplinas. Cada uma possui aulas divididas em
microaulas, duas fases de projeto e uma prova. São seis avaliações regulares no
total. O progresso e as entregas pertencem à respectiva disciplina, ainda que
os prazos coincidam.

**Calendário do trimestre.** Na primeira versão, o estudante cadastra uma
única vez os períodos regulares, de atraso e de recuperação das duas fases
do projeto e da prova. As disciplinas do trimestre usam essas datas por
padrão. Quando uma disciplina segue um cronograma próprio, o estudante pode
ajustar as datas dela sem alterar o calendário das demais. O planejamento e
os alertas usam os prazos correspondentes a cada disciplina.

**Importação futura por imagem.** Se o estudante solicitar a leitura da imagem
pelo Gemini, o modelo poderá preencher o mesmo formulário com os dados do
calendário. O estudante poderá conferir e corrigir as datas antes de confirmar.
O cadastro manual continuará disponível sem o Gemini.

**Conteúdo de cada disciplina**

- Registrar a ordem das aulas e das microaulas, a duração original de cada
  vídeo e sua marca de conclusão.
- Na primeira versão, o estudante informa manualmente a primeira e a última
  aula exigidas em cada fase de cada disciplina, conforme a descrição do projeto.
  O intervalo inclui as duas extremidades.
- Aproveitar o progresso das aulas comuns às duas fases da mesma disciplina.
  Se a fase 1 exige as aulas 1 a 5 e a fase 2 exige as aulas 1 a 7, restam
  apenas as aulas 6 e 7 após concluir as cinco primeiras.
- Respeitar a sequência pessoal de estudo. O portal permite assistir fora de
  ordem. Uma microaula já assistida continua concluída quando chegar sua vez.

### 2. Calcular o que cabe no dia

| Regra | Comportamento esperado |
|---|---|
| Disponibilidade | Repetir os minutos cadastrados para cada dia da semana, sem horários fixos. Uma exceção substitui o valor apenas naquela data, inclusive quando for zero. |
| Duração | Dividir a duração original de cada vídeo pela velocidade de reprodução escolhida para o plano. |
| Conteúdo | Contar apenas os vídeos. Checkpoints, mapas, PDFs, anotações e pausas ficam fora do cálculo automático e não bloqueiam a próxima aula. |
| Distribuição | Ocupar o tempo disponível o quanto antes, respeitando a sequência. Se a próxima microaula inteira não couber, retomá-la no próximo dia em que couber. Não pular vídeos nem acumular sobras. |
| Alternância | Começar pela primeira disciplina cadastrada no trimestre e alternar por aula completa, na ordem de cadastro das disciplinas. Terminar as microaulas pendentes de cada aula antes da troca, mesmo que a aula ocupe vários dias. |

**Velocidade de reprodução.** Usar uma única velocidade para todas as microaulas
das duas disciplinas. No primeiro planejamento, oferecer 2× como padrão editável.
Nos próximos, preencher o campo com a última velocidade escolhida, mesmo depois
de fechar e reabrir o aplicativo. A nova velocidade vale a partir do próximo
cálculo. A duração original dos vídeos e os planos anteriores permanecem intactos.

Ao recalcular, partir da sequência prevista para a etapa atual e retirar as
microaulas concluídas. Isso pode deixar duas aulas da mesma disciplina em
sequência. Continuam valendo os pré-requisitos e as prioridades confirmadas
pelo estudante.

**Exemplo.** A 2×, um vídeo de 30 minutos ocupa 15 minutos. Se restarem
10 minutos hoje, ele fica para outro dia, mesmo que o vídeo seguinte seja curto.

### 3. Avançar até o próximo projeto

1. Alternar aulas completas até cumprir os pré-requisitos da fase 1 de uma
   das disciplinas.
2. Parar o plano detalhado no primeiro projeto disponível, sem esperar que o
   outro também esteja pronto. Se os dois estiverem disponíveis, exibir ambos
   com disciplina, fase e prazo. Listar primeiro o prazo mais próximo e deixar
   o estudante escolher livremente por qual começar, inclusive em caso de empate.
   A ordem de cadastro das disciplinas orienta a alternância das aulas e não
   determina a prioridade dos projetos.
3. Enquanto o plano indicar dedicação ao projeto, suspender a sugestão de novas
   aulas das duas disciplinas. O projeto pode ocupar vários dias, sem reserva
   fixa de tempo. O estudante pode assistir a vídeos sem precisar registrar o
   início ou a pausa do trabalho. Após a entrega, manter o outro projeto na lista
   se já estiver disponível. Se ainda faltarem aulas para ele, oferecer a opção
   de gerar o próximo plano a partir da data escolhida.
4. Retomar a alternância quando a fase 1 de cada disciplina estiver registrada
   como entregue ou, após o último prazo de entrega, como não realizada. Planejar
   a fase 1 antes da fase 2, mesmo que ambas estejam abertas no portal.
5. Incluir as aulas restantes depois dos projetos, caso a fase 2 termine antes
   da última aula. Manter o acompanhamento dos prazos durante todas as pausas.

**Conclusão de cada fase.** Depois de enviar o trabalho na PUCRS, o estudante
seleciona **Marcar como entregue** no Academic Hub. Enquanto o prazo estiver
aberto e faltar a confirmação, manter os alertas mesmo que o arquivo esteja
pronto. Após a confirmação, encerrar apenas os alertas daquela entrega, sem
aguardar a nota. O estudante decide quando recalcular o plano.

**Exemplo de percurso.** Banco de Dados foi cadastrada primeiro e exige as
aulas 1 a 3 para a fase 1. Engenharia de Software exige as aulas 1 a 5.
Com a fase 1 aberta nas duas disciplinas e sem progresso prévio, o plano
avança em três etapas.

| Momento | Sequência prevista |
|---|---|
| Primeiro plano | Banco 1 → Engenharia 1 → Banco 2 → Engenharia 2 → Banco 3 → projeto de Banco, fase 1 |
| Após entregar o primeiro projeto | Engenharia 3 → Engenharia 4 → Engenharia 5 → projeto de Engenharia, fase 1 |
| Após entregar os dois projetos | Banco 4 → Engenharia 6 → continuar conforme os requisitos de cada fase 2 |

### 4. Acompanhar as provas

Para cada disciplina, mostrar o período da prova e avisar quando ele abrir e
quando o prazo estiver próximo do fim. Durante o período, exibir **Disponível
até [data]** junto da quantidade de microaulas pendentes ou da indicação
**Todas as microaulas concluídas**.

O estudante decide quando revisar e fazer a prova. O Academic Hub não exige
agendamento, não reserva minutos para a revisão ou a prova e mantém a
distribuição das aulas das duas disciplinas.

Após fazer a prova na PUCRS, o estudante pode selecionar **Marcar como realizada**
mesmo com microaulas pendentes. A confirmação encerra os alertas daquela prova.
As microaulas pendentes continuam no plano, com as mesmas datas e o mesmo
progresso. O estudante pode assisti-las depois.

## Recalcular e lidar com prazos

### Planejamento e progresso

O plano orienta os estudos. O estudante pode adiantar, adiar ou realizar
atividades em outra ordem. As regras de sequência guiam a distribuição sugerida
e não impedem o registro do que foi feito.

- **Sincronizar** atualiza o progresso exibido e os alertas de prazo, mantendo
  as datas do plano. Uma atividade adiantada aparece como concluída. Uma atividade
  de um dia anterior ainda pendente aparece separada das tarefas de hoje.
- **Recalcular** gera um novo plano somente a pedido do estudante. Usar o
  progresso e a disponibilidade atuais para redistribuir as pendências.
  Preservar os planos anteriores.

A passagem do tempo não conclui atividades. Alterar a disponibilidade ou
registrar uma conclusão também não redistribui as demais atividades.

### Orientações do Gemini sob demanda

O estudante pode gerar e recalcular planos sem informar um objetivo textual.
Essas operações e a consulta dos planos são locais. Mesmo com uma chave
configurada, elas e a sincronização com a PUCRS não enviam dados ao Gemini
nem consomem tokens do modelo.

Ao selecionar **Solicitar orientações ao Gemini** em um plano salvo, o
estudante pode acrescentar uma mensagem, por exemplo, “Como posso revisar SQL
com as aulas desta semana?”. Se deixar o campo em branco, o Gemini recebe
apenas o contexto do plano. A mensagem vale somente para aquele pedido e
não altera o cálculo nem é reutilizada em pedidos futuros.

Validar a resposta e guardar as orientações válidas com o plano correspondente.
Reabrir o plano exibe o resultado salvo sem nova chamada.

As orientações não alteram o cronograma. Se não houver chave ou a solicitação
falhar, informar a indisponibilidade e manter o plano acessível. Uma nova
tentativa depende de outro pedido do estudante.

### Data inicial e disponibilidade

Ao gerar ou recalcular um plano, o estudante escolhe a data inicial e pode
conferir os minutos disponíveis por dia antes de confirmar. Para cada data,
usar a exceção cadastrada, se houver. Caso contrário, usar a rotina semanal.
O sistema não exige que o estudante informe quanto tempo já estudou.

Se hoje a rotina prevê 120 minutos e o estudante quer estudar mais 30, ele
pode ajustar a disponibilidade de hoje para 30 minutos. O ajuste substitui
o valor anterior apenas nessa data. Se preferir começar amanhã, basta escolher
amanhã como data inicial, sem editar a disponibilidade de hoje.

### Tempo disponível até cada prazo

Mesmo quando o plano diário termina no projeto de uma disciplina, considerar
os vídeos necessários das duas. Mostrar a disponibilidade prevista até cada
prazo e a duração dos vídeos pendentes na velocidade escolhida. Verificar se
cada vídeo cabe inteiro em um dia, respeitando a sequência e sem contar o
mesmo tempo duas vezes.

- Se os vídeos couberem, mostrar quantos minutos sobram no período, inclusive
  quando o saldo for zero, e quais projetos compartilham esse tempo.
- Se algum vídeo ficar sem espaço, identificar o impedimento e indicar quanto
  tempo adicional é necessário para as aulas, considerando os limites diários.

O estudante avalia se o saldo basta para desenvolver os projetos. O sistema
não estima a duração dos trabalhos, não emite alertas por pouca folga e não
garante que as entregas serão feitas no prazo.

| Exemplo até o prazo | Informação útil ao estudante |
|---|---|
| 6 h de vídeos e 4 h disponíveis | Faltam pelo menos 2 h para os vídeos, além do tempo do projeto. |
| Um vídeo de 40 min e dois dias de 25 min | É preciso acrescentar pelo menos 15 min a um dos dias para encaixar o vídeo inteiro. |
| 7 h de vídeos que cabem em 10 h disponíveis até a entrega de dois projetos | Sobram 3 h no total para os dois projetos. |

### Alerta preventivo e escolha de prioridade

Ao sugerir dedicação a um projeto, verificar se deixar todas as aulas da outra
disciplina para amanhã impediria encaixá-las até o prazo regular. Nesse caso,
avisar quais aulas ficariam sem espaço. Repetir a verificação ao recalcular
o plano durante o projeto.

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

Aplicar a mudança somente após confirmação. Quando o estudante solicitar o
recálculo, considerar as duas disciplinas e avisar se ainda houver vídeos sem
espaço, inclusive no período de atraso. Preservar as datas oficiais.

### Projeto com prazo encerrado

Se o projeto continuar pendente após o último prazo de entrega, incluindo o
período de atraso quando houver, mostrar **Prazo de entrega encerrado**.
Aguardar a confirmação do estudante antes de registrar o resultado.

- **Já entreguei** registra uma entrega feita na PUCRS que ainda não tinha
  sido informada no Academic Hub.
- **Não realizei** registra a fase como não realizada no histórico e permite
  seguir com as aulas no próximo recálculo, sem contar a fase como entregue.

Em ambos os casos, encerrar os alertas de entrega daquela fase e preservar as
outras avaliações. Se a fase 1 não foi realizada, orientar o estudante a
verificar na PUCRS se ainda pode entregar a fase 2. Permitir que ele continue
estudando sem presumir que a fase 2 esteja liberada.

### Recuperação opcional

Na abertura do período, mostrar um aviso com a disciplina, a avaliação e o
prazo. O estudante confere na PUCRS se pode participar. O Academic Hub usa
as datas do calendário, sem consultar notas nem avaliar a elegibilidade.

- **Quero realizar** cria uma pendência com prazo. Manter os alertas até a
  confirmação manual da conclusão ou o fim do período.
- **Dispensar** encerra o aviso daquela recuperação sem criar pendência.

A recuperação não reserva minutos nem interrompe as aulas. A avaliação
original permanece no histórico.

## Sincronização desejada

O estudante seleciona **Sincronizar com a PUCRS** e faz login no portal quando
necessário. **A viabilidade técnica ainda precisa ser demonstrada.** Na primeira
sincronização, importar as disciplinas, as aulas e as microaulas, incluindo
títulos, ordem, duração e marca de conclusão de cada vídeo. Nas seguintes,
atualizar os registros sem duplicá-los. Usar o progresso do portal como referência
e pedir confirmação antes de reabrir uma microaula já concluída.

Sincronizar não gera um novo plano.

Na primeira versão, a sincronização preserva os pré-requisitos cadastrados
pelo estudante e as confirmações manuais de projetos e provas. O desaparecimento
do botão de envio no portal não altera o estado de uma entrega.

O acesso ao portal é somente para leitura. Credenciais e dados de sessão devem
ficar fora do repositório, dos registros de execução e do contexto enviado ao Gemini.

### Portal indisponível ou leitura incompleta

Se a atualização falhar ou os dados vierem incompletos, avisar o estudante e
preservar os dados locais. A ausência de um vídeo na leitura não indica conclusão.

- **Com sincronização anterior**, mostrar a data e a hora da última sincronização
  bem-sucedida. Permitir consultar e recalcular o plano com os dados salvos,
  avisando que o progresso pode estar desatualizado.
- **Sem sincronização anterior**, informar que ainda não há aulas importadas e
  oferecer uma nova tentativa. Evitar apresentar a ausência de dados como se
  todas as aulas estivessem concluídas.

Quando o portal voltar, o estudante usa o mesmo botão para tentar novamente.
Só atualizar a data e a hora exibidas após uma sincronização bem-sucedida.
Na primeira versão, a indisponibilidade do portal não habilita cadastro nem
edição manual de microaulas importadas ou de seu progresso.

### Microaula concluída que volta a aparecer como pendente

O portal pode marcar um vídeo ao iniciar a reprodução. Se o estudante interromper
o vídeo, pode desmarcá-lo na PUCRS. O Academic Hub não estima os minutos assistidos.

Se uma sincronização bem-sucedida mostrar como pendente uma microaula que o
Academic Hub já registrou como concluída, avisar o estudante antes de reabri-la
como pendência. Ter aparecido em um plano anterior, por si só, não indica conclusão.
Enquanto o estudante não decidir, preservar a conclusão anterior.

| Escolha | Efeito no planejamento |
|---|---|
| **Já assisti** | Guardar a confirmação no Academic Hub. Manter o vídeo concluído e não repetir o aviso nas próximas sincronizações enquanto persistir a mesma divergência. |
| **Quero assistir** | Reabrir a microaula como pendência uma única vez. Considerar sua duração original no próximo cálculo. |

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
| O estudante cadastra um calendário para duas disciplinas do mesmo trimestre, sem acesso ao Gemini | Aplicar as datas às duas disciplinas sem pedir um segundo cadastro. |
| O prazo regular da fase 1 é 12/11 e a disciplina B tem prazo próprio em 10/11 | Usar 10/11 para B e manter 12/11 para A, tanto no planejamento quanto nos alertas. |
| O estudante cadastra as aulas 1 a 3 para a fase 1 de A e as aulas 1 a 5 para a fase 1 de B | Após sincronizar as microaulas, manter cada intervalo associado à sua disciplina e à sua fase. |
| A fase 2 exige as aulas 1 a 7 e o estudante já concluiu as aulas 1 a 5 da mesma disciplina | Considerar apenas as aulas 6 e 7 como pendências de estudo para essa fase. |
| Segunda-feira costuma ter 120 min e recebe uma exceção de 0 min | Nada é agendado nessa data. A próxima segunda volta a ter 120 min. |
| A rotina prevê 120 min hoje. O estudante altera a exceção de hoje de 90 para 30 min e recalcula a partir de hoje | Agendar no máximo 30 min hoje. Preservar a rotina semanal e as demais exceções. |
| Na segunda-feira, o estudante escolhe terça como data inicial e confirma os 60 min previstos para terça | Iniciar o novo plano na terça, sem pedir o tempo restante de segunda nem alterar a disponibilidade dessa data. |
| O estudante gera o primeiro plano com a velocidade sugerida | Usar 2× nas duas disciplinas. Cada vídeo de 30 min ocupa 15 min. |
| O estudante recalcula a 1,5× e reabre o aplicativo | Sugerir 1,5× no próximo plano. Um vídeo de 30 min ocupa 20 min no recálculo e continua com 15 min no plano anterior de 2×. A duração original segue em 30 min. |
| A aula tem cinco partes e somente a terceira já foi vista | Planejar 1, 2, 4 e 5 em ordem antes de alternar a disciplina. |
| A disciplina A foi cadastrada antes de B. Ambas exigem cinco aulas para a fase 1 | Sem progresso prévio, começar por A1 → B1 → A2 → B2. |
| Na mesma sequência, o estudante já concluiu A1, A2, A3 e B1 e solicita um recálculo | Retomar por B2 → B3 → A4 → B4, sem repetir aulas concluídas. |
| O estudante assiste na segunda à aula 3 prevista para terça e sincroniza | Exibir a aula 3 como concluída e manter as datas das demais aulas, sem preencher automaticamente a vaga de terça. |
| Na terça, a aula 2 de segunda ainda está pendente | Exibir a aula 2 entre as pendências anteriores e manter intacta a programação de terça. |
| O estudante perde dois dias no meio de uma aula e pede um recálculo | Retomar a primeira parte pendente, verificar novamente os prazos e preservar o plano anterior. |
| Com chave válida e vídeos pendentes, o estudante gera e recalcula um plano sem informar objetivo, consulta o plano e sincroniza | Concluir as operações sem exigir texto e fazer zero chamadas ao Gemini. |
| O estudante solicita orientações sem preencher a mensagem ou digita apenas espaços | Aceitar o pedido e enviar ao Gemini somente o contexto do plano selecionado. |
| O estudante pede sugestões para revisar SQL e depois solicita novas orientações sem mensagem | Incluir a pergunta sobre SQL apenas no primeiro pedido. Preservar as datas e a ordem das atividades nos dois casos. |
| O estudante solicita orientações para um plano válido, recebe uma resposta válida e reabre o plano | Fazer uma única chamada ao Gemini, exibir as orientações salvas na consulta e manter o cronograma original. |
| O Gemini falha ao responder a um pedido de orientações | Informar a falha, preservar o plano e aguardar novo pedido antes de tentar novamente. |
| Os dois projetos estão disponíveis e vencem no mesmo dia. A foi cadastrada primeiro e o estudante conclui B primeiro | Permitir a escolha de B e manter A disponível e pendente. |
| Os dois projetos estão disponíveis e A vence antes de B | Mostrar A primeiro e permitir começar por B. A escolha por si só não altera prazos nem confirma atraso. |
| O arquivo da fase 1 está pronto, mas o estudante ainda não o enviou à PUCRS | Manter a fase pendente e os alertas de entrega ativos. |
| Após o envio na PUCRS, o estudante marca a fase 1 como entregue no Academic Hub e a nota ainda não saiu | Concluir somente essa fase, encerrar seus alertas de entrega e oferecer o recálculo sem alterar o plano atual. |
| Todos os vídeos cabem e consomem exatamente o tempo disponível até o prazo | Mostrar que os vídeos cabem e que sobram 0 min para os projetos, sem classificar o risco de entrega. |
| A próxima microaula dura 40 min e só há dois dias de 25 min até o prazo | Informar que a microaula não cabe e sugerir acrescentar 15 min a um dos dias. |
| Os dois projetos vencem amanhã. Há 3 h hoje e 1 h amanhã. A está pronto para começar e B exige 2 h de vídeos pendentes | Antes de iniciar A, avisar que usar as 3 h de hoje no projeto deixaria pelo menos 1 h de vídeos de B sem espaço. Oferecer alternativas sem alterar o plano. |
| O estudante confirma que quer priorizar A e aceitar o atraso de B | Manter o prazo regular de A, usar a janela de atraso apenas para a entrega escolhida de B e verificar se as pendências cabem. |
| O prazo regular da fase 1 terminou, mas o período de atraso ainda está aberto | Exibir o prazo de atraso e suas condições. A fase continua pendente. |
| O último prazo de entrega passou e o estudante seleciona **Já entreguei** | Registrar a entrega informada e encerrar os alertas dessa fase. |
| Após o último prazo da fase 1, o estudante seleciona **Não realizei** | Preservar o registro de não realização, permitir planejar as próximas aulas e orientar a verificação da fase 2 na PUCRS. |
| A prova de A abre com três microaulas de A pendentes e aulas de B já planejadas | Exibir o prazo e as três pendências, permitir registrar a prova como realizada e manter as aulas de A e B nas datas previstas. |
| A prova está disponível e todas as microaulas da disciplina foram concluídas | Exibir o prazo e a indicação de que todas as microaulas foram concluídas. Manter a prova pendente até a confirmação manual. |
| O estudante marca a prova como realizada com três microaulas ainda pendentes | Encerrar os alertas dessa prova e preservar as três microaulas no plano para estudo posterior, sem recálculo automático. |
| O estudante marca a prova de A como realizada e sincroniza as microaulas | Preservar a conclusão da prova de A, manter a situação da prova de B e deixar o recálculo a critério do estudante. |
| Uma microaula concluída aparece desmarcada no portal após a entrega da fase 1 | Pedir confirmação antes de reabrir a pendência. Preservar a entrega em qualquer das escolhas. |
| O estudante escolhe **Já assisti** e sincroniza novamente com o vídeo ainda desmarcado | Manter a conclusão local sem repetir o aviso nem alterar o portal. |
| Após a confirmação local, o estudante marca o vídeo na PUCRS, sincroniza e depois desmarca de novo | Encerrar a divergência na primeira sincronização e avisar sobre a nova desmarcação na próxima. |
| O estudante escolhe **Quero assistir** e sincroniza duas vezes | Manter uma única pendência com a duração original do vídeo. |
| A primeira tentativa de importação falha | Informar que ainda não há aulas importadas e oferecer nova tentativa, sem indicar conclusão dos estudos. |
| A última sincronização bem-sucedida ocorreu às 9h e uma leitura às 12h veio incompleta | Preservar os dados das 9h e o horário exibido. Permitir consulta e recálculo com aviso de possível desatualização. |
| O portal volta e o estudante sincroniza com sucesso às 14h | Atualizar o progresso e o horário para 14h, sem duplicar microaulas nem redistribuir o plano. |
| O botão de envio desaparece no portal e o estudante ainda não registrou a entrega no Academic Hub | Manter a entrega pendente e seus alertas ativos até a confirmação manual. |
| O período de recuperação abriu | Mostrar o prazo e orientar a consulta à PUCRS, sem criar pendência automaticamente. |
| O estudante escolhe **Quero realizar** | Acompanhar a pendência até a confirmação manual ou o fim do prazo, mantendo as aulas e a avaliação original intactas. |
| O estudante escolhe **Dispensar** | Encerrar o aviso daquela recuperação sem criar pendência nem repetir o lembrete. |

## Decisões em aberto e limites

- Verificar quais dados das aulas e do progresso o portal permite ler e escolher
  a ferramenta de integração.
- Avaliar futuramente se a descrição dos projetos permite extrair os
  pré-requisitos de cada fase de forma confiável.
- Avaliar a confirmação automática de avaliações somente se o portal fornecer
  sinais confiáveis de entrega ou realização.
- Deixar para versões futuras os resumos e simulados com PDFs, o cálculo
  automático de médias e o acompanhamento de risco de reprovação.
