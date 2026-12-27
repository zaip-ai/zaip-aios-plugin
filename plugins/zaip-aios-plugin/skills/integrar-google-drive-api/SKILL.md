---
name: integrar-google-drive-api
description: "Implemente Google Drive em sistema próprio para usuários externos, com OAuth e permissões por recurso."
---

# Integrar Google Drive via API

Comece por [OAuth do Google](../configurar-google-oauth/SKILL.md). Vincule a empresa à conta, ao recurso e à autorização. Confira a [referência do serviço](https://developers.google.com/workspace/drive/api/guides/api-specific-auth). Para o primeiro ensaio use https://www.googleapis.com/auth/drive.file com o recurso de teste. Valide o escopo de cada operação adicional antes de solicitá-lo.


1. Use Google Picker ou um arquivo criado pelo app. Guarde o fileId e a pasta autorizada. Com files.get confira id, name, mimeType, parents, version e capabilities. O escopo por arquivo não concede toda a unidade.
2. Em files.list restrinja o pai, exclua itens na lixeira e percorra nextPageToken mesmo com uma página vazia. Em unidades compartilhadas configure o driveId e os parâmetros próprios. Distinga homônimos por ID. Se faltar acesso, peça a seleção correta.
3. Para criar, confira permissão e chave estável da solicitação. Reutilize o ID confirmado. Use files.create com parents e mimeType application/vnd.google-apps.folder para pasta ou os metadados e o conteúdo autorizado para arquivo. Releia o ID e a versão. Se mudar, interrompa antes de atualizar.
4. Compartilhar exige autorização independente do destinatário e papel. Confira permissions antes e depois, preservando acesso privado. Para sincronizar obtenha changes.getStartPageToken, percorra changes.list e só avance o cursor após persistir todas as alterações e remoções. Guarde referências privadas, sem copiar originais para o repositório.


**Prova local e homologação.** Confirme os IDs escolhidos entre nomes repetidos e negue leitura de arquivo sem concessão. Teste ainda recusa de escopo, conta trocada, expiração, 429 e revogação conforme o guia de OAuth. Registre empresa de teste, operação, escopo, resultado esperado e observado sem conteúdo pessoal. Separe simulação, autenticação, leitura e escrita autorizada.

**Use quando pedirem** “Implemente a pesquisa de arquivos no meu sistema via Google Drive API”. Para procurar um briefing pelo plugin use localizar-briefing-google-drive.
