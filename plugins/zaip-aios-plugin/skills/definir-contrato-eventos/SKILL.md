---
name: definir-contrato-eventos
description: "Projete publicação e consumo confiáveis de eventos versionados entre módulos independentes."
---

# Definir contratos de eventos entre serviços

1. Defina qual fato ocorreu e qual serviço pode afirmá-lo. Separe comando solicitado de evento confirmado. Especifique tipo, versão, ID imutável, origem, conta, agregado, sequência, instante UTC, correlação, causa e payload mínimo. Não envie tokens ou dados pessoais desnecessários.
2. Preserve o fato e sua saída numa transação local via outbox quando aplicável. Publique com confirmação e repetição limitada. O consumidor valida origem, versão, conta e autorização. Registre a deduplicação por consumidor e evento junto ao efeito local. Para efeito externo use idempotência e reconciliação no provedor.
3. Trate lacunas, atraso e inversão por agregado. Em mudança incompatível versione o contrato e mantenha consumidores antigos durante a transição. Defina retenção, DLQ, métricas e reprocessamento com efeitos controlados.
4. Teste duplicata, crash após commit, reentrega, evento fora de ordem, versão desconhecida, outra conta e replay. Confira que um evento de usuário alterado não concede permissão por si só.

**Use quando pedirem** “Defina contratos de eventos entre microsserviços”. Para o transporte em Redis use configurar-filas-bullmq.
