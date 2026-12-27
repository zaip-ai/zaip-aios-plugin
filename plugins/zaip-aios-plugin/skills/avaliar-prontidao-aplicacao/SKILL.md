---
name: avaliar-prontidao-aplicacao
description: "Avalie se uma aplicação suporta a entrega prevista considerando configuração, capacidade, filas, observabilidade e recuperação."
---

# Avaliar prontidão operacional

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/architecture/`, `.agents/context/operations/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Arquitetura de software](./references/zaip/arquitetura.md), [Operações e passagem de trabalho](./references/zaip/operacoes.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Siga uma jornada crítica e as dependências que precisam estar prontas. Examine configuração por ambiente, saúde das dependências, capacidade conhecida, restauração, alertas acionáveis e responsável pelo atendimento. Associe cada requisito ao modo de falha que ele cobre. O tamanho do checklist deve acompanhar o risco da entrega.

Monte um quadro com verificado, pendente e impacto, sempre acompanhado de evidência ou teste reproduzível. Use carga sintética local apenas quando couber no pedido e no ambiente. Aponte a menor condição para iniciar ou adiar a entrega e como perceber regressões. Mantenha distinta a decisão da equipe de publicar.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
