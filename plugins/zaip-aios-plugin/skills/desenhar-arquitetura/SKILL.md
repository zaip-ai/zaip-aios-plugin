---
name: desenhar-arquitetura
description: "Compare alternativas de módulos, interfaces e dependências para uma mudança arquitetural ancorada no projeto existente."
---

# Desenhar a arquitetura de uma mudança

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Quando houver serviços independentes, use desenhar-microsservicos. Para eventos versionados use definir-contrato-eventos. Identidades existentes seguem unificar-usuarios-contas antes de criar cadastros.

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/architecture/`, `.agents/context/technology/knowledge/development/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Arquitetura de software](./references/zaip/arquitetura.md), [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Mapeie uma jornada de ponta a ponta e o código que hoje detém cada responsabilidade. Identifique a força que motiva a mudança, como necessidade de isolamento, latência ou autonomia de evolução. Desenhe a opção mínima viável e uma alternativa relevante. Para cada uma, registre custo de migração, dependência nova e modo de falha.

Entregue o desenho com limites, direção das chamadas, propriedade dos dados e primeiro incremento verificável. Registre decisões importantes com contexto, opção escolhida e condição que justificaria revê-la. Use restrições fornecidas pela equipe e marque volumes, custos e requisitos ainda desconhecidos.

No padrão ZAIP-AIOS, mantenha um repositório principal por produto ou domínio com frontend e backend juntos. Projete [módulos extraíveis](../criar-modulo/references/modulos.md) com dados próprios, contratos públicos e simuladores. Core e serviços estratégicos permanecem isolados. Mostre onde a aplicação compõe cada módulo e como testá-lo sozinho. Para legado, entregue um mapa de origem → destino, migração por fatias, compatibilidade dos consumidores e plano de retorno. Preserve a topologia local fora do escopo aprovado.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
