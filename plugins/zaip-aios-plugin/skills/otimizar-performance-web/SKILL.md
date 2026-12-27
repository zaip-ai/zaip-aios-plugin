---
name: otimizar-performance-web
description: "Investigue carregamento lento, LCP alto, atraso no primeiro clique, INP e instabilidade visual da página com trace do navegador e medições locais."
---

# Otimizar desempenho da web

Em investigações difíceis ou tarefas longas, siga o [guia de esforço máximo e modo persistente sob demanda](../coordenar-trabalho/references/persistencia.md). Compare medições repetidas da mesma rota em condições equivalentes. Registre a mediana inicial, o efeito de cada alteração e eventuais regressões. Pare ao validar a meta acordada ou atingir o limite.

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/development/`, `.agents/context/product/knowledge/design/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md), [Design de produto e experiência](./references/zaip/design.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Fixe rota, viewport, conexão, estado do cache e sequência de interação que reproduzem a queixa. Separe dados reais de campo de uma medição de laboratório. Localize o elemento de LCP, uma interação lenta ligada ao INP ou a origem de mudanças de layout relacionadas ao CLS. Relacione o sintoma a bytes, latência, bloqueios de CPU ou geometria da página.

Aplique a menor alteração que trata a causa observada. Repita o cenário nas mesmas condições e examine variação entre execuções, aparência e funcionalidade. Um teste sem interações não mede a experiência de interação dos visitantes. Entregue antes e depois com contexto, ou a hipótese verificável se houver apenas código.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
