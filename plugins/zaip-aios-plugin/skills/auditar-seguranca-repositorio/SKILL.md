---
name: auditar-seguranca-repositorio
description: "Revise defensivamente código, dependências e configuração de um repositório autorizado e priorize correções rastreáveis."
---

# Analisar a segurança de um repositório

Por padrão, planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Consulte `.agents/context/operations/`, `.agents/context/technology/development/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Governança de processos](./references/zaip/governanca.md), [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Inventarie superfícies expostas, autenticação, autorização por recurso, isolamento, logs, segredos referenciados, dependências e permissões de CI. Examine configurações e código do próprio projeto. Em achado de segredo, oculte o valor e cite só local e natureza do risco.

Entregue achados com arquivo, condição, impacto e correção mínima. Confirme correções com validação de configuração e testes defensivos de política em dados fictícios. Declare escopo e itens que dependem da infraestrutura. Não produza ataques ou exploração.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
