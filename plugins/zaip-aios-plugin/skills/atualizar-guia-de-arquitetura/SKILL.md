---
name: atualizar-guia-de-arquitetura
description: "Atualize guia de arquitetura existente preservando o conteúdo aprovado. Quando o objeto ainda não existir no projeto, encaminhe o pedido à criação."
---

# Atualizar guia de arquitetura

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/architecture/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Para criar, use criação exclusiva se disponível. Se o destino surgir, preserve e compare as versões. Altere só o solicitado. Se já atende, reutilize sem regravar. Se o cliente não acionar a skill parceira, aplique a decisão neste chat.

Aplique o método desta edição em [Arquitetura de software](./references/zaip/arquitetura.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

## Escolher o modo uma única vez

Confirme escopo e versão. Procure o objeto e seus outros nomes nas fontes do projeto. Preserve guias, dados e decisões. Se a leitura falhar, esclareça antes de criar.

Escolha pela existência comprovada, no mesmo chat. Preserve destino, vetos e evidências. Antes de gravar, concilie alterações concorrentes. Orientação é só leitura.

Com ausência confirmada, aplique `criar-guia-de-arquitetura` para criar o material com o contexto já coletado. Havendo material existente, siga a atualização abaixo. Procure `.agents/context/technology/knowledge/architecture/software-architecture.md` ou a fonte principal já adotada pela equipe. Um guia de método distribuído com o plugin não é um entregável da empresa. Um pedido explícito de variante independente define outro objeto e preserva o original.

## Atualizar a versão vigente

Compare a fonte vigente com o pedido. Verifique uma proposta de diagrama ou decisão que afete os consumidores. Identifique as seções que dependem da decisão e atualize somente essas seções. Registre a origem da nova escolha e confira se exemplos, referências e critérios ainda concordam.

Entregue o material no idioma e formato pedidos, identifique a fonte e diga o que foi criado, atualizado ou reutilizado.

Registre Clean Architecture, CQRS, direção apps → modules → packages, propriedade de armazenamento e raiz de composição. Aplique os critérios de verificação ao escopo e preserve as decisões locais.

Inclua o [mapa das pastas e dos limites](../criar-modulo/references/modulos.md). Mostre um fluxo completo do frontend ao backend no repositório principal do produto, a operação pública do módulo, seus dados privados e a substituição de serviços isolados por simuladores. Para legado, identifique os caminhos equivalentes, a primeira fatia reversível e os consumidores a preservar.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
