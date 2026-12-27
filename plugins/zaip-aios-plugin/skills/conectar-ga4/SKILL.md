---
name: conectar-ga4
description: "Conecte ou confira em leitura se o conector acessa a propriedade GA4 indicada. Verifique conta, propriedade, período e retorno antes de afirmar que há acesso."
---

# Conectar uma propriedade GA4

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/operations/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Use a [central de canais](./references/zaip/canais.md), a memória da empresa e o registro `docs/zaip/canais.md` do projeto quando disponíveis.

Confirme conta, propriedade, fluxo, fuso e papel autorizado. Separe acesso aos relatórios da capacidade de administrar configurações. Faça uma consulta delimitada por período com dimensão e métrica compatíveis. Em uma conta com várias marcas, consulte apenas a propriedade selecionada.

Registre identidade da propriedade e capacidade observada, evitando expor dados de usuários. Uma consulta que funciona comprova acesso de leitura, enquanto o diagnóstico de uma tag exige seguir o evento do código até a propriedade. Sem conector, um relatório exportado permite começar a análise.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.

Para integrar a aplicação do cliente com usuários externos, comece por configurar-google-oauth e use integrar-google-ads-api ou integrar-google-analytics-api. O acesso do conector pertence à sessão autorizada.
