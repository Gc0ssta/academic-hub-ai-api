# Decisões de arquitetura

Um registro de decisão arquitetural (ADR) explica o problema, a escolha, as
alternativas e as consequências. **Aceita** indica que a escolha foi feita.
A coluna de implementação distingue o comportamento atual da evolução planejada.

| Registro | Decisão | Implementação |
|---|---|---|
| [ADR-001](001-monolito-modular.md) | Manter a API em um monólito modular | API 0.5.0 |
| [ADR-002](002-sqlite.md) | Persistir dados locais com SQLite e SQL explícito | API 0.5.0 |
| [ADR-003](003-planejamento-deterministico.md) | Calcular o cronograma em Python e usar o Gemini para orientações | API 0.5.0 |
| [ADR-004](004-progresso-local.md) | Manter o progresso local após a primeira importação | Futura |
| [ADR-005](005-materiais-locais.md) | Gerenciar os PDFs em uma pasta local fora do Git | Futura |
| [ADR-006](006-desempenho-por-topico.md) | Calcular o desempenho pelas últimas 20 respostas por tópico | Futura |
| [ADR-007](007-plano-vigente.md) | Substituir o plano vigente por trimestre apenas a pedido | Futura |

A primeira série foi registrada em 29/12/2026. Os três primeiros registros
descrevem decisões já presentes na aplicação nessa data. A [arquitetura atual](../architecture.md)
detalha o código em uso. As [entregas previstas](../roadmap.md) identificam
as propostas que ainda precisam de validação.

## Como manter os registros

Criar um ADR para uma escolha que altere limites entre componentes, contratos,
persistência ou uma regra com impacto duradouro. Usar o próximo número livre
e um nome curto. Registrar contexto, decisão, alternativas e consequências,
com um exemplo verificável ou um link para um teste.

Ao mudar de direção, escrever um novo registro e ligar os dois. Marcar o
anterior como substituído e preservar a justificativa original. Ao entregar
uma decisão, atualizar a situação no índice e incluir a evidência no registro.
