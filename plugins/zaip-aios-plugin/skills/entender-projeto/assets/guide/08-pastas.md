# 08 · Mapa das pastas

## Onde encontro cada parte do projeto?

### Comece pelo ponto de entrada

`AGENTS.md` orienta o início do trabalho. Em `.agents/zaip-aios/` ficam a configuração, a identificação da instalação e `guide/`. O README da pasta serve para leitura humana. Para uma dúvida específica, consulte apenas o assunto necessário.

### Localize o conteúdo da empresa

Em `.agents/`, `decisions/` mantém cada escolha na área dona, `context/` reúne Conhecimento e Regras vigentes, `memories/` guarda o histórico e `work/` organiza entregas. `goals/` guarda metas aprovadas quando criadas. O mandato fica em `rules/ceo-mandate.md`. Cada insight, aprendizado ou pergunta pertence a uma análise em `memories/analyses/` e identifica a origem por `analysis_id`. `routines/` contém modelos de rotinas. `plugins/` identifica integrações recomendadas.

### Reconheça a infraestrutura

`rules/`, `requirements/`, `skills/` e `tools/` orientam e apoiam a execução. `dashboard/`, `brain/` e `mundi/` contêm os visualizadores. Conforme a instalação, `assets/` guarda recursos compartilhados. Os recibos de qualidade (QA) ficam em `.local/qa/` na raiz do projeto, fora de `.agents/`. Essa pasta só aparece ao salvar evidências.

> Uma pasta opcional ausente pode ser normal. Para confirmar o layout desta cópia, rode `python -B .agents/tools/zaip.py task_queue mapa` na raiz.
