---
name: configurar-dlq
description: "Defina quarentena de jobs esgotados ou inválidos com vínculo, alerta, retenção e recuperação controlada."
---

# Configurar e conferir a DLQ

1. Confirme a implementação real. Um conjunto failed do BullMQ não comprova existência de uma DLQ. Mapeie por ambiente e fila de origem o destino explícito, dono, condição de entrada e permissão. Verifique fila, ledger, worker e alerta em pares.
2. Registre ID original, tipo e versão, chave de efeito, causa sanitizada, tentativas e tempos. Mantenha o conteúdo protegido na origem. Faça transferência idempotente com unicidade por evento de falha e confirmação durável antes de qualquer remoção. Reconcilie interrupção entre persistências.
3. Mantenha a DLQ fora do consumo normal. Defina acesso, retenção, idade máxima, contadores e alerta. Proíba ciclo automático de reenvio. Verifique falha de transferência, duplicação e DLQ indisponível. Não apague evidências.
4. Reprocesse somente após correção comprovada, autorização específica, conciliação e amostra unitária via reagendar-retry-manual. Guarde vínculo de retorno e confirme o efeito antes de marcar resolvido.

**Use quando pedirem** “Configure uma DLQ por fila”. Para observar volume e idade use analisar-filas.
