---
name: validar-permissoes-produto
description: "Verifique no servidor quem pode usar cada produto, recurso e ação conforme conta, plano, perfil, concessão ou revogação."
---

# Validar permissões por produto e funcionalidade

Localize a matriz de direitos vigente e suas exceções. Identifique a conta ativa, vínculo do usuário, produto contratado, funcionalidade habilitada, perfil, ação e recurso solicitado. Login válido sozinho não comprova direito ao produto. Para implementar a fronteira entre contas, consulte [isolamento por conta](../isolar-acesso-por-conta/SKILL.md).

1. Monte a matriz esperada antes do teste. Inclua duas contas fictícias, um usuário com vínculos diferentes, leitor, operador, administrador restrito à própria conta e usuário sem vínculo. Varie um fator por caso. Sem regra documentada, destaque a decisão pendente.
2. Use somente ambiente de teste autorizado com contas sintéticas. Execute os testes de integração do servidor e compare com a interface. Cubra acesso permitido, ausência de sessão, recurso de outra conta, produto não contratado, funcionalidade desabilitada e privilégio insuficiente. Confira listagens, objetos individuais, exportações e tarefas assíncronas pertinentes.
3. Simule revogação e troca de conta com sessão já aberta. Teste cache e trabalhos enfileirados conforme o prazo de invalidação combinado. Verifique retomada após concessão válida. Não mude permissões reais.
4. Em cada negativa confira a resposta prevista, ausência de dados, gravação, consumo, envio ou ação em segundo plano. Ocultar um botão sem negar a operação no servidor é falha. Em cada permissão confirme apenas o escopo concedido.

Entregue matriz com esperado, observado no servidor e na tela, efeitos e evidência sanitizada. Bloqueie acesso indevido e reporte casos não executados. Encaminhe achados para a [revisão de segurança](../revisar-seguranca-aplicacao/SKILL.md).
