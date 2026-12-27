---
name: validar-google-oauth
description: "Verifique conexão, recursos autorizados, isolamento, renovação e revogação de uma integração Google já instalada."
---

# Validar acesso OAuth do Google

Parta do [roteiro de OAuth](../configurar-google-oauth/SKILL.md). Faça uma matriz por empresa e API com ambiente, usuário de teste, operação, recurso autorizado, escopo pedido e concedido. Oculte credenciais e identificadores pessoais.
Simule primeiro duas empresas, state vencido e repetido, troca de conta, permissão parcial, token expirado, repetição de solicitação, limite e revogação. Exija recuperação controlada ou recusa sem efeitos. Confirme que os recursos de outra empresa permanecem inacessíveis.
Só com ambiente e acesso autorizados teste o fluxo real, começando pela operação mínima da skill de cada serviço. Uma escrita exige autorização separada e reversão prevista. A revogação real usa conexão isolada e consentimento específico. Compare os resultados esperados com os observados. Marque como pendente cada prova ausente. Não publique nem submeta.

**Use quando pedirem** “Teste a renovação do OAuth Google para duas empresas”. Para configurar do zero use configurar-google-oauth.
