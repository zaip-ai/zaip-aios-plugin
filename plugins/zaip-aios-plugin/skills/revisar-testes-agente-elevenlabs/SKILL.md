---
name: revisar-testes-agente-elevenlabs
description: "Examine execuções de teste de um agente conversacional no ElevenLabs e identifique qual comportamento precisa de ajuste."
---

# Revisar testes de um agente de voz no ElevenLabs

**Exemplo de pedido** — “Quais cenários falharam no último teste do nosso agente de atendimento?”

Use o plugin **ElevenLabs** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Localize o agente solicitado com `agents_list` ou use o identificador já conhecido. Resolva o conjunto de testes e a versão ou ramificação quando constarem dos resultados.
2. Em `agents_list_test_runs`, localize a execução aplicável e abra-a com `agents_get_test_run`. Compare as expectativas com os resultados por cenário e turno. Se a execução mais recente estiver incompleta, identifique-a separadamente da última concluída.
3. Entregue execução, versão conhecida, quantidade por estado e, para cada falha prioritária, o comportamento esperado, o observado e uma sugestão de ajuste. Use apenas os trechos de teste necessários. A análise usa as execuções existentes.

**Se faltar acesso** — Aceite uma exportação dos resultados de teste. Se não houver execução, prepare os cenários e identifique-os como ainda não executados.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
