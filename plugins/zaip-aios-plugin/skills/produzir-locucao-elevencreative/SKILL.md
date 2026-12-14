---
name: produzir-locucao-elevencreative
description: "Transforme texto aprovado em uma locução no ElevenCreative, com voz adequada ao idioma e resultado reproduzível."
---

# Produzir locução com o ElevenCreative

**Exemplo de pedido** — “Gere a narração em português desta abertura, com tom calmo e pausas curtas.”

Use o plugin **ElevenCreative** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Preserve o texto aprovado e as pronúncias indicadas. Se o pedido for escrever um roteiro, entregue o texto primeiro. Para gerar áudio, use `creative_list_voices` e selecione a voz pedida ou uma opção coerente com idioma e direção.
2. Use `creative_generate_speech` com a voz e o texto. Para uma estimativa de créditos, use `estimate_only`. Guarde `flow_id` e os identificadores retornados. Uma chamada adicional de geração cria outra cobrança.
3. Acompanhe o resultado no painel nativo. Se o cliente não o renderizar, use `creative_get_flow_run_status` com os IDs da geração. Apresente o áudio ou o link do fluxo com o estado real. Confira pronúncias e duração quando o resultado puder ser ouvido ou medido.

**Se faltar acesso** — Entregue o roteiro de gravação com pausas e pronúncias e identifique a geração de áudio como pendente.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
