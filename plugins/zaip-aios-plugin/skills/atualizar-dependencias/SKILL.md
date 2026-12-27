---
name: atualizar-dependencias
description: "Planeje e faça atualização compatível de bibliotecas avaliando consumidores, arquivo de lock, alterações de API e caminho de reversão."
---

# Atualizar dependências de um projeto

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/development/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Confirme a versão usada em execução e a declarada. Identifique quem chama a API alterada e quais mudanças de comportamento atingem o projeto. Diferencie dependência direta e transitiva. Use o gerenciador e o arquivo de lock já adotados na aplicação. Com acesso somente aos arquivos, produza o plano e explicite versões que ainda precisam ser verificadas.

Isole a atualização das mudanças de funcionalidade. Execute compilação e um caso no caminho afetado quando disponíveis, além de conferir mudanças transitivas. Entregue versões anterior e final, incompatibilidades resolvidas, testes e passos para recuperar a combinação anterior sem perder alterações da pessoa.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
