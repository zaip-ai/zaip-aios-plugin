---
name: corrigir-codificacao-texto
description: "Investigue acentos corrompidos, BOM ou mojibake em arquivos locais e faça uma conversão verificável preservando o conteúdo."
---

# Corrigir codificação de texto

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/technology/development/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Identifique em qual fronteira o texto se altera, comparando bytes de origem, leitura e exibição. Use uma palavra conhecida da própria fonte para diferenciar conteúdo corrompido de erro de renderização. Confira codificação, BOM e quebras de linha esperadas pelo consumidor. Se a origem for ambígua, preserve os bytes e registre alternativas.

Ao aplicar a correção, restrinja-a aos arquivos demonstrados. Reabra com o leitor real e confira acentos, quebras e caracteres que não faziam parte do sintoma. Em processamento em lote, teste amostra representativa e idempotência. Entregue o diagnóstico e os arquivos alterados, sem normalizar material alheio ao pedido.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
