---
name: integrar-google-ads-api
description: "Implemente Google Ads em sistema próprio para usuários externos, com OAuth e permissões por recurso."
---

# Integrar Google Ads via API

Comece por [OAuth do Google](../configurar-google-oauth/SKILL.md). Vincule a empresa à conta, ao recurso e à autorização. Confira a [referência do serviço](https://developers.google.com/google-ads/api/docs/get-started/make-first-call). Para o primeiro ensaio use https://www.googleapis.com/auth/adwords com o recurso de teste. Valide o escopo de cada operação adicional antes de solicitá-lo.


Obtenha o token de desenvolvedor autorizado no centro de API da conta administradora e confirme nível de acesso e ambiente. Mantenha-o no servidor. O OAuth do usuário é adicional. Confirme o acesso com CustomerService.ListAccessibleCustomers. Verifique a hierarquia via customer_client antes de selecionar uma conta filha. Ao usar gerenciador, informe login-customer-id sem hífens e selecione o customer_id alvo em separado.
Use GoogleAdsService.Search ou SearchStream para ler campaign.id, campaign.name, segments.date e metrics.cost_micros com período explícito em GAQL. Confirme moeda e fuso da conta. Divida micros por um milhão, agregue por dia e campanha, confira a referência conhecida e preserve a definição de conversão. O escopo adwords também admite mutações. Restrinja a aplicação a consultas por padrão e separe alterações de orçamento e publicação com autorização própria.


**Prova local e homologação.** Rejeite token ausente, acesso insuficiente e cliente fora da lista da empresa. Compare custos sem alterar verba. Teste ainda recusa de escopo, conta trocada, expiração, 429 e revogação conforme o guia de OAuth. Registre empresa de teste, operação, escopo, resultado esperado e observado sem conteúdo pessoal. Separe simulação, autenticação, leitura e escrita autorizada.

**Use quando pedirem** “Implemente Google Ads via API para meus clientes”. Para o conector atual use conectar-google-ads. Para MCP no ChatGPT use configurar-google-ads-mcp-no-chatgpt.
