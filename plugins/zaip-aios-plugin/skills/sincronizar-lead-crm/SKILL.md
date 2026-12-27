---
name: sincronizar-lead-crm
description: "Vincule um lead ou uma interação do canal a um contato e oportunidade no CRM com prevenção de duplicatas."
---

# Sincronizar leads e interações com o CRM sem duplicar cadastros

Na edição pública faça apenas diagnóstico e planejamento interno. Simule a associação em leitura e apresente as mudanças previstas, sem escrever no CRM. Para cada evento, confira empresa, sistema, ID de origem, contato, oportunidade, data do fato e data de chegada. Um evento atrasado deve preservar a etapa vigente e o responsável histórico.

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/operations/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Use a [central de canais](./references/zaip/canais.md) e confira os ativos autorizados em `docs/zaip/canais.md` se a ficha de canais já existir. A matriz identifica capacidades a validar no cliente da pessoa. Uma exportação local permite análise quando o conector está ausente.

Defina origem, chave permitida e regra de negócio para reabertura. Consulte correspondências antes de criar e diferencie contato, oportunidade e nota. Se a associação depender apenas de nome semelhante, sinalize a dúvida. Preserve dono, origem e negócios ativos.

Somente em edição que permita escrita e com autorização, registre a nota ou atualização delimitada e confirme o ID no CRM. Use chave de ocorrência para repetição. Se a resposta se perder, concilie antes de reenviar. Se a origem tiver um valor ausente no destino, leve a evidência de sincronização a `auditar-preenchimento-crm` antes de apontar omissão do vendedor.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
