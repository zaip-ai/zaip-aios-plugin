---
name: integrar-google-docs-api
description: "Implemente Google Docs em sistema próprio para usuários externos, com OAuth e permissões por recurso."
---

# Integrar Google Docs via API

Comece por [OAuth do Google](../configurar-google-oauth/SKILL.md). Vincule a empresa à conta, ao recurso e à autorização. Confira a [referência do serviço](https://developers.google.com/workspace/docs/api/auth). Para o primeiro ensaio use https://www.googleapis.com/auth/drive.file com o recurso de teste. Valide o escopo de cada operação adicional antes de solicitá-lo.


Use o ID selecionado e documents.get com conteúdo das abas. Para criar use documents.create com o título autorizado e registre o novo ID. Localize tabId, intervalo e índices UTF-16. Guarde revisionId, texto e estilos originais. Prepare requests específicas de insertText, deleteContentRange e updateTextStyle com máscara explícita. Ordene substituições do fim para o início. Aplique documents.batchUpdate com writeControl.requiredRevisionId. Se houver conflito releia e apresente a nova diferença. Releia estilos e texto dentro e fora da seleção.


**Prova local e homologação.** Altere só o parágrafo escolhido. Uma revisão concorrente suspende a gravação. Teste ainda recusa de escopo, conta trocada, expiração, 429 e revogação conforme o guia de OAuth. Registre empresa de teste, operação, escopo, resultado esperado e observado sem conteúdo pessoal. Separe simulação, autenticação, leitura e escrita autorizada.

**Use quando pedirem** “Edite um documento pela API do Google Docs”. Para redigir o conteúdo de um documento use criar-documento.
