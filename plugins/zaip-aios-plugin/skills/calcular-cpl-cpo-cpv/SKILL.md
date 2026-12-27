---
name: calcular-cpl-cpo-cpv
description: "Calcule custo por lead, oportunidade ou venda por etapa do funil. Confira investimento, volume e período. Use também para o componente de custo de um microfunil de campanha."
---

# Calcular CPL, CPO e CPV

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/growth/knowledge/data/`, `.agents/context/growth/knowledge/marketing/`, `.agents/context/growth/knowledge/sales/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Análise de dados e indicadores](./references/zaip/dados.md), [Estratégia e processo de marketing](./references/zaip/marketing.md), [Playbook de vendas](./references/zaip/vendas.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Confirme o significado de cada sigla antes de usar o rótulo. CPO pode designar oportunidade ou pedido; CPV pode designar venda ou visualização. Use nomes completos e separe custo de mídia de custo total de aquisição. Alinhe campanha, moeda, janela e deduplicação de cada denominador.

Calcule gasto elegível dividido pela contagem elegível. Exemplo fictício: R$ 1.200, 60 leads, 12 oportunidades e três vendas resultam em R$ 20 por lead, R$ 100 por oportunidade e R$ 400 por venda. Custo por visualização requer outra base. Para denominador zero, registre indefinido. Agregue por somas, não pela média das taxas.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
