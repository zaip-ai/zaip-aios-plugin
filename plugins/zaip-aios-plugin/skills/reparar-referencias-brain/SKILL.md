---
name: reparar-referencias-brain
description: "Corrija links, leitores e testes do ZAIP Brain depois de remover ou mover arquivos. Preserve os recibos, localize versões no Git e reconstrua o índice e o grafo."
---

# Reparar referências do Brain

Comece em leitura. Se a pessoa pedir só diagnóstico, entregue evidências e a prévia sem editar, gerar arquivos ou publicar. Para excluir conteúdo ainda presente, use [Remover conteúdo do Brain](../remover-conteudo-brain/SKILL.md).

## Localizar a fonte

1. Confirme a raiz e delimite a mudança. Registre os testes que já falham, contagens e conjuntos de IDs, nós e relações antes de reparar. Investigue referências relativas, âncoras, caminhos em scripts e testes, atalhos HTML, Markdown, índices e nomes anteriores. Examine o código gerador antes de editar um artefato.
2. Execute `git log --all --follow -- CAMINHO`. Escolha uma revisão que contenha o arquivo. O commit de exclusão normalmente já não o contém. Confira o caminho na árvore da revisão, inclusive antes de renomeações. Rode `python -B .agents/brain/historico.py --arquivo CAMINHO --revisao REVISAO` na raiz. A verificação cobre links Markdown diretos e HTML simples em documentos ativos. Complete com busca textual em código e testes. Um resultado vazio não garante ausência de consumidores.
3. Valide data, origem e versão. Para um clone raso ou incompleto, informe o objeto necessário e obtenha o histórico autorizado antes de depender dele. Sem Git ou sem fonte confiável, sinalize a lacuna. Não invente documentos nem ignore testes para conseguir aprovação.

## Corrigir sem reativar versões antigas

4. Para links de uso corrente, escolha a fonte vigente, preserve âncoras válidas e confira o conteúdo de destino. Para provas históricas, use o SHA completo e caminho original. Leia os bytes com `git --no-lazy-fetch cat-file blob SHA:CAMINHO` em modo binário, valide o hash disponível e trate a falta da revisão com uma mensagem útil. Identifique os registros como históricos e mantenha-os fora do índice ativo.
5. Para um link no GitHub, confira o repositório autorizado e se o commit já chegou ao destino. Use uma URL permanente do arquivo nessa revisão. Evite URLs de branch móvel, tokens e caminhos pessoais. Não altere recibos antigos para resolver links. Adapte o leitor. Se a pessoa pedir recuperação de conteúdo atual, extraia em local isolado e compare antes de aplicar apenas os trechos autorizados.
6. Ajuste os testes para cobrir a consulta histórica sem a pasta antiga, a leitura vigente, o caminho perdido, a revisão indisponível, imagens e IDs compostos. Teste o conteúdo real das referências. Preserve os testes de integridade e a separação de contas e dados privados.

## Verificação final

- Use os comandos documentados no projeto quando existirem. Em um Brain com leitor próprio, rode `python -B scripts/brain.py validar` e sua suíte. Não suponha a existência desse leitor em todo projeto.
- Atualize o índice e a cópia afetados apenas com autorização de escrita. Preserve o modo de demonstração. Gere `python -B .agents/brain/build.py --local` somente quando o titular solicitar a incorporação dos documentos locais. Preserve HTML personalizado. Nunca publique a cópia privada.
- Abra o painel offline, confira as pesquisas e compare os conjuntos antes e depois. Exija que as pontas das conexões existam e justifique cada diferença. Valide a recuperação em cópia isolada. Reporte o que foi corrigido, quais testes passaram, limites e como desfazer a mudança pelo Git.

## Acervo 6.2

Em migrações confira os destinos em Work, preserve referências históricas e valide os vínculos antes de regenerar as projeções pelo guia migracao-work.
