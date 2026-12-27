---
name: revisar-analise
description: "Compare uma conclusão com evidências novas mantendo a versão anterior, a origem e os limites."
---

# Revisar análise

Leia a versão de origem com python -B .agents/tools/zaip.py curadoria analisar e JSON {"mode":"read","id":"AN-ID"}. Reconfira a revisão da ata e a suficiência da evidência. Separe o que se manteve, o que mudou e as lacunas. Só ata ou sem análise preserva a síntese. Pedido direto de análise prevalece mesmo com baixa importância.
Para uma revisão estruturada mantenha area e inquiry, acrescente revision_of com o ID anterior e identifique a nova fonte e revisão em sources. Use os campos de [realizar análise](../realizar-analise/SKILL.md). Para outra pergunta crie uma análise independente. Para origem Markdown, cite o marco na lista de fontes sem reescrever a memória.
Use preview e compare os IDs. Sem registro, responda no chat. Só com autorização use mode save e authorized true. Verifique ambas as versões. Reavalie derivados individualmente, sem promovê-los automaticamente.

**Use quando pedirem** “Revise a conclusão da análise A-42 com a nova ata”. Para só consultar, use o modo read.
