---
name: validar-insight
description: "Confronte uma hipótese com evidências novas e alternativas verificáveis."
---

# Validar hipótese de um insight

Para kind insights, leia a hipótese proposed, defina o que a refutaria, amostra, comparação e período. Use testing durante a investigação. Registre confirmed ou refuted apenas com evidência identificada. Use inconclusive se faltar base. Correlação não comprova causa.
Use python -B .agents/tools/zaip.py curadoria revisar-resultado com JSON por stdin. Leia primeiro com kind, id e analysis_id verificado. Confira a revisão da origem e as evidências. Em consulta apenas relate o achado.
Para gravar, inclua expected com a revisão lida, state, by, reason com a resposta ou justificativa, evidence como lista de fontes e authorized true após autorização. Reabra a investigação antes de trocar uma conclusão. Releia o histórico. Não crie decisão, regra ou tarefa.

**Use quando pedirem** “Teste a hipótese do insight com as vendas do mês”. Para sinais transitórios use analisar-insights-brain.
