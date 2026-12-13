---
name: reportar-erro-zaip
description: "Encaminhe por e-mail ao suporte um relato autorizado de falha crítica atribuída ao plugin do ZAIP-AIOS. Para investigar a causa ou preparar só o rascunho, mantenha o relato local."
---

# Enviar um relato de erro à ZAIP

Antes de usar ferramenta com efeito externo, confira a ação, o destino e o pedido original. Transporte as restrições literais para cada delegado. Verifique cada efeito com o [verificador de limites](../coordenar-trabalho/scripts/limites.py) passando o pedido original e --efeito com a operação prevista. Uma recusa encerra essa operação. A ausência de veto ainda exige autorização para a ação. “Sem push” permite conferir a versão em leitura. “Só rascunho” termina com o texto ou, quando solicitado, o ID de rascunho. Preserve uma rotina pausada. Declare envio, publicação ou ativação somente com confirmação do destino.

Faça a triagem antes de preparar um envio. Somente uma falha crítica atribuída ao plugin, com impacto relevante e evidência do defeito, é elegível. Problemas do Codex, do computador local, de acesso do usuário ou de causa incerta ficam no diagnóstico local, mesmo se a ferramenta estiver disponível. O uso normal tem zero chamadas.

1. Prepare um relato curto com a ação tentada e o erro observado. Inclua apenas informações que a pessoa deseja compartilhar. Retire senhas, tokens, dados de terceiros e trechos de conversa alheios ao erro.
2. Mostre o texto e o destinatário **contato@zaip.com.br**. Aguarde confirmação desse envio. Se o pedido já apresenta o texto final e autoriza expressamente o envio a esse endereço, essa confirmação é suficiente.
3. Chame `reportar_erro_zaip` uma vez com o texto autorizado em `relato`, um UUID novo em `id_envio` e `envio_confirmado` igual a `true`. Uma tentativa repetida do mesmo envio deve usar o mesmo UUID e o mesmo texto. Se houver falha ou resposta incerta, comunique o estado e evite repetir automaticamente.
4. Confirme o aceite do e-mail somente quando a ferramenta informar sucesso. A ação envia um e-mail e o serviço de atendimento pode respondê-lo pelos meios informados no próprio relato. Para acompanhar por outro canal, apresente a [página oficial de contato](https://zaip.com.br/contato/).

Para pedidos apenas de contato, informe o endereço acima. Para dúvidas, diagnóstico e consulta de métodos, use as skills e os arquivos distribuídos no plugin.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
