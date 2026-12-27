---
name: configurar-retries-filas
description: "Defina retries automáticos por classe de erro, com limite de tentativas, tempo e proteção contra duplicação."
---

# Configurar tentativas e espera das filas

1. Identifique fila, produtor, versão do consumidor e política em vigor. Classifique transitório, permanente, limitação do provedor e resultado desconhecido. Timeout após envio pode ocultar sucesso. Reconcilie antes de repetir efeitos externos. Falta de autorização ou payload inválido exige correção.
2. Em BullMQ, attempts inclui a primeira execução. Exemplo local com attempts 3 e backoff exponencial de 1 segundo prevê no máximo duas novas tentativas, antes de variações. Ajuste à janela total, adicione jitter se suportado e respeite Retry-After. Evite multiplicar tentativas entre HTTP, SDK, fila e agendador.
3. Defina chave de idempotência do efeito, limite de concorrência, prazo absoluto e destino após esgotamento. Preserve a contagem histórica. Confira se a configuração vale para jobs existentes ou só para novos. Sem mudança em lote implícita.
4. Teste falha transitória seguida de sucesso, erro permanente, limite esgotado, 429 e efeito já confirmado. Confira ausência de tempestade e uma única aplicação por ID. Só promova após avaliar impacto e reversão.

[Retry e backoff](https://docs.bullmq.io/guide/retrying-failing-jobs)

**Use quando pedirem** “Configure os retries automáticos das filas”. Para um job específico use reagendar-retry-manual.
