# 08 · Mapa das pastas

## Onde encontro cada parte do projeto?

### Comece pelo ponto de entrada

`AGENTS.md` orienta o início do trabalho. Em `.agents/zaip-aios/` ficam `setup.json`, a identificação da instalação e `guide/`. Em instalações com uma cópia local do plugin, essa pasta também reúne `assets/`, `plugin.json` e `mcp.json`. A lista de integrações da equipe fica em `.agents/plugins/project-plugins.md`.

### Localize o conteúdo da empresa

Dentro de `.agents/`, consulte fatos em `context/<área>/knowledge/`, regras em `context/<área>/rules/` e escolhas em `decisions/<área>/`. Em `work/`, abra `tasks/` para as tarefas, `approvals/` para as autorizações e `journeys/` para as jornadas. As entregas ficam em `memories/deliveries/`, ao lado das conversas, reuniões e análises.

### Reconheça a infraestrutura

O mandato fica em `rules/ceo-mandate.md` e os limites de autonomia em `rules/autonomy-policy.json`. Consulte os modelos em `routines/` e as metas aprovadas em `goals/`. Para criar pastas, peça a árvore proposta. Para reorganizar arquivos existentes, peça a `refatorar-estrutura-pastas` que mapeie dependências e mostre como reverter a mudança.

> Em `memories/analyses/`, as pastas `insights/`, `learnings/` e `questions/` guardam itens ligados a uma análise existente pelo campo `analysis_id`. Para conferir os caminhos, rode `python -B .agents/tools/zaip.py task_queue mapa`.
