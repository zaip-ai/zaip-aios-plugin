---
name: criar-guia-de-stack
description: "Crie guia de stack a partir de briefing e fontes locais quando a pessoa pedir uma primeira versão. Reaproveite a versão vigente se ela já existir."
---

# Criar guia de stack

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/development/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Para criar, use criação exclusiva se disponível. Se o destino surgir, preserve e compare as versões. Altere só o solicitado. Se já atende, reutilize sem regravar. Se o cliente não acionar a skill parceira, aplique a decisão neste chat.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

## Escolher o modo uma única vez

Confirme escopo e versão. Procure o objeto e seus outros nomes nas fontes do projeto. Preserve guias, dados e decisões. Se a leitura falhar, esclareça antes de criar.

Escolha pela existência comprovada, no mesmo chat. Preserve destino, vetos e evidências. Antes de gravar, concilie alterações concorrentes. Orientação é só leitura.

Ao encontrar material existente para o mesmo objeto, aplique `atualizar-guia-de-stack` a esse material. Com ausência confirmada, siga a criação abaixo. Procure `.agents/context/technology/knowledge/development/stack.md` ou a fonte principal já adotada pela equipe. Um guia de método distribuído com o plugin não é um entregável da empresa. Um pedido explícito de variante independente define outro objeto e preserva o original.

## Criar a primeira versão

Organize os insumos necessários. Considere superfícies existentes, manifestos, versões confirmadas e comandos locais. Escreva um primeiro documento utilizável com as decisões conhecidas e suas fontes. Separe o método pré-configurado das escolhas da empresa. Inclua um exemplo aplicado ao pedido quando os fatos permitirem.

Entregue o material no idioma e formato pedidos, identifique a fonte e diga o que foi criado, atualizado ou reutilizado.

Use o perfil completo e suas versões no guia de desenvolvimento. Registre a stack proposta, a escolhida, o que foi observado e os desvios em relação ao perfil na fonte de desenvolvimento. Os três invariantes acompanham adaptações.

Vincule cada ferramenta à pasta onde é usada, à versão resolvida e aos comandos locais de build, tipos e teste. Registre o que o repositório principal do produto contém, como frontend e backend consomem os módulos e quais serviços permanecem isolados. Confira as adaptações de legado com um exemplo real e o [guia modular](../criar-modulo/references/modulos.md).

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
