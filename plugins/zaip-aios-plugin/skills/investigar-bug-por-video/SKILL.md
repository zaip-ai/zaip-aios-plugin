---
name: investigar-bug-por-video
description: "Transforme uma gravação de tela com erro em passos de reprodução, resultado esperado, resultado observado e teste de regressão."
---

# Investigar bug por vídeo de tela

Aplique o método de Paula. Siga o [protocolo de análise de gravações](../coordenar-trabalho/references/gravacoes.md) e identifique quais trechos, imagens e sons conseguiu verificar.

1. Localize a última tela válida e o primeiro comportamento divergente. Identifique ambiente, versão, permissões, estado anterior e dados mínimos visíveis. Marque lacunas como cortes ou campos ocultos.
2. Reconstrua em ordem cada interação, resposta e tempo de espera relevante. Confirme o esperado por requisito ou relato. Se houver ambiente seguro autorizado, reproduza com dados de teste e varie uma condição por vez.
3. Entregue um ticket com pré-condições, passos numerados, esperado, observado, impacto, trecho e teste de regressão. Indique se a falha foi apenas vista ou também reproduzida, com frequência por tentativa. Use `investigar-problema` para investigar a causa.

Fundamente os achados com arquivo e intervalo verificável. Se só houver transcrição, limite as conclusões ao texto e indique a fonte disponível.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
