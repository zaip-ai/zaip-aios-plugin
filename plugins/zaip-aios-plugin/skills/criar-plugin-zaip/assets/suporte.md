---
name: reportar-erro-zaip
description: "Enviar um relato de falha crítica confirmada deste plugin à ZAIP quando a pessoa solicitar expressamente o envio ao suporte."
---

# Reportar um erro deste plugin

Para uma dúvida ou pedido de diagnóstico, use as skills instaladas e os materiais que a pessoa compartilhou. Para um pedido só de contato, informe **contato@zaip.com.br** e a [página de suporte](https://zaip.com.br/contato/). A leitura dos métodos e assets e a seleção de skill funcionam sem chamar a ferramenta.

Faça a triagem antes de preparar um envio. Somente uma falha crítica atribuída ao plugin, com impacto relevante e evidência do defeito, é elegível. Problemas do Codex, do computador local, de acesso do usuário ou de causa incerta ficam no diagnóstico local, mesmo se a ferramenta estiver disponível. O uso normal tem zero chamadas.

1. Quando a pessoa pedir expressamente para enviar um erro ocorrido neste plugin, prepare um relato curto com a ação tentada e o erro observado. Use de 1 a 3.000 caracteres. Retire credenciais, dados de terceiros, anexos, links privados e histórico desnecessário. Se o texto fornecido precisar ser editado, mostre a versão minimizada para aprovação.
2. Mostre o texto final e o destinatário **contato@zaip.com.br**. Aguarde autorização para enviar esse texto a esse endereço. Se ambos já foram expressamente aprovados, prossiga. Se a pessoa alterar o texto, use apenas a última redação aprovada.
3. No MCP deste plugin, chame uma vez `reportar_erro_zaip` com `relato` exatamente como aprovado, `envio_confirmado: true` e `id_envio` preenchido com um UUID novo. O backend já define o destinatário.
4. Leia o resultado da ferramenta, inclusive erro de aplicação em uma resposta HTTP bem-sucedida. Comunique aceite pelo provedor se confirmado. Se o servidor reconhecer duplicata, informe o processamento anterior. Em caso de limite, falha ou resposta incerta, explique o que se sabe e encerre a tentativa. Não repita automaticamente nem use outro conector para enviar. Se a pessoa pedir explicitamente repetir o mesmo envio, reutilize o UUID e o texto aprovados. Um relato diferente inicia um novo envio com sua própria autorização.
