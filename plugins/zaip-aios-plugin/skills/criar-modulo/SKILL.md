---
name: criar-modulo
description: "Crie um módulo novo em um produto existente, com contrato público, lógica de negócio, integração com a aplicação e testes. Preserve as fronteiras da stack ZAIP-AIOS."
---

# Criar módulo

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Reutilize a autoridade de usuários e contas. Para sessão entre hosts siga implementar-login-unico. Registre o destino na central de produtos e valide o contrato diretamente no módulo.

Se a funcionalidade já existe e precisa ser separada, use [modularizar funcionalidade](../modularizar-funcionalidade/SKILL.md). Se for uma regra do módulo atual, amplie o responsável existente.

1. Confira a raiz, módulos vizinhos, nomes, manifesto, fontes de arquitetura e stack e [convenções de módulo](./references/modulos.md). Identifique o resultado exclusivo, consumidores, dados privados, comando ou consulta e contrato público. Confirme a ausência do módulo antes de criar.
2. Na pasta desta skill, para o perfil compatível, execute o [gerador](./scripts/modulos.py) com `python -I -B scripts/modulos.py criar RAIZ NOME`. Informe a raiz absoluta do produto e um nome de até 48 caracteres, iniciado por letra minúscula, com letras ASCII minúsculas, números e hífens entre partes. Por exemplo, `calculo-frete`. Preserve arquivos e mudanças concorrentes. Em perfil adaptado, siga os caminhos equivalentes locais.
3. No perfil de referência, confira `modules/<nome>/` com `frontend/`, `backend/`, `domain/`, `contracts/`, `testing/`, `index.ts` e `module.json`. Implemente o menor fluxo completo. Separe a regra de negócio dos adaptadores e injete as dependências na composição. Exponha apenas as operações necessárias. Mantenha as entradas de frontend e backend no produto e o armazenamento sob controle do módulo. Substitua Core e serviços estratégicos por simuladores nos testes locais.
4. No modelo gerado, rode `python -I -B scripts/modulos.py conferir RAIZ NOME`. Essa conferência usa Node.js e o analisador descrito em [auditar arquitetura](../auditar-arquitetura-projeto/SKILL.md#alcance-da-ferramenta) para examinar os perfis `frontend` e `completo` do manifesto. A existência de um perfil não concede permissão para compartilhar. Teste a regra junto do código, o contrato com seu consumidor e a jornada integrada, incluindo falha de permissão quando pertinente. Confira build, tipos e [isolamento](../validar-isolamento-modulo/SKILL.md). Diferencie a conferência estrutural dos testes executados.

Entregue caminhos, operações públicas, dependências, alterações de configuração, evidências e como desfazer a ligação com a aplicação sem afetar os demais módulos.
