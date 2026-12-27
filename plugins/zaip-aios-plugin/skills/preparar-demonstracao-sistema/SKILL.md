---
name: preparar-demonstracao-sistema
description: "Distinguir conta ou usuário demo, apresentação, protótipo e ambiente separado. Testar com dados sintéticos e reutilizar o sistema do cliente."
---

# Preparar demonstração no sistema existente

1. Identifique produto, empresa, ambiente, login e objetivo. “Uma demo” ou “versão demo” pede uma escolha curta entre conta no sistema atual, apresentação, protótipo e ambiente isolado. Sem escolha, pare na prévia.
2. Para conta ou usuário, confira o fluxo real de cadastro, membros e permissões. Localize por empresa e identidade de teste estável. Reutilize só cadastro demo comprovado. Se for um usuário, confirme a conta de destino. Um homônimo real exige outra identidade. Preserve aplicação, banco, domínio, autenticação, controles e isolamento existentes.
3. Liste antes os registros, permissões mínimas, duração, responsável e limpeza. Use dados sintéticos. Exija autorização para o ambiente e para a escrita. Confirme que convites, webhooks, cobranças, e-mails e integrações estão suprimidos para essa conta. Sem garantia ou acesso, entregue a prévia e explique o impedimento.
4. Use a transação e a unicidade do sistema. Repita a mesma chave sem duplicar. Teste login com a autenticação normal, acesso negado a outra empresa e expiração. Informe IDs não sensíveis e limites. Ao encerrar, revogue a sessão e reverta somente os registros de teste criados e autorizados.
5. Só prepare infraestrutura em pedido explícito de ambiente separado. Nesse caso use [ambiente de desenvolvimento](../preparar-ambiente-dev/SKILL.md). Apresentação e protótipo não exigem provisionamento.

**Use quando pedirem** “Crie uma conta demo para o cliente na aplicação atual”. Para revisar uma gravação, use analisar-demonstracao-produto.
