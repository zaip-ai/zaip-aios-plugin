---
name: reorganizar-trabalho
description: "Sugira e corrija vínculos de tarefas avulsas, jornadas e subjornadas sem duplicar cartões nem conceder autorização de execução."
---

# Reorganizar jornadas e tarefas

No projeto preparado, consulte `python -B .agents/tools/zaip.py guia planejamento` na raiz. Use o mesmo lançador para os comandos abaixo. Respeite o escopo do pedido, os vetos e a privacidade. Sem autorização de escrita, apresente a prévia no chat.

Use `curadoria planejar` pelo objetivo e consulte os candidatos, a revisão e os critérios existentes. Em dúvida, confirme se há um resultado independente. Dispense agrupamento para uma entrega isolada. Agrupe entregas de um objetivo comum em jornada e abra subjornada somente para uma frente com escopo e aceite próprios.

Mostre o vínculo anterior, a nova raiz, a filha opcional, os vínculos secundários e os critérios afetados. Para uma sugestão, use `jornadas vincular` conforme `guia fila`. Para corrigir após confirmação, use `curadoria reagrupar` com a revisão conferida. Se houver edição concorrente, recalcule a proposta.

Releia a tarefa com `jornadas listar --tarefa ID` e consulte `curadoria aceite`. Confirme que os cartões e recibos mantiveram os IDs. Avise quando for preciso reaprovar o escopo. Não altere prioridade, estado ou aceite só por mudar a organização.

Em pedidos compostos, procure a jornada pelo objetivo. Mostre a raiz, os resultados das filhas e cada tarefa com seu aceite. Use criar-jornada, criar-subjornada e criar-tarefa para o que faltar. Sugestão de vínculo não vale como confirmação. Confira a revisão do índice antes de alterar relações. Mudança concorrente exige nova leitura. Em Work o refinamento leva ao Backlog. Só uma autorização da tarefa na revisão vigente libera a execução. Aprovar uma regra deixa as tarefas no estado anterior.
