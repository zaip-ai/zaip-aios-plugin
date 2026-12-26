---
name: resumir-tarefas
description: "Consulte o resumo das tarefas do projeto, a contagem por status e quantas foram criadas, iniciadas, movimentadas ou concluídas em um período."
---

# Resumir tarefas do projeto

Na raiz preparada, execute `python -B .agents/tools/task_queue.py resumo`. Informe o total e a contagem por estado atual. A consulta é local e em leitura. Se o gravador da fila estiver ausente, informe que a contagem depende da fila do projeto.

Para “quantas tarefas concluímos esta semana?”, use `resumo --evento conclusao --periodo semana`. Para “criadas neste mês que continuam bloqueadas”, use `resumo --evento criacao --periodo mes --status Bloqueado`. Use `--evento inicio` para a primeira tomada e `--evento atividade` para mudanças de estado ou tentativas documentadas. Cada ID conta uma vez. Em um pedido genérico por período, conte as criadas e identifique esse critério.

Use `--inicio AAAA-MM-DD --fim AAAA-MM-DD` para limites inclusivos, ou `--periodo hoje|ontem|semana|mes|ultimos-7-dias|ultimos-30-dias`. A semana começa na segunda. O padrão usa o calendário local do host. Use `--utc` se solicitado. Repita `--status` para somar estados específicos.

Apresente período, evento, fuso, total e estados relevantes. Informe registros sem data comprovada quando houver. A distribuição por estado mostra a situação atual das tarefas selecionadas. O histórico anterior à adoção da v4 pode ter apenas as datas de tentativas. Para listar PRDs, specs e IDs por coluna, use `task_queue.py kanban --markdown`. Para assumir ou alterar uma task, siga Coordenar trabalho.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.

## Acervo 6.2

Use esta consulta para o recorte atual da fila. Para arquivar ou consolidar registros antigos, selecione otimizar-historico mediante pedido manual. Tarefas ficam em Work ou na fonte legada identificada pela fila.
