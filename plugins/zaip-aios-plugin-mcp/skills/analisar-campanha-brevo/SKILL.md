---
name: analisar-campanha-brevo
description: "Analise uma campanha de e-mail enviada pelo Brevo para identificar entrega, engajamento e o link que mais atraiu cliques."
---

# Medir o resultado de um disparo no Brevo

**Exemplo de pedido** — “Qual link recebeu mais cliques no último e-mail de lançamento?”

Use o plugin **Brevo** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Localize o disparo em `email_campaign_management_get_email_campaigns` por nome, data e status. Para “último”, compare a data de envio das campanhas efetivamente enviadas. Use o ID da campanha identificada.
2. Com `email_campaign_management_get_email_campaign`, consulte as estatísticas globais e por link, excluindo o HTML quando dispensável. Diferencie destinatários, entregues, cliques totais e cliques únicos pelos campos disponíveis. Mantenha o denominador explícito ao calcular taxas.
3. Ordene os links pela medida pedida, separe links de serviço dos CTAs de conteúdo e aponte a diferença. Entregue campanha, data, contagem, taxa quando calculável e uma mudança testável para o próximo disparo. Um clique sozinho não demonstra uma venda.

**Se faltar acesso** — Peça a exportação das estatísticas da campanha, inclusive links. Identifique quais conclusões dependem dos campos ausentes.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
