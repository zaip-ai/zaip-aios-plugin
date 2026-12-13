---
name: criar-imagem-produto-higgsfield
description: "Use o Higgsfield para gerar um visual de campanha a partir do produto, da referência autorizada e do formato do canal."
---

# Criar uma imagem de produto no Higgsfield

**Exemplo de pedido** — “Gere uma imagem vertical deste produto sobre uma bancada clara para um anúncio.”

Use o plugin **Higgsfield** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Converta o briefing em composição, enquadramento, iluminação e proporção. Preserve rótulo, cores e características do produto fornecido. Use uma referência cujo envio ao Higgsfield esteja autorizado. URLs de referência são importadas para a biblioteca do serviço.
2. Respeite o modelo escolhido. Na ausência de escolha, consulte `models_list` para imagem e verifique o suporte à proporção e ao tipo de referência. Com `estimate_image_cost`, estime a configuração efetiva quando houver orçamento ou pedido de cotação.
3. Para o pedido de geração, use `generate_image` com modelo, prompt e referências no objeto `params`. Use o painel nativo para acompanhar o job criado. Verifique os ajustes retornados e apresente o resultado real em seu estado atual. Quando a imagem estiver disponível, confira a fidelidade do produto e a área útil para o texto do anúncio.

**Se faltar acesso** — Entregue o prompt com referência, proporção e critérios visuais para reprodução. Identifique a imagem como pendente até existir resultado do serviço.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
