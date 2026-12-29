# ADR-005 · Gerenciar os PDFs em uma pasta local fora do Git

**Decisão aceita** · Implementação futura · [Índice de decisões](README.md)

## Contexto

Um PDF pode acompanhar várias aulas e aparecer com nomes diferentes. O
estudante quer poder reorganizar a pasta de downloads sem perder o acesso aos
materiais já cadastrados.

## Decisão

O Hub manterá uma cópia em pasta própria fora do repositório. O SQLite guardará
nome original, caminho relativo, tipo e identificação do conteúdo por SHA-256
em `materials`. A tabela `lesson_materials` permitirá vincular o mesmo documento
a várias aulas. O cadastro começa manualmente e poderá ser reutilizado pela
importação do portal.

## Alternativas

Guardar apenas o caminho de origem quebraria o acesso ao mover o arquivo.
Armazenar o PDF inteiro em SQLite reuniria dados e arquivos em um único backup,
ao custo de incorporar o volume dos documentos ao banco.

## Consequências

Dois arquivos idênticos em bytes compartilham uma cópia. Versões com bytes
diferentes podem ocupar espaço separado. A transação SQL não desfaz gravações
em disco. Será preciso tratar cópias interrompidas e incluir a pasta de materiais
na restauração do banco.

**Cenário de aceitação.** Vincular o mesmo PDF a duas aulas, remover o original
da pasta de downloads e desvincular a primeira aula. A segunda deve continuar
abrindo a cópia gerenciada. Ver [modelo de dados](../model.dbml).
