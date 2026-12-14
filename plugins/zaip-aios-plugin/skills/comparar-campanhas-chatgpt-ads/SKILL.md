---
name: comparar-campanhas-chatgpt-ads
description: "Compare campanhas de ChatGPT Ads por gasto, cliques e eficiência no mesmo período para orientar uma decisão de mídia."
---

# Comparar campanhas no ChatGPT Ads Manager

**Exemplo de pedido** — “Quais campanhas do ChatGPT Ads concentraram gasto com poucos cliques na última semana?”

Use o plugin **ChatGPT Ads Manager** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Resolva a conta com `list_ad_accounts` e delimite período e fuso. Para comparar toda a conta, use `get_ad_account_insights` agrupado por campanha, com `time_granularity` igual a `none`. Traga identificadores, nomes, gasto, impressões, cliques e as taxas relevantes.
2. Confira paginação e moeda. Compare CPC apenas onde existam cliques e CTR onde haja impressões. Para a tendência de uma campanha identificada, use `get_campaign_insights`. Quando a pergunta envolver totais de conversão, use `get_conversion_insights` e informe a janela de atribuição retornada.
3. Entregue uma tabela ordenada pelo critério pedido, com volume junto a cada taxa. Destaque a campanha que merece investigação e qual comparação sustentou a escolha. Informe que o gasto pode ser finalizado depois das demais métricas e, se aplicável, que conversões recentes ainda podem mudar. Alterações de orçamento pertencem a um pedido de execução.

**Se faltar acesso** — Peça o relatório exportado do ChatGPT Ads Manager com as datas da conta. Preserve a plataforma e a moeda identificadas.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
