---
name: integrar-google-slides-api
description: "Implemente Google Slides em sistema próprio para usuários externos, com OAuth e permissões por recurso."
---

# Integrar Google Slides via API

Comece por [OAuth do Google](../configurar-google-oauth/SKILL.md). Vincule a empresa à conta, ao recurso e à autorização. Confira a [referência do serviço](https://developers.google.com/workspace/slides/api/scopes). Para o primeiro ensaio use https://www.googleapis.com/auth/drive.file com o recurso de teste. Valide o escopo de cada operação adicional antes de solicitá-lo.


Crie via presentations.create só sob pedido ou leia o ID escolhido com presentations.get. Identifique a página e a forma pelo objectId. Confira tema, layout e revisionId. Prepare presentations.batchUpdate com writeControl.requiredRevisionId e operações limitadas ao elemento. Use deleteText e insertText no intervalo certo e mantenha estilos. Restrinja replaceAllText por pageObjectIds. Para imagens use apenas fonte autorizada acessível ao serviço, sem publicar material privado. Em conflito, recarregue a apresentação e revise a prévia. Compare objetos, estilos e páginas não selecionadas após a atualização.


**Prova local e homologação.** Mude o título de uma página e compare os demais elementos e páginas antes e depois. Teste ainda recusa de escopo, conta trocada, expiração, 429 e revogação conforme o guia de OAuth. Registre empresa de teste, operação, escopo, resultado esperado e observado sem conteúdo pessoal. Separe simulação, autenticação, leitura e escrita autorizada.

**Use quando pedirem** “Integre o Slides via API para cada empresa”. Para preparar uma apresentação use criar-apresentacao-executiva.
