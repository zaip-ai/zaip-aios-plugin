---
name: consultar-metricas-grafana
description: "Puxe dados do Grafana pela API para o agente analisar CPU, memória, contêineres, disponibilidade e histórico da VPS por intervalo."
---

# Consultar métricas do servidor pelo Grafana

Se faltarem amostras verifique os alvos via configurar-prometheus em leitura. Para serviços reiniciando use diagnosticar-servicos-docker. Para atrasos de processamento compare analisar-filas na mesma janela.

Use a [identidade de leitura configurada](../configurar-acesso-grafana/SKILL.md). Confira a origem aprovada pelo operador antes de enviar o token. O [cliente de consulta](./scripts/consultar.py) lê `GRAFANA_URL`, `GRAFANA_DATASOURCE_UID` e `GRAFANA_TOKEN` do ambiente. Execute `python scripts/consultar.py --metrica memoria --minutos 30`. Use `--help` para CPU, memória disponível, memória por projeto ou status Kuma. Em fonte com vários hosts, confira `instance` e use os rótulos no resultado. A análise por projeto depende das etiquetas do cAdvisor; a disponibilidade depende do scrape do Kuma.

O cliente usa POST de consulta, TLS validado e endpoint fixo, sem seguir redirecionamentos. Verifique `refId`, campos, rótulos, unidade, timestamps e nulos nos frames. A ausência de resultado difere de zero observado. Compare janelas equivalentes e indique o último dado disponível. Erro HTTP, erro de consulta dentro de HTTP 200, série antiga e série vazia exigem diagnóstico específico. Para investigar causa, siga [monitorar infraestrutura](../monitorar-infraestrutura/SKILL.md). [API de fontes do Grafana](https://grafana.com/docs/grafana/latest/developer-resources/api-reference/http-api/data_source/)

Relacione cada série ao serviço, nó e ambiente do [inventário da VPS](../instalar-stack-1-vps/SKILL.md). Inclua a idade da coleta e trate perda de telemetria como resultado desconhecido.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
