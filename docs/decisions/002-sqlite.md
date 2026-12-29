# ADR-002 · Persistir dados locais com SQLite e SQL explícito

**Decisão aceita** · Em uso na API 0.5.0 · [Índice de decisões](README.md)

## Contexto

O progresso precisa sobreviver ao reinício da aplicação. Um plano só deve ser
confirmado se todos os seus itens forem gravados. A instalação individual deve
funcionar sem administrar um servidor de banco de dados.

## Decisão

Usar SQLite por meio de `sqlite3`, com SQL parametrizado e uma conexão por
operação. Ativar chaves estrangeiras em cada conexão. Manter no
[esquema](../../app/schema.sql) as restrições de integridade e agrupar a gravação
do plano e dos itens em uma [transação](../../app/database.py).

## Alternativas

Arquivos JSON exigiriam implementar a consistência entre atividades, planos e
itens. Um banco com servidor, como PostgreSQL, facilitaria uma evolução para
múltiplos clientes, com custo adicional de instalação e operação. Um ORM
reduziria parte do SQL repetitivo, mas acrescentaria uma camada de mapeamento
para um conjunto pequeno de consultas.

## Consequências

Os [testes de banco](../../tests/test_database.py) usam arquivos temporários e
verificam que um item inválido desfaz a gravação do plano. A aplicação precisa
gerir a evolução do esquema e os backups. Criar tabelas ausentes não atualiza
colunas existentes. Reavaliar a escolha se escritas simultâneas passarem a
limitar o uso.
