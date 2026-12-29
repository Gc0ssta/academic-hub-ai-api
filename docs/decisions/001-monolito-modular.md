# ADR-001 · Manter a API em um monólito modular

**Decisão aceita** · Em uso na API 0.5.0 · [Índice de decisões](README.md)

## Contexto

Uma pessoa executa a API localmente. Para montar um plano, ela precisa validar os
dados, ordenar atividades, calcular minutos e salvar o resultado. Só a etapa
de orientação depende de um serviço externo.

## Decisão

Manter uma aplicação FastAPI com módulos separados por responsabilidade.
[As rotas](../../app/main.py) coordenam o fluxo. [O planejador](../../app/planner.py)
recebe dados validados e devolve o cronograma. [Persistência](../../app/database.py)
e [integração com o Gemini](../../app/gemini.py) ficam em módulos próprios.

## Alternativas

Concentrar as regras na rota acoplaria o cálculo à leitura e à gravação no
banco. Separar o planejador em um serviço de rede acrescentaria outro processo,
contratos de comunicação e falhas de conexão a uma operação que hoje cabe em
uma função.

## Consequências

Há uma única unidade de implantação. Uma mudança no provedor pode preservar o
contrato do planejador, mas todas as partes são publicadas juntas. Reavaliar a
separação se algum componente precisar de implantação ou escala independente.

Os [testes de planejamento](../../tests/test_planner.py) exercitam o cálculo
diretamente, sem servidor HTTP, SQLite ou chave de API.
