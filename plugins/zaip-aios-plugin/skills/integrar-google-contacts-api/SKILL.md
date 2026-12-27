---
name: integrar-google-contacts-api
description: "Implemente Google Contacts pela People API em sistema próprio para usuários externos, com OAuth e permissões por recurso."
---

# Integrar Google Contacts pela People API

Comece por [OAuth do Google](../configurar-google-oauth/SKILL.md). Vincule a empresa à conta, ao recurso e à autorização. Confira a [referência do serviço](https://developers.google.com/people/api/rest/v1/people.connections/list). Para o primeiro ensaio use https://www.googleapis.com/auth/contacts.readonly com o recurso de teste. Valide o escopo de cada operação adicional antes de solicitá-lo.


1. Use people.connections.list em people/me com personFields limitado a names,emailAddresses,metadata. Identifique por empresa, conta e resourceName. Nomes iguais exigem seleção, mesmo quando parecem a mesma pessoa.
2. Peça requestSyncToken na carga inicial. Percorra nextPageToken com parâmetros equivalentes e grave nextSyncToken só ao concluir o lote. Retome com syncToken, aplique alterações por ID e trate metadata.deleted como remoção na réplica dessa conta. Cursor expirado requer nova carga completa e reconciliação. Nunca use a ausência numa página como exclusão.
3. Para criar ou editar contatos pessoais solicite contacts apenas após autorização. Verifique o contato atual, etag, origem e updatePersonFields. Serialize escritas por usuário, reconcilie conflitos e confirme exclusão separadamente. Não inclua diretório corporativo sem acesso específico.


**Prova local e homologação.** Leia duas páginas com nomes iguais. Reaplique uma mudança e uma exclusão, preservando o registro da outra empresa. Teste ainda recusa de escopo, conta trocada, expiração, 429 e revogação conforme o guia de OAuth. Registre empresa de teste, operação, escopo, resultado esperado e observado sem conteúdo pessoal. Separe simulação, autenticação, leitura e escrita autorizada.

**Use quando pedirem** “Sincronize os contatos dos clientes pela Google People API”. Para localizar uma pessoa no plugin use localizar-contato-google-contacts.
