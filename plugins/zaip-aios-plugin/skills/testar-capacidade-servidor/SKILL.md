---
name: testar-capacidade-servidor
description: "Meça desempenho sob carga em ambiente isolado com k6, metas de latência, erros, recursos e interrupção automática."
---

# Testar capacidade e estresse controlado do servidor

Defina a jornada representativa, pico esperado, duração, orçamento de requisições e limites de CPU, memória, latência e erros acordados. Use ambiente de desempenho dedicado com massa sintética, dependências isoladas e capacidade conhecida. Um pedido de criação desta skill ou de estimativa produz o plano. Um ensaio autorizado usa o executor interno já configurado para aquele ambiente.

Comece com uma verificação funcional e uma linha de base. Execute o cenário versionado do projeto em etapas finitas, com teto de taxa, concorrência e duração, sem repetição automática. No k6, configure thresholds de latência e falhas com `abortOnFail`, prazo total do runner e interrupção externa pelos limites de recursos. Se faltar telemetria durante o ensaio, interrompa e marque a medição inconclusiva. Use o [Grafana](../consultar-metricas-grafana/SKILL.md) para medir antes, durante e depois. Confirme que o gerador não saturou e que o serviço voltou à linha de base.

Entregue carga prevista e realizada, requisições concluídas, p50/p95/p99, taxa de falhas, consumo máximo, tempo de recuperação e motivo de parada. Compare a capacidade demonstrada com o pico esperado. A estimativa acima da carga medida permanece hipótese. [Thresholds do k6](https://grafana.com/docs/k6/latest/using-k6/thresholds/)

Use a [linha de base local para k6](./assets/linha-base.js) com `k6 run assets/linha-base.js` quando a réplica local atender em `127.0.0.1:8080/health`. O exemplo mede vinte requisições com duas sessões. Para a etapa de capacidade, use o perfil de tráfego e os limites previamente definidos para aquele ambiente; registre também violações de threshold e iterações interrompidas.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
