---
name: gerar-video-avatar-heygen
description: "Produza vídeo falado no HeyGen Video, Voice & Avatar a partir de um avatar selecionado e de um roteiro definido, com acompanhamento do render."
---

# Gerar um vídeo com apresentador no HeyGen

**Exemplo de pedido** — “Use meu avatar do HeyGen e este roteiro para gravar a abertura do onboarding.”

Use o plugin **HeyGen Video, Voice & Avatar** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Abra `find_skill` para o fluxo de vídeo com avatar. Resolva o avatar e a voz escolhidos no workspace. Para gêmeo digital privado, confira identidade e estado pronto. Preserve o roteiro literal e o idioma, salvo pedido de adaptação.
2. Para fala a partir de texto, use `get_video_voice_capabilities` e escolha o motor compatível com a voz selecionada. Em `create_video_from_avatar`, envie o ID confirmado, roteiro ou áudio e as opções de legenda e formato pedidas. Registre o ID do vídeo.
3. Acompanhe `get_video` no intervalo indicado pelo conector. Em falha, apresente o motivo retornado. Concluído o render, apresente o vídeo ou URL de reprodução e confira legenda quando solicitada. Publicação em rede social é uma ação separada.

**Se faltar acesso** — Se o avatar estiver indisponível, mantenha a identidade escolhida e entregue roteiro e orientações de cena até a conexão ou o avatar ficarem prontos.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
