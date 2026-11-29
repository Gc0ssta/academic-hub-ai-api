# Academic Hub AI

Planejador de estudos para um estudante, em desenvolvimento. Python calculará
o cronograma; Gemini produzirá orientações sobre esse plano. O orçamento total
é de **180 minutos de implementação**, com validação do usuário entre entregas.

## Entrega atual: etapa 1

Repositório Git e ambiente virtual próprios, configuração protegida, SDK oficial
do Gemini e comando de teste real preparados. **Chamada real validada pelo usuário
em 29/11/2026**, executando `python -m app.check_gemini` no ambiente virtual local.
O usuário informou a mensagem de sucesso e uma orientação textual recebida do
Gemini. A credencial foi configurada localmente e não foi compartilhada no chat.
Os testes automatizados usam respostas simuladas; a evidência de acesso real
é essa execução manual, separada dos oito testes locais.

FastAPI, SQLite, cadastro e distribuição diária pertencem às próximas etapas.
Não há servidor HTTP para iniciar nesta entrega. Nenhum arquivo do Academic Hub
original é importado, alterado ou necessário para executar este projeto.

## Preparação no Windows / PowerShell

Python usado nesta entrega: **3.12.0**. Abra o terminal nesta pasta:

```powershell
Set-Location G:\DEV\academic-hub-ai-api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

O ambiente `.venv` já foi criado nesta máquina. Os dois últimos comandos servem
para reproduzir a preparação em outro computador. Não é necessário ativar o
ambiente nem alterar a política de execução do PowerShell.

## Configure sua chave Gemini

1. Abra a [página de chaves do Google AI Studio](https://aistudio.google.com/apikey)
   e entre com sua conta Google. Revise e aceite os termos se concordar.
2. Use a chave do projeto criado pelo AI Studio ou escolha **Create API key**
   para criar uma chave em um projeto seu. Projeto, aqui, é o agrupamento de
   permissões e cotas no Google; não é esta pasta Git.
3. Confira se a conta/projeto possui acesso ao nível gratuito e ao modelo escolhido.
   Alguns projetos exigem verificação. Não é necessário habilitar cobrança para
   seguir este guia; se a interface exigir pagamento, interrompa e informe apenas
   a mensagem, sem credenciais. Consulte [chaves](https://ai.google.dev/gemini-api/docs/api-key)
   e [cotas e preços](https://ai.google.dev/gemini-api/docs/pricing).
4. Prepare um arquivo local (o comando preserva um `.env` que já exista):

   ```powershell
   if (-not (Test-Path .env)) { Copy-Item .env.example .env }
   notepad .env
   ```

5. No editor, cole sua chave depois de `GEMINI_API_KEY=` e salve. Não coloque a
   chave em `.env.example`, comandos do terminal, capturas de tela ou no chat.
   O `.env` contém texto simples: mantenha-o privado. Ele está ignorado pelo Git.
6. Execute o teste real:

   ```powershell
   .\.venv\Scripts\python.exe -m app.check_gemini
   ```

O comando envia uma solicitação fictícia de uma frase de orientação ao Google.
Só apresenta sucesso se receber texto. A frase varia. Há limite de 256 tokens
de saída, timeout de 30 segundos por requisição e nenhuma repetição automática.
Cada execução manual solicita uma nova resposta e consome a cota do projeto.

O modelo configurável é `gemini-3.5-flash-lite`, listado na documentação oficial
consultada em 28/11/2026. O acesso efetivo depende da conta; em uma nova instalação,
confirme-o pela chamada real. Se necessário, altere somente `GEMINI_MODEL` no `.env` usando
um identificador disponível para sua conta na [lista oficial](https://ai.google.dev/gemini-api/docs/models).

Variáveis `GEMINI_API_KEY` e `GEMINI_MODEL` já definidas no processo têm prioridade
sobre o arquivo. A chave é passada explicitamente ao SDK; não usamos uma
`GOOGLE_API_KEY` de outro projeto por engano.

| Resultado | Como proceder |
|---|---|
| Chave ausente; saída 2 | Preencha o `.env` local. Nenhuma chamada foi feita. |
| Acesso recusado; saída 1 | Confira chave, projeto e permissões no AI Studio. |
| Modelo indisponível; saída 1 | Confira o identificador e o acesso da conta. |
| Limite de uso; saída 1 | Confira a cota e aguarde; não habilite cobrança automaticamente. |
| Falha de conexão; saída 1 | Confira internet/dependências e tente mais tarde. |
| Resposta sem texto; saída 1 | Ainda não é sucesso; tente novamente depois. |
| Chamada concluída; saída 0 | Conexão real validada; leia a orientação retornada. |

Se uma chave vazar, revogue-a no AI Studio e gere outra. Apagar a linha de um
commit não remove a credencial do histórico.

## Entenda o caminho da chamada

- **API** é uma interface para um programa solicitar algo a outro. Nesta etapa,
  nosso Python é o cliente e o Gemini é o serviço externo.
- **Chave** identifica e autoriza o acesso ao projeto Google e à sua cota.
- **SDK** é a biblioteca oficial `google-genai`, que monta a comunicação HTTP.
- **Requisição** contém o modelo e a instrução; a **resposta** traz o texto gerado.
- **Token** é uma unidade de texto processada pelo modelo; não equivale
  necessariamente a uma palavra.
- **Ambiente virtual** separa as bibliotecas deste projeto das do Academic Hub.
- **Commit** registra uma entrega no histórico local. Publicar no GitHub é outra operação.

O arquivo `app/config.py` lê a configuração. `app/check_gemini.py` faz a chamada.
A futura FastAPI receberá pedidos do usuário; o Gemini continuará sendo uma API
externa consultada pelo nosso código. Orientações geradas exigem leitura crítica.

## Verificação local, sem gastar chamadas

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
git check-ignore .env .venv/ exemplo.sqlite3
git status --short
```

Os testes verificam falta de chave, prioridade da configuração, respostas vazias
e mensagens de falha sem exposição da credencial. Respostas simuladas existem
somente nos testes. O comando manual não tem modo simulado.

## Recorte aprovado e referência original

Referência consultada somente para leitura:
[Academic Hub, revisão ee0155b](https://github.com/Gc0ssta/academic-hub-api/tree/ee0155b4c1a985f300082193b19793244131dd70).
Foram consultados README, requisitos em `docs/levantamento-inicial.md`, regras e
backlog em `docs/backlog-terminal.md`, cálculos, planejamento, progresso,
dependências de desenvolvimento e testes de planejamento. Nenhum código do
original foi copiado nesta etapa; as regras servirão de referência para funções futuras.

O MVP preservará duração original, conclusão separada, IDs estáveis, velocidade
apenas nos vídeos, atividades inteiras, capacidade diária e sequência sem saltos.
A distribuição diária ainda não está implementada no original consultado.

Simplificações aprovadas: atividades de vídeo/revisão com ordem informada pelo
usuário e disponibilidade por data, em até sete dias. Sem hierarquia de aulas
neste recorte, o usuário deverá colocar revisões depois dos vídeos na sequência;
não haverá inferência automática desses vínculos. Alternância de disciplinas,
projetos, provas, prazos, antecipação, rotina semanal e controle de minutos já
consumidos hoje ficam fora do MVP. A passagem de um dia não conclui atividades.

Arquitetura planejada: FastAPI → validação Pydantic → SQLite com SQL explícito →
planejador Python → Gemini → validação da resposta → persistência.
Tabelas: `activities`, `study_plans`, `plan_items`, com chaves estrangeiras,
consultas parametrizadas e transação para plano e itens. Em falha da IA, o plano
calculado continuará disponível, com indisponibilidade das orientações explícita.
O MVP será local, sem autenticação nem publicação aberta.

## Próximas entregas — aguardar validação entre etapas

| Etapa | Orçamento planejado | Entrega |
|---|---:|---|
| 1 — atual | 15 min | Ambiente, configuração e validação real do Gemini |
| 2 | 25 min | FastAPI, modelos Pydantic e primeiras rotas |
| 3 | 30 min | SQLite: cadastrar, consultar e concluir atividades |
| 4 | 30 min | Distribuição diária e testes das regras |
| 5 | 30 min | Contexto, resposta estruturada e tratamento de falhas do Gemini |
| 6 | 25 min | Testes essenciais da API e persistência |
| 7 | 25 min | Fluxo manual completo, exemplos e revisão final |

A validação técnica da etapa 1 foi concluída com a chamada real relatada pelo
usuário em 29/11/2026. A etapa 2 aguarda sua autorização para avançar.
Se o orçamento apertar, reduzir acabamento e métricas opcionais, preservando
Python, FastAPI, SQL, SQLite, Gemini real e testes essenciais. O tempo de espera
pela configuração/validação será separado do tempo de implementação.

Controle atualizado em 29/11/2026: para contabilização conservadora, a preparação
ocupa o bloco inicial de 15 minutos, com mais 2 minutos reservados ao registro da
validação e revisão documental; restam **no máximo 163 minutos** de implementação.
Esse débito é uma reserva de orçamento, não uma medição exata de tempo.
Verificação desta entrega: 8 testes aprovados,
dependências consistentes e arquivos locais sensíveis ignorados pelo Git.

## Documentação oficial

- [SDK Google Gen AI para Python](https://github.com/googleapis/python-genai)
- [Chaves da API Gemini](https://ai.google.dev/gemini-api/docs/api-key)
- [Modelo configurado](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite)
- [Ambientes virtuais Python](https://docs.python.org/3.12/library/venv.html)
