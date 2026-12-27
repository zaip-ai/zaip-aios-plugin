---
name: criar-tela-account
description: "Centralize perfil, segurança, sessões e escolha de organização para os produtos de uma mesma identidade."
---

# Criar a tela Account unificada

1. Verifique se já existe Account, design system, provedor de identidade e API de conta. Separe pessoa, organização, associação e permissões. Defina a fonte de cada campo e o retorno seguro ao produto de origem. Preserve a identidade visual e os contratos existentes.
2. Reúna perfil, conta ativa, segurança e sessões em navegação acessível. Use recursos do provedor para senha e MFA. Identifique ações indisponíveis. Exija reautenticação para mudanças sensíveis e confirme o resultado no servidor. Não armazene segredos no navegador.
3. Ao trocar de organização, confira a associação no servidor, invalide o contexto e cache anteriores e recarregue permissões. Trate usuário sem empresa, convite pendente, vínculo removido, falha e sessão expirada. Não selecione outra empresa silenciosamente.
4. Teste em celular e desktop com teclado, duas empresas, dois perfis distintos, retorno ao produto, edição recusada e encerramento de sessão. Confira que endereço direto e API não permitem acessar dados da outra conta.

**Use quando pedirem** “Crie uma tela Account unificada”. Para listar os módulos disponíveis use criar-central-produtos.
