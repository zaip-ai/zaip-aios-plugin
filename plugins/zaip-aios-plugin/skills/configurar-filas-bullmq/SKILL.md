---
name: configurar-filas-bullmq
description: "Defina topologia, isolamento, capacidade e política de entrega por fila, produtor e worker."
---

# Configurar filas BullMQ e consumidores

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

1. Descubra o motor e a versão reais. Compare catálogo e ledger do ambiente com produtor, fila, consumidor, Redis, namespace, conexão, habilitação e destino de falhas. Não deduza consumo ativo pela conexão do worker. Preserve modo paralelo sem efeitos. Separe beta e produção inclusive em credenciais e prefixos.
2. Defina ID de negócio estável, contrato versionado, prioridade, ordenação por entidade, concorrência, rate limit, timeouts e retenção. Verifique persistência, memória, noeviction e recuperação do Redis conforme o contrato. No ledger preserve o estado e o identificador do efeito mesmo após a remoção do job.
3. Defina orçamento total de tentativas e destino de falhas com configurar-retries-filas e configurar-dlq. Designe responsável e alertas por idade, vazão e falhas. Evite um único consumidor lento bloquear grupos independentes.
4. Valide em isolamento com evento sintético, repetição, queda após o efeito, fila vazia, produtor mais rápido e destino indisponível. Confira isolamento de prefixo e conta. Ativação de consumidor real exige autorização e verificação de escritor único.

[Produção BullMQ](https://docs.bullmq.io/guide/going-to-production)

**Use quando pedirem** “Configure as filas BullMQ e seus workers”. Para monitoramento visual use configurar-bull-board.
