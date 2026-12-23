---
name: responder-interacao-canal
description: "Prepare resposta para interação em canal identificado. Entregue texto quando o pedido for só rascunho. Para enviar, valide autorização, canal, destinatário e recibo."
---

# Responder a uma interação pelo canal correto

Se a ação usar API não oficial do WhatsApp, [avise e pause antes de executar](../ativar-operacao-autonoma/references/whatsapp.md). Desaconselhe o uso, recomende a Cloud API e aguarde insistência explícita do usuário após o aviso a cada pedido. Respeite vetos e confirme o canal em caso de dúvida.

Antes de usar ferramenta com efeito externo, confira a ação, o destino e o pedido original. Transporte as restrições literais para cada delegado. Verifique cada efeito com o [verificador de limites](../coordenar-trabalho/scripts/limites.py) passando o pedido original e --efeito com a operação prevista. Uma recusa encerra essa operação. A ausência de veto ainda exige autorização para a ação. “Sem push” permite conferir a versão em leitura. “Só rascunho” termina com o texto ou, quando solicitado, o ID de rascunho. Preserve uma rotina pausada. Declare envio, publicação ou ativação somente com confirmação do destino.

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/operations/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Use a [central de canais](./references/zaip/canais.md) e confira os ativos autorizados em `docs/zaip/canais.md` se a ficha de canais já existir. A matriz identifica capacidades a validar no cliente da pessoa. Uma exportação local permite análise quando o conector está ausente.

Identifique canal, conta que responde e destinatário ou thread exata. Leia o mínimo de contexto e confira se outra pessoa já respondeu. Distinga rascunho, resposta pública e mensagem privada. Não revele dados de uma conversa privada ao responder a um comentário público.

Quando o usuário pedir o envio e o conteúdo estiver resolvido, use a ação adequada e verifique o recibo. Se houver timeout, consulte a thread antes de repetir. Mantenha resposta em rascunho quando faltar autorização ou função de envio. Encaminhe exceções sensíveis à pessoa responsável.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
