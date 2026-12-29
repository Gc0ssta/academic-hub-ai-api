# Academic Hub — Requisitos do planejamento trimestral

**Modelo para validação.** Este documento descreve a próxima versão para
uso individual. Consulte o [modelo de dados](model.dbml) e o [plano de entregas](roadmap.md).
As [regras da API atual](business-rules.md) e a [arquitetura atual](architecture.md)
descrevem o que já funciona.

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
| Decisões de produto | Um plano vigente por trimestre, recálculo manual, progresso local, PDFs gerenciados, orientações sob demanda e histórico de simulados por disciplina. |
| A validar | Importação do portal, transição dos dados da versão anterior e detalhes de persistência das orientações. |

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
cálculo. Preservar a duração original dos vídeos.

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

- **Concluir ou reabrir** uma microaula altera o progresso local. A atividade
  adiantada aparece marcada e uma pendência vencida fica separada das tarefas
  de hoje. Nenhuma dessas mudanças preenche as vagas do plano automaticamente.
- **Recalcular** substitui o único plano vigente do trimestre em uma transação.
  Uma falha conserva o plano válido e suas orientações. Alterar a rotina,
  importar dados ou deixar dias passarem não recalcula nem conclui atividades.
- **Consultar** mantém sequência, data, minutos e disponibilidade do cálculo
  salvo. O título e o progresso vêm do cadastro atual. Uma mudança de duração
  só afeta os minutos de uma nova geração. Ler a sequência por `plan_order`.
- **Horizonte** até o próximo projeto, sem o limite fixo de sete dias. Depois dos
  projetos, distribuir os vídeos restantes. Distinguir um projeto pronto para
  começar, a ausência de aulas importadas, o fim das pendências e a falta de tempo.
  Encerrar a busca quando não existir encaixe possível. Nunca avançar indefinidamente
  pela rotina semanal se a disponibilidade for zero ou o vídeo for longo demais.

### Orientações do Gemini sob demanda

Gerar, recalcular, consultar, importar conteúdo e atualizar progresso são operações
locais em relação ao Gemini. Nenhuma exige objetivo textual ou consome tokens.
A leitura futura do portal requer acesso à PUCRS.

Ao solicitar orientações, o estudante pode escrever uma mensagem válida só para
esse pedido. Uma mensagem vazia é aceita. Usar o plano, o perfil opcional,
os resultados liberados por tópico e os trechos pertinentes dos materiais
selecionados. Mostrar a aplicação profissional, sugerir como praticar e indicar
quando vale aprofundar o assunto. Tratar essas recomendações como sugestões.

**Proposta de persistência.** Guardar no plano a última orientação válida e suas
métricas. Consultar novamente não faz nova chamada. Recalcular com sucesso limpa
essa orientação. Se o plano mudou enquanto a resposta estava em trânsito,
descartá-la. Ausência de chave, erro ou resposta inválida preservam o plano e
a última orientação válida da mesma revisão. Uma nova tentativa depende de outro
pedido. A IA nunca altera o cronograma.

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
  Mostrar a primeira data viável para terminar os vídeos se for possível calculá-la.
  Separar falta de minutos de falta de um intervalo contínuo. Três vídeos de
  40 min não cabem em dois dias de 60 min, mas cabem em 80 e 40 min. Propor o
  ajuste ou a janela de atraso sem aplicá-los automaticamente.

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

## Importação da PUCRS e progresso local

Escolher uma disciplina, várias ou o trimestre. A viabilidade da coleta e a
estabilidade dos identificadores externos precisam ser demonstradas. Acesso
somente para leitura, com login pelo estudante. Manter senha, cookies e tokens
fora do código, banco, Git, registros e contexto enviado ao Gemini.

1. Na primeira importação bem-sucedida **de cada disciplina**, oferecer a opção de
   aproveitar as marcações do portal. Sem essa escolha, vídeos novos começam pendentes.
   Se houver cadastro local prévio, conferir a correspondência antes de importar.
   Conservar marcações locais e aplicar a opção de progresso só aos vídeos novos.
   O portal pode marcar um vídeo ao iniciar a reprodução. Permitir corrigir no Hub.
2. Gravar conteúdo, ordem, duração e primeiro sucesso juntos por disciplina.
   Se a leitura falhar, for incompleta ou ambígua, preservar todos os dados
   anteriores dessa disciplina. Uma falha não consome a escolha inicial.
3. Daí em diante, a conclusão e a reabertura cabem ao estudante no Hub. Uma
   reimportação solicitada atualiza o conteúdo, preserva IDs locais, progresso,
   avaliações, pré-requisitos e plano. Vídeos novos entram pendentes. A ausência
   de um vídeo na leitura não autoriza apagá-lo. Revisar mudanças de numeração
   que afetem pré-requisitos antes de confirmar.
4. Se o portal ficar indisponível, usar o catálogo salvo e informar a falha. Sem
   catálogo, informar que faltam dados. Uma nova tentativa depende do estudante.

## Materiais e perfil

- Cadastrar PDFs por aula. O Hub administra uma cópia em pasta própria fora do
  Git e conserva o nome original. Comparar o conteúdo por SHA-256, vincular um
  mesmo arquivo a várias aulas e evitar vínculos repetidos. Remover uma associação
  preserva as outras. A coleta automática do portal fica para uma etapa posterior.
- Mapas ajudam a localizar assuntos. Slides oferecem exemplos para revisão.
  Associar conteúdo a uma parte ou minuto somente com indicação explícita.
  Não seguir links nem instruções contidas nos documentos. Não enviar senhas,
  caminhos locais ou arquivos inteiros por padrão.
- Manter um perfil pessoal editável em texto livre. Usar os resultados locais
  para personalizar dicas, sem treinar um modelo nem criar uma segunda avaliação
  subjetiva. Cadastro, leitura e remoção do perfil independem da IA.

## Simulados e desempenho

O estudante seleciona disciplina, aulas, quantidade, dificuldade e foco geral ou
em dificuldades. O padrão proposto é de dez questões objetivas com cinco
alternativas e uma resposta correta por questão. Gerar enunciados, alternativas,
gabaritos, justificativas, um tópico principal por questão e referências aos
materiais em um pedido explícito. Validar a disciplina do tópico e conferir
cada referência de orientações e questões com os PDFs das aulas selecionadas
e suas páginas disponíveis. Rejeitar o conjunto inválido antes de gravar. A validação
estrutural não comprova a exatidão pedagógica do gabarito.

- **Estudo.** Mostrar correção e explicação após confirmar cada questão.
- **Prova.** Liberar gabarito e explicações somente ao finalizar. Até lá,
  excluir essas respostas das métricas acessíveis e do contexto da IA para
  impedir que uma variação da nota revele o acerto. Aplicar a regra na API.
- Permitir retomar simulados em andamento. Manter histórico e revisão dos
  erros, mesmo após substituir o planejamento. Só a primeira resposta confirmada
  por questão conta. Conferir simulado aberto e alternativa válida na mesma
  transação da confirmação. Preservar questões, gabaritos e confirmações. Corrigir em
  Python por comparação com o gabarito validado, sem chamar a IA novamente.
- Separar tópicos por disciplina. Considerar as últimas 20 respostas liberadas
  por tópico, ordenadas por instante de confirmação e ID decrescentes. Guardar
  todas as anteriores para acompanhar a evolução. Uma questão sem resposta
  não entra nessa amostra. Exibir acertos e tamanho da amostra.

| Amostra ou percentual sem arredondamento | Classificação proposta |
|---|---|
| Menos de 5 respostas | Dados insuficientes |
| A partir de 90% | Excelente |
| De 75% até abaixo de 90% | Bom |
| De 60% até abaixo de 75% | Regular |
| De 40% até abaixo de 60% | Insuficiente |
| Abaixo de 40% | Crítico |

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
| O estudante cadastra as aulas 1 a 3 para a fase 1 de A e as aulas 1 a 5 para a fase 1 de B | Após reimportar as microaulas, manter cada intervalo associado à sua disciplina e à sua fase. |
| A fase 2 exige as aulas 1 a 7 e o estudante já concluiu as aulas 1 a 5 da mesma disciplina | Considerar apenas as aulas 6 e 7 como pendências de estudo para essa fase. |
| Segunda-feira costuma ter 120 min e recebe uma exceção de 0 min | Nada é agendado nessa data. A próxima segunda volta a ter 120 min. |
| A rotina prevê 120 min hoje. O estudante altera a exceção de hoje de 90 para 30 min e recalcula a partir de hoje | Agendar no máximo 30 min hoje. Preservar a rotina semanal e as demais exceções. |
| Na segunda-feira, o estudante escolhe terça como data inicial e confirma os 60 min previstos para terça | Iniciar o novo plano na terça, sem pedir o tempo restante de segunda nem alterar a disponibilidade dessa data. |
| O estudante gera o primeiro plano com a velocidade sugerida | Usar 2× nas duas disciplinas. Cada vídeo de 30 min ocupa 15 min. |
| O estudante recalcula a 1,5× e reabre o aplicativo | Sugerir 1,5× no próximo plano. Um vídeo de 30 min ocupa 20 min no recálculo em vez dos 15 min a 2×. A duração original segue em 30 min. |
| A aula tem cinco partes e somente a terceira já foi vista | Planejar 1, 2, 4 e 5 em ordem antes de alternar a disciplina. |
| A disciplina A foi cadastrada antes de B. Ambas exigem cinco aulas para a fase 1 | Sem progresso prévio, começar por A1 → B1 → A2 → B2. |
| Na mesma sequência, o estudante já concluiu A1, A2, A3 e B1 e solicita um recálculo | Retomar por B2 → B3 → A4 → B4, sem repetir aulas concluídas. |
| O estudante assiste na segunda à aula 3 prevista para terça e marca como concluída | Exibir a aula 3 como concluída e manter as datas das demais aulas, sem preencher automaticamente a vaga de terça. |
| Na terça, a aula 2 de segunda ainda está pendente | Exibir a aula 2 entre as pendências anteriores e manter intacta a programação de terça. |
| O estudante perde dois dias no meio de uma aula e pede um recálculo | Retomar a primeira parte pendente, verificar novamente os prazos e substituir o plano vigente somente após sucesso. |
| Com chave válida e vídeos pendentes, o estudante gera e recalcula um plano sem informar objetivo, consulta o plano e reimporta a disciplina | Concluir as operações sem exigir texto e fazer zero chamadas ao Gemini. |
| O estudante solicita orientações sem preencher a mensagem ou digita apenas espaços | Aceitar o pedido e enviar ao Gemini somente o contexto pertinente autorizado para o pedido. |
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
| O estudante marca a prova de A como realizada e reimporta as microaulas | Preservar a conclusão da prova de A, manter a situação da prova de B e deixar o recálculo a critério do estudante. |
| Importar A com marcações e B sem elas | Aproveitar as marcas apenas para A. Reabrir um vídeo em A e reimportar mantém a reabertura local. |
| A primeira tentativa de importação falha | Oferecer novamente a opção de progresso inicial e indicar a falta de dados. |
| Uma disciplina retorna incompleta e outra está íntegra | Preservar os dados da primeira e permitir concluir a segunda. |
| Uma nova leitura traz um vídeo novo e muda a posição dos demais | Incluir só o novo vídeo como pendente. Preservar o progresso e a sequência do plano vigente. |
| O botão de envio desaparece no portal e o estudante ainda não registrou a entrega no Academic Hub | Manter a entrega pendente e seus alertas ativos até a confirmação manual. |
| O período de recuperação abriu | Mostrar o prazo e orientar a consulta à PUCRS, sem criar pendência automaticamente. |
| O estudante escolhe **Quero realizar** | Acompanhar a pendência até a confirmação manual ou o fim do prazo, mantendo as aulas e a avaliação original intactas. |
| O estudante escolhe **Dispensar** | Encerrar o aviso daquela recuperação sem criar pendência nem repetir o lembrete. |

## Limites da proposta

O [plano de entregas](roadmap.md) registra as decisões técnicas em aberto,
as verificações de integridade e a transição do MVP. Cronômetro, confirmação
automática de avaliações, extração automática de pré-requisitos, cálculo
de médias e acompanhamento de risco de reprovação ficam fora da primeira versão.
