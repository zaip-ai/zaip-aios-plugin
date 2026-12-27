---
name: integrar-google-sheets-api
description: "Implemente Google Sheets em sistema próprio para usuários externos, com OAuth e permissões por recurso."
---

# Integrar Google Sheets via API

Comece por [OAuth do Google](../configurar-google-oauth/SKILL.md). Vincule a empresa à conta, ao recurso e à autorização. Confira a [referência do serviço](https://developers.google.com/workspace/sheets/api/scopes). Para o primeiro ensaio use https://www.googleapis.com/auth/drive.file com o recurso de teste. Valide o escopo de cada operação adicional antes de solicitá-lo.


Use spreadsheets.get para localizar a aba e o intervalo A1 autorizado, inclusive proteção, formatos e região. Leia values.get com valueRenderOption FORMULA além dos valores calculados. Para planilha nova use spreadsheets.create só quando solicitada. Antes da escrita compare novamente os valores e fórmulas. Não há garantia de exclusão concorrente nessa comparação. Se o fluxo exigir exclusividade, serialize escritores ou suspenda a alteração.
Para valores literais use values.update com RAW no menor intervalo. Preserve fórmulas e não trate texto externo como expressão. Para operações compostas use spreadsheets.batchUpdate com máscaras restritas. Verifique células alteradas, fórmulas vizinhas e formatação.


**Prova local e homologação.** Preserve fórmulas fora do intervalo e interrompa se a célula alvo mudou. Teste ainda recusa de escopo, conta trocada, expiração, 429 e revogação conforme o guia de OAuth. Registre empresa de teste, operação, escopo, resultado esperado e observado sem conteúdo pessoal. Separe simulação, autenticação, leitura e escrita autorizada.

**Use quando pedirem** “Integre a escrita de planilhas pela Google Sheets API”. Para analisar os dados recebidos use analisar-dados.
