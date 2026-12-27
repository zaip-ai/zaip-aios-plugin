---
name: revisar-pendencias
description: "Prepare no Codex ou Dot um resumo priorizado de decisões pendentes, tarefas em rascunho, backlog e bloqueios por responsável."
---

# Revisar pendências de curadoria

No projeto preparado, consulte `python -B .agents/tools/zaip.py guia curadoria` na raiz. Use o mesmo lançador para os comandos abaixo. Respeite o escopo do pedido, os vetos e a privacidade. Sem autorização de escrita, apresente a prévia no chat.

Use `curadoria pendencias` com o recorte pedido e percorra as páginas necessárias. Para uma rotina, confira `curadoria rotina` e respeite dias, responsável e alerta urgente já autorizados. Para contar tarefas por estado sem solicitar deliberações, prefira `resumir-tarefas`.

Agrupe por pessoa, área, tema ou jornada. Confira os IDs repetidos, consolide os itens equivalentes na apresentação e destaque a data segura de decisão, o impacto, as dependências, o risco, o tempo em aberto e a lacuna mais importante. Preserve o prazo desconhecido como tal. Não mude a fila pelo resultado da classificação.

Apresente primeiro o que exige ação imediata. Para cada item, indique ID, efeito exato e alternativas de resposta. Preserve a revisão para conferir a resposta depois. Deixe sem efeito os itens ambíguos. Aplique `processar-aprovacoes` só depois de uma manifestação humana específica.

Use impacto baixo, moderado ou alto conforme consequência material do erro, alcance e reversibilidade com evidência. Se os dados de uma decisão forem insuficientes, use impacto moderado por padrão e indique as lacunas. Separe prazo e custo da espera. Depois da aprovação, acompanhe a urgência em Work.
