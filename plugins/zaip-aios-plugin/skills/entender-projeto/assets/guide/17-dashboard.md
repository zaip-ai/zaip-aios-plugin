# 17 · Dashboard

## Como acompanhar o projeto no Dashboard?

### Abra o painel

Na raiz, abra `ZAIP-AIOS Dashboard.html` ou use `.agents/dashboard/index.html`. Confira projeto, atualização e período. Veja os bloqueios em `Prioridades do projeto`. Se a leitura estiver vazia após clonar, selecione a pasta raiz para reconstruir os dados locais no navegador compatível.

![Visão geral do Dashboard de demonstração. Use o menu à esquerda para abrir Tarefas e o topo para conferir o período.](images/dashboard.png)

### Encontre o trabalho

Em `Tarefas`, alterne entre `Kanban`, `Lista` e `Jornadas e curadoria`. Use `Salvar filtro` e recupere a seleção em `Filtros salvos`. Em `Rastreabilidade`, selecione uma tarefa e confira a prévia antes de abrir a ficha. O X ou Esc volta um nível por vez. Em `Memórias`, filtre pela análise de origem.

### Confira a operação

Revise decisões e tarefas em `Pendências`. Confira os agendamentos em `Rotinas`. Em `Governança`, consulte a autonomia, as pausas, os recibos e o `Histórico de rotinas`. Use `Como usar` para abrir a ajuda da página.

> “Autonomia desativada” indica que o projeto ou a política de autonomia está desabilitado. O acompanhamento manual continua disponível. Para atualizar o Dashboard e o Brain juntos, rode `python -B .agents/tools/zaip.py paineis` na raiz.
