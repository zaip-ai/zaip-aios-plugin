---
name: planejar-mudanca
description: Transforme um pedido de mudança em uma SPEC curta com problema, público, limites e critérios de aceite observáveis para o caminho normal e uma falha relevante.
---

# Planejar uma mudança

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/development/`, `.agents/context/technology/knowledge/architecture/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Definição de produto](./references/zaip/produto.md), [Arquitetura de software](./references/zaip/arquitetura.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Identifique quem enfrenta o problema, o que tenta fazer e o que acontece hoje. Se o pedido já trouxer essas respostas, aproveite-as. Se faltar uma decisão, explicite a hipótese que permite avançar ou pergunte pela escolha que realmente muda o resultado.

Delimite o que entra e o que fica de fora com base no pedido. Para cada comportamento importante, indique a condição inicial, a ação e o resultado que alguém consegue verificar. Inclua o caminho normal e uma falha representativa. Por exemplo, ao salvar uma preferência, o aceite pode exigir que o valor reapareça após reabrir a tela. Se a gravação falhar, a mensagem deixa a falha visível e o valor anterior continua disponível.

Use o [modelo de SPEC curta](./assets/spec-curta.md) no idioma e nível de detalhe solicitados. Só nomeie componentes depois de inspecioná-los e registre o caminho que sustenta a relação com a mudança. Com apenas um relato, descreva o comportamento e omita a seção técnica. Entregue a SPEC na conversa. Grave um arquivo somente se a pessoa pedir e respeite o destino ou a convenção documental do projeto.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
