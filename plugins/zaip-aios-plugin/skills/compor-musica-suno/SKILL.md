---
name: compor-musica-suno
description: "Gere uma música original no Suno com letra ou direção musical e apresente as versões retornadas para escolha."
---

# Compor uma música de campanha no Suno

**Exemplo de pedido** — “Crie uma música alegre em português para a abertura da campanha, com este refrão.”

Use o plugin **Suno** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Determine se o pedido é uma faixa instrumental, uma canção com letra fornecida ou apenas uma ideia de letra. Extraia ocasião, clima, instrumentação e idioma. Preserve o refrão escolhido. Para um pedido só de composição textual, entregue a letra no chat.
2. Para gerar áudio, use `audio_create`. Use o modo simples com `description` para criação livre, ou o modo personalizado com `lyrics`, `style` e `title` para a letra definida. Marque `instrumental` quando pertinente. Um pedido de várias versões pode consumir créditos adicionais; aproveite primeiro os clipes da geração solicitada.
3. Passe todos os IDs retornados à mesma chamada de `audio_wait`. Se continuarem pendentes, acompanhe os mesmos IDs. Apresente os players ou links devolvidos e identifique versões em streaming ou concluídas. Avalie sonoridade e aderência somente após ouvir ou obter análise dos clipes.

**Se faltar acesso** — Entregue letra, estrutura das seções e direção musical para o Suno. Identifique a gravação como pendente.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
