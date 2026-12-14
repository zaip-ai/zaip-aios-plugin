---
name: definir-metas-empresariais
description: "Traduza um objetivo do negócio em indicadores com prazo e fonte."
---

# Definir metas empresariais

Fixe produto, moeda, janela, valor inicial, alvo, responsável e fonte de verdade. Separe receita aprovada, líquida e recebimentos. Calcule vendas necessárias arredondando para cima pelo ticket líquido. Registre limites de margem e caixa e apresente cenário viável e restrito.

Use o [procedimento de direção e metas](../ativar-operacao-autonoma/references/operations.md) e os [limites da operação](../ativar-operacao-autonoma/references/controls.md). Respeite pedidos só de leitura ou rascunho. Antes de qualquer efeito, confirme escopo, permissão e suporte do conector. Se faltar acesso, entregue o preparo e identifique a pendência. Registre apenas evidência mínima autorizada.

Sem projeto configurado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.

## Fonte de metas

Independe de autonomia, políticas e agendamentos. Consulte `.agents/goals/goals.json`. Se ausente, não invente alvo. Para criar uma meta aprovada, preencha o [modelo](./assets/goal.json) com ID estável, métrica, unidade, valor inteiro (centavos para dinheiro), responsável, fonte, status `approved`, referência da aprovação humana e datas ISO com fuso. Início inclusivo e fim exclusivo.

Use `python -B scripts/goals.py show --project RAIZ --id ID` a partir desta skill. Para adicionar, passe o objeto JSON pelo stdin ao mesmo [script](./scripts/goals.py) com `create` em lugar de `show`. A criação é sob demanda. Preserve as demais metas. Em revisão aprovada confira a versão vigente, mantenha o histórico em memories e revalide com `show`. Mudança de finalidade ou escopo exige outro ID e nova autorização. Metas não concedem alçada.
