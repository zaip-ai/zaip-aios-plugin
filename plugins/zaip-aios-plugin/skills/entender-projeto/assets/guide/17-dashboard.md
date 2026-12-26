# 17 · Dashboard

## Como acompanhar o projeto no Dashboard?

### Abra o painel

Na raiz, abra `ZAIP-AIOS Dashboard.html` ou use `.agents/dashboard/index.html`. Confira o projeto, o horário da última atualização, o período e os filtros. Se a leitura estiver vazia após clonar, selecione a pasta raiz para reconstruir os dados locais no navegador compatível.

![Visão geral do Dashboard de demonstração. Use o menu à esquerda para abrir Tarefas e o topo para conferir o período.](images/dashboard.png)

### Encontre o trabalho

Na barra lateral, entre em Tarefas. Consulte o Kanban e abra o cartão para ver o estado e as provas. Em Jornadas e curadoria, filtre por área, tema e responsável. Verifique também as avulsas. Use Rastreabilidade para conferir relações e Pendências para preparar a revisão.

### Revise a configuração

Na engrenagem, abra Central de ajuda ou Configurar projeto. Exporte uma proposta se quiser mudar o setup e revise-a no Codex. Para atualizar o painel após edições manuais, rode `python -B .agents/tools/dashboard.py` na raiz.

> Se um cartão parecer ausente, limpe os filtros e confira a atualização antes de criar outro.
