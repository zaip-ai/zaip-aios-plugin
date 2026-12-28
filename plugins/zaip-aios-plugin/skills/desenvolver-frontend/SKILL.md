---
name: desenvolver-frontend
description: "Construa uma tela, componente ou fluxo de dados no frontend do projeto, incluindo estados de interação e acessibilidade."
---

# Implementar interfaces e fluxos de frontend

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/development/`, `.agents/context/product/knowledge/design/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Convenções de frontend](./references/zaip/frontend.md), [Design system](./references/zaip/sistema.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Encontre a entrada usada pela aplicação, o componente responsável e a origem dos dados. Reaproveite as convenções do projeto para rotas, estado e estilo. Defina carregamento, vazio, sucesso, erro e nova tentativa. Separe estado de edição e dado persistido para preservar o que a pessoa digitou quando uma resposta chega atrasada.

Confira o fluxo em largura estreita, por teclado e com dados ausentes. Em operações concorrentes, teste se uma resposta antiga pode substituir a seleção atual. Entregue a mudança pedida e identifique os fluxos que efetivamente exercitou. Quando a entrada é apenas um desenho, documente os estados em aberto.

No perfil modular, use `apps/frontend` para navegação e composição. Mantenha a tela e o estado da funcionalidade em `modules/<nome>/frontend`. Consuma o contrato público do módulo. Verifique se o bundle do navegador exclui adaptadores de servidor, segredos e simuladores de `testing`. Teste a tela com respostas fictícias e depois com a API em ambiente controlado. Confira os [limites de cada pasta](../criar-modulo/references/modulos.md).

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
