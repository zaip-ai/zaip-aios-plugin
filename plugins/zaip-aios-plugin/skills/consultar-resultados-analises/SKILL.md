---
name: consultar-resultados-analises
description: "Liste perguntas, insights e aprendizados persistidos com estado, revisão, origem e paginação, sem modificar a fonte."
---

# Consultar resultados de análises

Use python -B .agents/tools/zaip.py curadoria resultados-analises com JSON por stdin. Envie {} ou filtre por kind (questions, insights ou learnings), area, analysis_id, meeting_id, meeting_revision, state e datas start e end em AAAA-MM-DD. Para perguntas abertas use state open.
Percorra next_page em page até o fim. Informe total filtrado e pendências de conciliação da base à parte. Confira o item com revisar-resultado sem state e navegue até a ficha via analisar no modo read. Aceite IDs de marcos Markdown sem confundir conversas. Para registros sem origem, informe a pendência sem atribuir análise. Nenhuma consulta gera conteúdo ou promove hipóteses.

**Use quando pedirem** “Liste perguntas abertas das análises”. Para responder com evidência use investigar-pergunta.
