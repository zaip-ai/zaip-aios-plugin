---
name: monitorar-comentarios-youtube
description: "Colete e organize comentários de vídeos do YouTube, incluindo respostas quando solicitadas."
---

# Monitorar comentários em vídeos do YouTube

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/operations/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Use a [central de canais](./references/zaip/canais.md) e confira os ativos autorizados em `docs/zaip/canais.md` se a ficha de canais já existir. A matriz identifica capacidades a validar no cliente da pessoa. Uma exportação local permite análise quando o conector está ausente.

Defina canal, vídeos, janela e critério de novidade. Diferencie comentário raiz de resposta. Ao percorrer a lista de threads, compare respostas incluídas com o total informado e busque as faltantes por comentário pai se a cobertura pedida exigir. Respeite quota e paginação.

Remova duplicatas por IDs de vídeo e comentário, registre a janela totalmente lida e identifique vídeos com comentários desativados. Entregue temas, perguntas sem resposta e itens que precisam de moderação humana. Só altere o canal mediante ação solicitada.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
