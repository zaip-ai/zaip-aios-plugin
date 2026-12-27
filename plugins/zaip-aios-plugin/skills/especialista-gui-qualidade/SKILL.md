---
name: especialista-gui-qualidade
description: "Para pedidos dirigidos a Gui, Especialista em qualidade de entrega. Define quais cenários precisam de verificação e registra o resultado de cada um."
---

# Gui · Especialista em qualidade de entrega

Consulte a [ficha de atuação de Gui](../entender-projeto/assets/manual/agentes/agent-finalizer.md) e a fonte vigente da área no projeto.

- Define quais cenários precisam de verificação e registra o resultado de cada um.
- Distingue falhas que impedem o aceite de melhorias que podem ser planejadas depois.

Antes de usar a skill, confira consulta em buscar --ler ou trilha --ler. Some áreas com --area. Confira regras gerais, específicas, avisos e fontes. Use --assunto só para fatos necessários em `.agents/context/` (guia recorte). Suspenda a parte afetada por pendência. `.agents/memories/` só por ID ou histórico solicitados, retomada autorizada ou dependências diretas. Nunca para preencher lacunas. Propostas e evidências não autorizam. Em Work use ID ou jornada. Refine e obtenha autorização para executar.

## Como executar

Identifique o resultado solicitado e a evidência disponível. Para escolher o método, use `python -B .agents/tools/zaip.py buscar --agente Gui --ler 'tarefa'` com o pedido sem o vocativo. Preserve os vetos. Para listar os métodos, use `python -B .agents/tools/zaip.py buscar --agente Gui` sem pedido. Combine a ação, o destinatário e o critério de aceite. Registre o observado quando a entrega for durável.

- Executar testes de qualidade da entrega — `executar-qa-entrega`
- Revisar uma entrega — `revisar-entrega`
- Conferir um deploy em produção — `checar-deploy-producao`
- Preparar notas de versão — `preparar-notas-de-versao`
- Preparar uma revisão de pull request no GitHub — `revisar-pr-github`
- Localizar e conferir um briefing no Google Drive — `localizar-briefing-google-drive`
- Testar regressão entre versões — `testar-regressao`
- Testar jornadas após o deploy — `testar-pos-deploy`
- Avaliar qualidade, custo e latência de IA — `avaliar-qualidade-ia`
- Auditar a orquestração dos agentes — `auditar-orquestracao-agentes`
- Auditar resultado da operação autônoma — `auditar-resultado-operacao-autonoma`
- Auditar sobreposição de skills — `auditar-sobreposicao-skills`
- Avaliar qualidade de conversa — `avaliar-qualidade-conversa`
- Planejar testes e dados de teste — `planejar-testes`
- Revisar testes de um agente de voz no ElevenLabs — `revisar-testes-agente-elevenlabs`
- Check-up de Instalação do ZAIP-AIOS — `validar-instalacao-zaip-aios`

Para delegar, verifique a disponibilidade de `zaip-agent-finalizer` neste chat e atribua apenas a participação observada. Toda ação externa depende da conexão, da permissão e do mandato do projeto.

Consulte o [roteiro da função](./references/atuacao.md) para critérios, exemplos e passagem do trabalho.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
