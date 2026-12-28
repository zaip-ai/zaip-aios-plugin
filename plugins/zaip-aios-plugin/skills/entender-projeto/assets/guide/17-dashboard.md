# 17 · Dashboard

## Como acompanhar o projeto no Dashboard?

### Abra o painel

Na raiz, abra `ZAIP-AIOS Dashboard.html` ou use `.agents/dashboard/index.html`. Confira projeto, atualização e período. Confira Receita-alvo e Prazo. Em `Principais indicadores`, compare tarefas, entregas, conversas e análises. Clique nas legendas para abrir os registros. Use as setas dos gráficos para explorar jornadas, subjornadas e decisões por status, impacto ou vigência. Nas barras, confira os dias com mais entregas. Em `Prioridades do projeto`, veja o que está bloqueado. Se a leitura estiver vazia após clonar, selecione a pasta raiz para reconstruir os dados locais no navegador compatível.

![Exemplo com dados fictícios. À esquerda, veja os estados das tarefas. No centro, compare os principais indicadores. À direita, confira as entregas por dia.](images/dashboard.png)

### Encontre o trabalho

Em `Tarefas`, alterne entre `Kanban`, `Lista` e `Jornadas e curadoria`. Use `Salvar filtro` e recupere a seleção em `Filtros salvos`. Em `Rastreabilidade`, selecione uma tarefa e confira a prévia antes de abrir a ficha. O X ou Esc volta um nível por vez. Em `Memórias`, filtre pela análise de origem.

### Confira a operação

Revise decisões e tarefas em `Pendências`. Confira os agendamentos em `Rotinas`. Em `Governança`, consulte a autonomia, as pausas, os recibos e o `Histórico de rotinas`. Use `Como usar` para abrir a ajuda da página.

> “Autonomia desativada” indica que o projeto ou a política de autonomia está desabilitado. O acompanhamento manual continua disponível. Para atualizar o Dashboard e o Brain juntos, rode `python -B .agents/tools/zaip.py paineis` na raiz.
