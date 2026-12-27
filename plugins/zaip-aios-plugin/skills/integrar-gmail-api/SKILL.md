---
name: integrar-gmail-api
description: "Implemente Gmail em sistema próprio para usuários externos, com OAuth e permissões por recurso."
---

# Integrar Gmail via API

Comece por [OAuth do Google](../configurar-google-oauth/SKILL.md). Vincule a empresa à conta, ao recurso e à autorização. Confira a [referência do serviço](https://developers.google.com/workspace/gmail/api/auth/scopes). Para o primeiro ensaio use https://www.googleapis.com/auth/gmail.send com o recurso de teste. Valide o escopo de cada operação adicional antes de solicitá-lo.


1. Simule o envio sem ler a caixa. Para mensagem autorizada prepare MIME, valide remetente, destinatários, assunto e anexos e codifique em base64url. Mostre a prévia. Só com confirmação de envio use users.messages.send. Verifique o ID retornado e concilie falhas de resposta antes de repetir.
2. Texto local não cria rascunho remoto. Para users.drafts.create use gmail.compose e guarde o ID. Enviar o rascunho é outro efeito. Para leitura de conteúdo peça gmail.readonly apenas se indispensável. Percorra messages.list por pageToken, use messages.get ou threads.get e leia parts e anexos autorizados via messages.attachments.get. Preserve threadId e cabeçalhos de resposta.


**Prova local e homologação.** Com gmail.send bloqueie a leitura da caixa. Criar um rascunho não chama o envio. Teste ainda recusa de escopo, conta trocada, expiração, 429 e revogação conforme o guia de OAuth. Registre empresa de teste, operação, escopo, resultado esperado e observado sem conteúdo pessoal. Separe simulação, autenticação, leitura e escrita autorizada.

**Use quando pedirem** “Integre o Gmail por API no meu produto”. Para responder no Gmail conectado use preparar-resposta-gmail.
