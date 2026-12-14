---
name: investigar-qualidade-com-data
description: "Use o plugin Data para avaliar qualidade de uma planilha, tabela ou exportação antes de calcular um indicador de negócio."
---

# Verificar se uma base sustenta um indicador

Em investigações difíceis ou tarefas longas, siga o [guia de esforço máximo e modo persistente sob demanda](../coordenar-trabalho/references/persistencia.md). Mantenha período, unidade e denominador constantes. Teste duplicatas, ausências e junções por lote até reconciliar a diferença ou identificar a fonte que falta. Evite repetir consultas dispendiosas sem hipótese nova.

**Exemplo de pedido** — “Posso usar este CSV para medir a conversão semanal de leads em vendas?”

Use o plugin **Data** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Acione o método `analyze-data-quality` do plugin Data. Identifique decisão, métrica, período, unidade de cada linha e campos de junção. Use a fonte conectada ou o arquivo fornecido conforme os recursos do cliente.
2. Calcule quantos registros perderiam a chave, quantas chaves se repetem e quantas datas ou etapas estão ausentes. Antes de cruzar tabelas, confira a multiplicidade das chaves e conte registros antes e depois. Para conversão, confira se numerador e denominador descrevem a mesma população e janela.
3. Mostre contagem afetada por problema e o impacto no indicador. Quando possível, recalcule com uma regra de deduplicação explícita e compare. Entregue a decisão de uso da base, o cálculo reproduzível e a principal ressalva de cobertura.

**Se faltar acesso** — Use os dados anexados para os cálculos que o cliente permitir. Se houver apenas uma amostra, descreva seu tamanho e reserve conclusões sobre o conjunto completo.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
