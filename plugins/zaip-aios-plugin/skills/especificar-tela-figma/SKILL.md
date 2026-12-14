---
name: especificar-tela-figma
description: "Transforme um frame selecionado no Figma em uma especificação de componentes, tokens, layout e estados para desenvolvimento."
---

# Preparar a implementação de uma tela do Figma

**Exemplo de pedido** — “A partir deste frame, prepare o handoff da tela de cadastro para o time de frontend.”

Use o plugin **Figma** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Use o link do frame e identifique arquivo ou branch e nó selecionado. Para `node-id=12-34`, use `12:34`. Se a seleção estiver ambígua, peça o frame específico. Carregue a orientação nativa `figma-design-to-code` antes de `get_design_context`.
2. Leia o contexto do nó e confira a aparência com `get_screenshot`. Consulte `get_variable_defs` para variáveis disponíveis. Organize os componentes por região e compare com os componentes existentes do projeto quando houver acesso.
3. Entregue o link do frame, componentes reutilizáveis, tokens observados, regras de layout e estados demonstrados. Sinalize o que requer decisão, como erro, foco ou responsividade ausentes do arquivo. Mantenha medidas observadas e comportamento inferido identificáveis.

**Se faltar acesso** — Peça o PNG ou PDF exportado. Produza a parte visual do handoff e indique quais tokens, variantes ou constraints dependem do arquivo editável.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
