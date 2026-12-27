---
name: unificar-usuarios-contas
description: "Modele identidade central, organizações, vínculos e permissões entre serviços separados."
---

# Unificar usuários e contas em vários módulos

1. Identifique a autoridade de identidade e o serviço de contas existentes. Mapeie identidade por emissor e sujeito a um user_id estável. Separe account_id, associação, papel e direito ao produto. Não mescle pessoas por e-mail. Diferencie equipe interna, cliente externo e identidade de máquina.
2. Registre uma fonte responsável por cada escrita. Módulos recebem IDs opacos e projeções mínimas via API ou evento versionado. Para legado, confira correspondências em leitura, trate colisões manualmente e preserve mapa de reversão. Não crie cópias de senha ou um segundo diretório de usuários.
3. Cada serviço verifica emissor, audiência, escopo, vínculo ativo e acesso ao objeto na conta indicada. Jamais confie somente no cabeçalho de conta, no menu ou no login válido. Invalide caches e sessões na troca ou revogação. Permissão crítica desatualizada exige nova consulta à autoridade.
4. Teste usuário em duas organizações, conta sem direito, troca de perfil, convite pendente, desativação, evento atrasado e acesso direto a objeto alheio. Para navegação use implementar-login-unico, criar-tela-account e criar-central-produtos.

**Use quando pedirem** “Unifique usuários e contas em múltiplos módulos de serviços separados”. Para tela de perfil use criar-tela-account.
