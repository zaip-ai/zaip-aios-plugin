---
name: diagnosticar-performance-aplicacao
description: "Investigue lentidão de backend ou processamento em lote usando perfil, medições e consultas do projeto para localizar o gargalo."
---

# Diagnosticar desempenho de serviços

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/development/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Fixe operação, distribuição de entradas, concorrência e volume. Registre a linha de base em termos relevantes, como p95 de latência, vazão ou memória máxima. Localize o tempo entre fila, CPU, banco e chamadas externas. Compare o custo de uma operação isolada com o custo acumulado por repetição. Se houver apenas código, liste os pontos que precisam de medição.

Mude uma causa por vez e repita sob as mesmas condições. Confira erros, consumo de recursos e consistência dos resultados após o ajuste. Entregue medição antes e depois e o intervalo em que a comparação vale. Um teste de laboratório não comprova a mesma melhoria sob tráfego de produção.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
