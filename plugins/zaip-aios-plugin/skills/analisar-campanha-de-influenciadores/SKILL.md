---
name: analisar-campanha-de-influenciadores
description: "Avalie entregas, custo e retorno por influenciador. Reconcilie links, cupons, CRM, pedidos e estornos sem duplicar conversões."
---

# Analisar campanha de influenciadores

Recupere a hipótese e as regras acordadas em `planejar-estrategia-de-influenciadores`. Analise exportações autorizadas sem dados pessoais. Limite a entrega ao diagnóstico e à recomendação interna.

1. Fixe período, fuso, moeda, janela e data de corte. Compare entregas previstas e realizadas por peça, canal e criador. Confira a aderência ao Brandbook com `aplicar-identidade-de-marca`. Separe impulsionamento de distribuição orgânica. Alcance de peças sobrepostas não prova audiência única.
2. Relacione links, cupons, leads, oportunidades e pedidos por chaves verificadas. Valide datas e exclua sinais fora da janela. Um pedido com link e cupom do mesmo criador conta uma vez. Se houver disputa entre criadores ou canais, preserve assistências e aplique a regra definida previamente. Sem regra, mostre a parcela em disputa separadamente.
3. Consolide por pedido os valores confirmados e estornos parciais ou totais até o corte. Separe pedidos pendentes e cancelados. Reconcilie totais com a fonte. Use a [conferência opcional](./scripts/atribuir.py) com o [formato de entrada](./references/entrada.md). Para cruzar canais, leve os mesmos pedidos a `analisar-midia-multicanal`.
4. Calcule o custo completo uma vez, incluindo permutas, comissões, licença e mídia. Conforme o objetivo, compare custo por peça aprovada, por oportunidade qualificada ou por cliente novo distinto com compra válida. Mostre receita atribuída após estornos e margem após campanha se os custos permitirem. Com base zero, declare a taxa indisponível. Só estime efeito incremental com comparação adequada e limitações explícitas.

Entregue por criador a decisão de renovar, ajustar, encerrar ou aguardar, com evidência, maturação e próxima revisão. Para o Brain, leve apenas aprendizados agregados a `revisar-propostas-de-memoria` e aguarde aprovação.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
