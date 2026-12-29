# Academic Hub AI · Arquitetura proposta e entregas

[Requisitos](requirements.md) · [Modelo DBML](model.dbml) · [API atual](architecture.md) ·
[Decisões de arquitetura](decisions/README.md)

**Marco 1 implementado na API 0.6.0.** O objetivo do primeiro uso diário é
abrir o dia, saber quais vídeos cabem e conferir o prazo do próximo projeto
mesmo sem acesso ao portal ou ao Gemini. O planejamento é a primeira prioridade.

## O que existe e o que muda

A API 0.6.0 mantém `activities`, `study_plans` e `plan_items` e acrescenta
`weekly_availability` e `availability_exceptions` ao [esquema](../app/schema.sql).
A [consulta por período](../app/availability_api.py) retorna a disponibilidade
calculada. Criar um plano ainda exige objetivo e até sete dias explícitos,
tenta gerar orientações e mantém planos anteriores. A leitura ordena pela
posição atual da atividade.

A evolução mantém um monólito modular. Uma aplicação FastAPI recebe as entradas,
Pydantic valida os formatos, funções Python calculam o cronograma e os serviços
gravam operações completas em SQLite usando `sqlite3` e SQL parametrizado.
O portal e o Gemini ficam nas bordas. Separar responsabilidades à medida que
surgirem, sem criar um serviço ou arquivo obrigatório por tabela.

| Área proposta | Tabelas | Responsabilidade |
|---|---|---|
| Acadêmico | `terms`, `subjects`, `lessons`, `micro_lessons` | Identidade, ordem e conclusão local |
| Disponibilidade | `weekly_availability`, `availability_exceptions` | Sete dias e substituições por data |
| Avaliações | `assessments`, `term_periods`, `assessment_period_overrides` | Situação individual e calendário compartilhado com exceções |
| Planejamento | `study_plans`, `plan_items` | Plano vigente, sequência e tempo reservado |
| Materiais | `materials`, `lesson_materials` | Cópia local única e associações por aula |
| Perfil | `user_profile` | Texto livre opcional para uso individual |
| Competências | `topics` | Tópicos por disciplina |
| Simulados | `quizzes`, `questions`, `question_results` | Questões, gabaritos, respostas e histórico independente |

As 18 tabelas representam o destino da evolução. Os vínculos permanentes usam
chaves estrangeiras. O calendário efetivo, a rotina aplicada e o desempenho
resultam de cálculos. O perfil único pode ser consultado sem chave de usuário
em todas as tabelas.

### Relações do modelo proposto

O diagrama mostra os vínculos por chave estrangeira. Na ponta de cada linha,
o círculo permite zero ocorrências, a barra representa uma e a bifurcação
permite várias. Um trimestre pode ter até um plano vigente e esse plano pode
conter vários itens.

```mermaid
erDiagram
    terms ||--o{ subjects : agrupa
    terms ||--o{ term_periods : define
    terms ||--o| study_plans : possui
    study_plans ||--o{ plan_items : distribui
    subjects ||--o{ assessments : inclui
    assessments ||--o{ assessment_period_overrides : admite
    subjects ||--o{ lessons : organiza
    lessons ||--o{ micro_lessons : divide
    micro_lessons ||--o{ plan_items : integra
    lessons ||--o{ lesson_materials : utiliza
    materials ||--o{ lesson_materials : aparece
    subjects ||--o{ topics : abrange
    subjects ||--o{ quizzes : oferece
    quizzes ||--o{ questions : inclui
    topics ||--o{ questions : classifica
    questions ||--o| question_results : recebe
```

As outras três tabelas são configurações individuais. A aplicação consulta
`weekly_availability` e `availability_exceptions` para calcular o tempo de cada
dia e usa `user_profile` para personalizar orientações.

## Sequência de entregas sugerida

Os cortes abaixo são marcos de validação. A implementação de cada um depende da
validação do anterior. A numeração indica ordem de trabalho, sem reservar versões da API.

| Marco | Inclui | Critério para avançar |
|---|---|---|
| 1 · Disponibilidade · entregue | [Rotina e exceções em SQLite](../README.md#disponibilidade-semanal) | Após reiniciar, uma segunda com exceção de zero continua livre. Ao remover a exceção, voltam os minutos padrão. |
| 2 · Trimestre local | Disciplinas, aulas, vídeos, progresso, calendário manual, fases e prova. Proposta de entrada inicial por lote local revisado. | Cadastrar duas disciplinas sem o portal, ajustar um prazo sem afetar a outra e reaproveitar aulas entre fases. |
| 3 · Primeiro uso diário | Gerar, consultar e substituir o plano. Mostrar pendências, prazos e alternativas. Confirmar entregas, provas e recuperações. | Planejar mais de sete dias, parar no primeiro projeto e sinalizar o que não cabe. Adiantar um vídeo sem deslocar o dia seguinte. Recalcular sem chave de IA. |
| 4 · Entrada pelo portal | Validar a leitura e a estabilidade dos IDs em uma disciplina antes de automatizar o trimestre. | Primeira importação opcional de marcas por disciplina. Uma segunda importação preserva progresso local e uma leitura incompleta não corrompe o catálogo. |
| 5 · Materiais e orientação | PDFs locais, perfil livre, dicas personalizadas sob demanda e referências de páginas. | Reabrir material e orientação sem nova chamada. Falha de IA não afeta o cronograma. |
| 6 · Simulados e desempenho | Estudos e provas, retomada, histórico por tópico e revisão de erros. | Confirmar uma vez, ocultar correção de prova em andamento e calcular a janela de 20 sem apagar resultados antigos. |
| 7 · Automação opcional | Incorporar PDFs pela mesma rotina de cadastro. Avaliar posteriormente leitura assistida do calendário. | Não duplicar arquivos já cadastrados. Confirmar datas extraídas antes de gravar. |

O marco 4 depende da viabilidade do portal. Se ficar bloqueado, os marcos 5 e 6
podem usar material local. O marco 3 é a primeira versão de uso diário proposta.
Uma interface gráfica completa fica fora deste desenho.

### Primeiro recorte de implementação

1. Definir o contrato de leitura e substituição da semana completa, com dias
   de 0 a 6 e minutos entre 0 e 1.440. Semana incompleta deve pedir configuração.
2. Salvar os sete dias em uma transação e oferecer cadastro, substituição e
   remoção de uma exceção identificada pela data.
3. Consultar um período inclusivo usando `gerar_disponibilidades_periodo`.
   Uma exceção de zero substitui a rotina. Não gravar o resultado calculado
   como uma nova rotina.
4. Usar SQLite temporário para testar reinício, atualização parcial rejeitada,
   datas inválidas e restauração do padrão. Manter a API de atividades funcional.

## Revisão de integridade e simplificações

### Limites da persistência

- Ativar chaves estrangeiras em cada conexão. O banco garante unicidade de
  posição por pai, de um plano por trimestre e de uma resposta por questão.
  A aplicação também verifica que o vídeo pertence ao trimestre do plano e
  o tópico à disciplina do simulado. Duas chaves estrangeiras separadas
  permitem misturar pais diferentes se essas verificações forem omitidas.
- Guardar quantidades e datas reais. Usar JSON apenas para conjuntos lidos
  juntos, como dias usados no cálculo, alternativas e referências de fontes.
  Validar a estrutura e os limites antes de gravar. Não guardar uma coluna de
  nota, cor, porcentagem ou acerto que possa discordar das respostas.
- Calcular o calendário pela combinação de trimestre, tipo e período.
  A exceção da avaliação substitui apenas aquela janela. Validar datas reais
  no formato ISO e intervalos inclusivos. Usar horário de Brasília nos prazos.
- O primeiro sucesso de importação é por disciplina. Uma falha permite tentar
  de novo. Uma turma ainda sem conteúdo não equivale a estudos concluídos.
  IDs externos nulos acomodam a proposta de lote local. Vincular o lote ao
  portal exige confirmação quando a identidade não for segura. Nunca usar
  apenas título ou posição. Se já houver progresso local, protegê-lo.
- Tratar PDFs como dados. Conferir tipo, tamanho e integridade. Copiar para
  área temporária, verificar o hash, concluir o armazenamento e registrar os
  vínculos. Em falha, reconciliar arquivos órfãos antes de apagar qualquer
  cópia. A transação SQL não desfaz operações no disco. O backup inclui banco
  e pasta de materiais, sempre fora do Git.

### Plano, orientação e concorrência

Carregar a rotina e o progresso, gerar uma sequência com as aulas completas e
encaixar vídeos inteiros. Se não houver data possível, explicar o impedimento
sem inventar previsão. Avaliar os prazos de ambas as disciplinas também quando
a sequência detalhada terminar no primeiro projeto. Preservar a distinção entre
tempo livre para projetos e uma estimativa de trabalho que o sistema não possui.

**Solução proposta.** Atualizar a mesma linha do trimestre, incrementar
`revision`, substituir todos os itens e invalidar a orientação anterior em uma
transação. Se a gravação falhar, desfazer a operação inteira. Ler títulos e
progresso atuais sem alterar a sequência gravada.

Ao solicitar orientação, ler o ID e a revisão, fechar a operação de banco e só
então chamar o Gemini. Salvar uma resposta válida apenas se ID e revisão ainda
coincidirem. Se nenhuma linha corresponder, descartar a resposta atrasada.
O mesmo cuidado vale ao repetir um pedido ainda em andamento. Proposta inicial
de um pedido de orientação por vez por plano.

Limitar o contexto aos dados selecionados. Nunca incluir segredos ou caminhos
locais. Validar IDs, páginas, estrutura e limites antes de exibir sugestões.
Registrar modelo, latência em milissegundos e tokens de entrada e saída quando
informados. Usar nulo para uma métrica ausente. A checagem estrutural não prova
correção factual. Evitar gravar prompts, respostas brutas ou erros sensíveis em logs.

### Integridade dos simulados

- Gravar o simulado e suas questões juntos. Conferir quantidade de alternativas,
  letras distintas, uma resposta correta válida e referências a documentos e
  páginas efetivamente selecionados. Preservar os enunciados e gabaritos originais.
- Conferir simulado aberto e alternativa válida na transação de confirmação. A primeira
  confirmação é uma inserção única. Nunca substituir uma resposta já confirmada.
  Ao retomar, carregar questões e confirmações já salvas.
- No modo estudo, divulgar a correção só da questão confirmada. Em prova,
  ocultar a correção também dos relatórios e do contexto da IA até finalizar.
  Filtrar resultados liberados antes de ordenar e limitar a janela por tópico.
- A identidade do tópico é local à disciplina daquele trimestre. Normalizar a
  grafia antes do cadastro. Revisar possíveis sinônimos antes de criar outro
  tópico. A nota mede desempenho na amostra e não certifica domínio profissional.

## Cenários críticos para a implementação

| Caso | Resultado esperado |
|---|---|
| A troca do plano falha após remover itens | Restaurar itens, revisão e orientação anteriores. |
| Chega uma orientação da revisão 2 quando o plano está na 3 | Descartar o resultado da revisão 2. |
| O cadastro muda a ordem dos vídeos depois da geração | Ordenar por `plan_items.plan_order` e preservar os minutos até recalcular. |
| Duas aulas usam um PDF idêntico com nomes diferentes | Manter um arquivo e dois vínculos. Remover um vínculo preserva o outro. |
| Uma questão de B aparece em simulado de A | Rejeitar o conjunto antes de gravar. |
| Tentar responder uma questão em branco após finalizar | Rejeitar a tentativa mesmo que ainda não exista resposta para a questão. |
| Duas confirmações simultâneas | Persistir a primeira e rejeitar a segunda. |
| Acerto, erro ou retomada durante prova | Nenhuma informação de correção ou variação de nota visível antes do encerramento. |
| Quatro respostas, cinco respostas e depois 21 no mesmo tópico | Amostra insuficiente, classificação disponível e finalmente janela das 20 mais recentes com 21 no histórico. Desempatar pelo ID. |

## Transição e decisões pendentes

- **Dados existentes.** Proposta de testar a evolução em banco separado com
  dados fictícios. Antes de migrar dados reais, testar backup e restauração
  em cópia. `activities` aceita revisões e vídeos sem aula associada. Não há
  correspondência automática segura. Preservar consultas antigas no legado até
  validar o mapeamento, a mudança dos contratos e o destino das revisões.
  Não apagar planos legados ao introduzir o plano único no novo modelo.
- **Entrada inicial.** Validar com o usuário o lote local provisório, que permite
  usar a agenda antes de concluir a leitura do portal. O formato ainda está aberto.
- **IA.** Validar a retenção de uma orientação por revisão. O histórico de
  simulados independe dessa escolha. Verificar ainda as fontes que poderão
  ser fornecidas ao modelo e os limites de contexto com materiais reais.
- **Fora da primeira entrega.** Cronômetro, notas oficiais, elegibilidade de
  recuperação, confirmação automática de entregas e automação do login.
