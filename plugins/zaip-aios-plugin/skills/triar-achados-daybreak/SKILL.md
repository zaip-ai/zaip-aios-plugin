---
name: triar-achados-daybreak
description: "Quando a pessoa pedir Daybreak ou Codex Security Cloud, organize achados defensivos já registrados por exposição e impacto para orientar correções."
---

# Priorizar achados existentes do Daybreak

**Exemplo de pedido** — “No Daybreak, quais achados abertos deste repositório devemos corrigir primeiro?”

Use o plugin **Daybreak** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Abra o contexto do Daybreak com `defense_factory_bootstrap` e identifique o repositório e o ambiente visíveis ao usuário. Use `defense_factory_canonical_findings_list` com filtros de repositório e estado. Preserve filtros e cursor ao avançar páginas.
2. Consulte `defense_factory_canonical_findings_get` para os itens prioritários. Agrupe ocorrências do mesmo achado, confira gravidade informada, componente afetado, alcance descrito, estado e referência ao código. Separe evidência registrada de hipótese de impacto.
3. Entregue os achados priorizados com link do Daybreak, justificativa, correção defensiva sugerida e critério de aceite, como um teste de regressão ou atualização de dependência. A triagem usa as evidências existentes e preserva o estado dos achados.

**Se faltar acesso** — Peça uma exportação dos achados do repositório, de preferência com ID, estado e componente. Registre a data do recorte.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
