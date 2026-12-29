# Testes e validação

[Visão geral](../README.md) · [Arquitetura](architecture.md) ·
[Regras de negócio](business-rules.md)

## Executar a suíte

Com as dependências de `requirements-dev.txt` instaladas, execute na raiz do
repositório:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
```

Os testes usam pytest, `TestClient`, bancos SQLite temporários e substituições
controladas do SDK. Não é necessário iniciar Uvicorn, configurar uma chave real
ou acessar o Gemini. O banco de uso local não é utilizado pela suíte.

## Cenários cobertos

| Arquivo | Verificações principais |
|---|---|
| `tests/test_setup.py` | Configuração, prioridade das variáveis, comando de integração e mensagens sem credenciais |
| `tests/test_api.py` | Cadastro, validação HTTP, ordenação, posição única, concorrência, conclusão e persistência |
| `tests/test_database.py` | Restrições SQL, parâmetros, chaves estrangeiras e rollback |
| `tests/test_availability.py` | Rotina semanal, exceções por data, recálculo, validação de minutos e distribuição com o planejador |
| `tests/test_availability_api.py` | Rotas de disponibilidade, semana ausente ou incompleta, datas, persistência de exceção zero, remoção e integração com planos |
| `tests/test_planner.py` | Sequência, capacidade, atividades inteiras, velocidade, progresso, datas e precisão |
| `tests/test_gemini.py` | Contexto, estrutura, IDs, métricas e falhas do provedor |
| `tests/test_study_plans.py` | Criação, recuperação, replanejamento, histórico e transações |
| `tests/test_plan_integration.py` | Rotas, cálculo, tratamento real da IA e SQLite juntos, com SDK simulado |

Os testes de integração verificam que sucesso, timeout, cota excedida, ID inventado
e falta de configuração preservam o cronograma quando a gravação funciona.
Também verificam que consultar um plano não solicita novas orientações.

O limite de 50/51 atividades é verificado sem cortar itens do plano salvo. Uma
falha provocada depois das inserções e antes do commit confirma rollback de
plano e itens, resposta `503` e preservação das atividades existentes.

## Resultados registrados

Em **29/12/2026**, a API `0.6.0` passou nos **179 testes** com Python 3.12.0
e SQLite 3.42.0. O `pip check` não detectou incompatibilidades. Os novos casos
incluem uma falha forçada no domingo para verificar que a semana inteira é
restaurada e uma consulta de 366 dias que inclui 29 de fevereiro.

Em uma verificação adicional, dois processos sucessivos do Uvicorn usaram o
mesmo banco temporário, criado com o esquema da versão 0.5.0 e dados fictícios.
O plano anterior permaneceu igual após a criação das tabelas de disponibilidade.
A exceção de 0 minuto persistiu no reinício e sua remoção restaurou os 120
minutos da rotina. A integridade do banco e as chaves estrangeiras foram
verificadas. Nenhuma dessas operações usou o Gemini real.

Em **28/12/2026**, a suíte local passou nos **145 testes** com Python 3.12.0,
incluindo 12 casos de disponibilidade. O `pip check` não detectou incompatibilidades.
Essa execução usou o SDK simulado.

Validações realizadas em **29/11/2026**, na API `0.5.0`, com Python 3.12.0:

| Verificação | Resultado |
|---|---|
| Suíte automatizada | **133 testes aprovados em 3,88 segundos** no ambiente de validação |
| Dependências | `pip check` sem incompatibilidades detectadas |
| HTTP com Uvicorn | Documentação, OpenAPI, cadastro `201`, conflito `409`, duração inválida `422`, planejamento sem chave, conclusão e replanejamento |
| Reinício do processo | Recuperação do histórico e do progresso persistidos |
| Integração externa via aplicação | Plano salvo com `201`, `ai.status: available`, consulta e recuperação após reabertura |

A verificação HTTP usou porta e banco temporários, sem chave real ou chamada ao
Google. A integração externa foi uma execução separada, também com banco
temporário e dados fictícios:

- Modelo: `gemini-3.5-flash-lite`.
- Vídeo de 30 minutos planejado em 15 minutos, com velocidade 2×.
- 269 tokens de entrada e 107 tokens de candidatos de saída.
- Aproximadamente 2,1 segundos na interação e validação da resposta.

Esses números descrevem uma execução, não um benchmark, custo total ou garantia
de disponibilidade. São registros de validação, não resultados atualizados
automaticamente por CI.

## Verificação manual

Para testar a [disponibilidade semanal](../README.md#disponibilidade-semanal),
use um banco de teste. Reinicie a API depois de definir a exceção e antes de
removê-la. Consulte as duas segundas-feiras antes e depois da remoção.

O [exemplo de uso](../README.md#uso) e os [pedidos HTTP](../examples/requests.http)
cobrem cadastro, geração, consulta e progresso. Ao concluir uma atividade e gerar
outro plano, confirme que o novo exclui a concluída e que o anterior permanece
igual, inclusive após reiniciar o servidor.

Para testar somente o acesso ao Gemini:

```powershell
.\.venv\Scripts\python.exe -m app.check_gemini
```

Esse comando faz uma chamada externa real e pode consumir a cota da conta.
Seus códigos de saída são `0` para sucesso, `1` para falha de chamada/resposta e
`2` para configuração inválida tratada pelo comando. Eles não são códigos HTTP.

## Alcance das evidências

Mocks permitem reproduzir falhas e testar regras locais, mas não validam a chave
ou a disponibilidade atual do provedor. Uma chamada externa bem-sucedida comprova
acesso apenas naquele momento.

Não foram medidos percentual de cobertura, carga, escalabilidade ou qualidade
pedagógica sistemática das orientações. Também não há auditoria completa de
segurança, teste exaustivo de prompt injection ou pipeline remoto de CI.
`pip check` verifica consistência de dependências, não vulnerabilidades.
