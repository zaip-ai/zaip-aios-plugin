---
name: localizar-contato-google-contacts
description: "Resolva o contato de uma pessoa por nome e empresa no Google Contacts antes de preparar um convite ou comunicação."
---

# Localizar o contato certo no Google Contacts

**Exemplo de pedido** — “Qual é o e-mail profissional da Ana da empresa do briefing?”

Use o plugin **Google Contacts** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Use `search_contacts` com termos curtos do nome, empresa ou domínio. Comece pelo identificador mais distintivo e ajuste a consulta quando houver homônimos. Use o limite de resultados do conector.
2. Confira a correspondência com as pistas fornecidas. Use `read_contact` com a referência devolvida pela busca para verificar organização e rótulo do e-mail. Se persistirem duas pessoas compatíveis, apresente apenas os dados mínimos que permitam escolher.
3. Entregue nome, empresa e o canal solicitado tal como aparece no cadastro. Indique quando o tipo profissional for inferido apenas do domínio. A tarefa de localização se encerra com a identificação do contato.

**Se faltar acesso** — Peça nome, domínio ou registro exportado suficiente para desambiguar. Evite montar e-mails por padrão presumido da empresa.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
