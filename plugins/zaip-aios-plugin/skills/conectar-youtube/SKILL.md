---
name: conectar-youtube
description: "Vincule o canal ou uma fonte de leitura de comentários do YouTube e teste cobertura de vídeos, threads e respostas."
---

# Conectar um canal do YouTube

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/operations/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Use a [central de canais](./references/zaip/canais.md) e confira os ativos autorizados em `docs/zaip/canais.md` se a ficha de canais já existir. A matriz identifica capacidades a validar no cliente da pessoa. Uma exportação local permite análise quando o conector está ausente.

Confirme o canal e o vídeo pretendidos por identificador. Distinga leitura pública disponível e operações que exigem autorização do canal. Identifique paginação, quota e permissões do conector. Uma thread pode conter apenas parte das respostas na primeira consulta.

Use amostra limitada para conferir ID do vídeo, comentário raiz e respostas relevantes. Para respostas completas, use a listagem de comentários pelo identificador pai quando necessário. Registre se comentários estão desativados ou inacessíveis em vez de tratar o caso como zero.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
