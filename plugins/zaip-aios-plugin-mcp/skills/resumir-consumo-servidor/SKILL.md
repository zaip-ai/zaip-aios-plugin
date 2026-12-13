---
name: resumir-consumo-servidor
description: "Resuma no chat o consumo de CPU, memória e disco da VPS ou servidor pelo Grafana, nas últimas seis horas ou no período solicitado."
---

# Resumir consumo do servidor

Use a fonte Prometheus do Grafana do ambiente solicitado, com node_exporter e [acesso de leitura](../configurar-acesso-grafana/SKILL.md). Confira a origem autorizada. O cliente lê `GRAFANA_URL`, `GRAFANA_DATASOURCE_UID` e `GRAFANA_TOKEN` do ambiente. Em caso de configuração ausente, indique o item necessário sem solicitar o segredo no chat.

A partir desta skill, execute `python -B scripts/resumo.py` para as últimas **6 horas**. Para “últimos 7 dias”, use `--periodo 7d`; também aceita minutos (`30m`) e horas (`24h`). Para “ontem”, datas de calendário ou um intervalo específico, converta os limites no fuso do projeto e passe ambos, por exemplo `--inicio 2026-12-07T00:00:00-03:00 --fim 2026-12-08T00:00:00-03:00`. Use `--instancia NOME` para o rótulo exato do servidor. Se houver vários, apresente-os separadamente ou confirme qual corresponde ao apelido indicado.

Entregue no chat o servidor, o período com fuso e uma tabela por recurso com média, pico observado e último valor válido em %. CPU mede tempo ocupado, memória mede a parcela indisponível da RAM e disco mede espaço indisponível por ponto de montagem. Destaque o volume com maior ocupação. Informe o horário do pico e da última amostra; sinalize dados atrasados, série parcial, indisponível ou com falha. As estatísticas usam amostras válidas na resolução da consulta. Evite declarar saturação contínua a partir de um único pico. Para métricas específicas por serviço, use [Consultar métricas Grafana](../consultar-metricas-grafana/SKILL.md).

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
