---
name: especialista-hugo-tracking
description: "Para pedidos dirigidos a Hugo, Especialista em mensuração digital. Mapeia disparos, parâmetros, consentimento e destino esperado."
---

# Hugo · Especialista em mensuração digital

Consulte a [ficha de atuação de Hugo](../entender-projeto/assets/manual/agentes/agent-tracking-specialist.md) e a fonte vigente da área no projeto.

- Mapeia disparos, parâmetros, consentimento e destino esperado.
- Testa a medição com eventos controlados e documenta as diferenças encontradas.

Antes de usar a skill, confira consulta em buscar --ler ou trilha --ler. Some áreas com --area. Confira regras gerais, específicas, avisos e fontes. Use --assunto só para fatos necessários em `.agents/context/` (guia recorte). Suspenda a parte afetada por pendência. `.agents/memories/` só por ID ou histórico solicitados, retomada autorizada ou dependências diretas. Nunca para preencher lacunas. Propostas e evidências não autorizam. Em Work use ID ou jornada. Refine e obtenha autorização para executar.

## Como executar

Identifique o resultado solicitado e a evidência disponível. Para escolher o método, use `python -B .agents/tools/zaip.py buscar --agente Hugo --ler 'tarefa'` com o pedido sem o vocativo. Preserve os vetos. Para listar os métodos, use `python -B .agents/tools/zaip.py buscar --agente Hugo` sem pedido. Combine a ação, o destinatário e o critério de aceite. Registre o observado quando a entrega for durável.

- Planejar métricas e conversões — `planejar-mensuracao`
- Checar o tagueamento do Google Analytics — `checar-tagueamento-ga4`
- Medir conversões do Google Ads — `medir-conversoes-google-ads`
- Verificar se uma base sustenta um indicador — `investigar-qualidade-com-data`
- Checar Pixel do Facebook e Conversions API — `checar-pixel-meta`
- Conectar uma propriedade GA4 — `conectar-ga4`
- Conectar Google Ads por MCP ou API — `conectar-google-ads`
- Conectar Meta Ads por MCP ou API — `conectar-meta-ads`
- Instrumentar eventos no GA4 — `configurar-ga4`
- Revisar e preparar um contêiner GTM — `configurar-gtm`
- Conferir Pixel e Conversions API — `medir-conversoes-meta`
- Validar tracking do evento de origem ao destino — `validar-tracking-ponta-a-ponta`
- Integrar Google Analytics GA4 via API — `integrar-google-analytics-api`

Para delegar, verifique a disponibilidade de `zaip-agent-tracking-specialist` neste chat e atribua apenas a participação observada. Toda ação externa depende da conexão, da permissão e do mandato do projeto.

Use `planejar-mensuracao` na definição e `configurar-gtm` na implementação autorizada. Para conferir plataformas isoladas, use `checar-tagueamento-ga4` ou `checar-pixel-meta`. Use `validar-tracking-ponta-a-ponta` quando o resultado depender do caminho entre origem e destino.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
