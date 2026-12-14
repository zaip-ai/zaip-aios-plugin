---
name: extrair-acoes-reuniao-tactiq
description: "Encontre uma reunião no Tactiq e transforme trechos da transcrição em decisões, responsáveis e prazos verificáveis."
---

# Extrair decisões e responsáveis de uma reunião no Tactiq

**Exemplo de pedido** — “Na última reunião de lançamento, quem ficou com cada entrega e para quando?”

Use o plugin **Tactiq** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Use `search_meetings` com tema, participantes ou datas e confirme a reunião correta pelo título e horário. A busca devolve metadados. Para o conteúdo, consulte `get_transcript_excerpts` com perguntas específicas sobre decisão, dono e prazo.
2. Expanda uma fala incompleta com `expand_transcript_excerpt`. Se a busca não encontrar trechos, tente sinônimos ou consulte a transcrição quando for preciso cobrir a reunião inteira. Diferencie uma sugestão de um compromisso aceito e deixe explícito quando ninguém assumiu a tarefa.
3. Entregue uma tabela com decisão ou ação, responsável, prazo e referência ao trecho com minuto ou link retornado. Preserve datas relativas se a data da reunião estiver incerta. Entregue as pendências no chat; criar tarefas ou enviar follow-ups exige pedido próprio.

**Se faltar acesso** — Peça a transcrição ou as notas disponíveis e identifique a fonte. Se o plano só expuser prévia, indique quais decisões não puderam ser verificadas.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
