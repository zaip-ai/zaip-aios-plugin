---
name: configurar-prometheus
description: "Faça a coleta de métricas por ambiente, valide alvos, regras de alerta e qualidade temporal."
---

# Configurar Prometheus e exporters

1. Localize configuração efetiva, versão, volumes, retenção, orçamento de disco e dono do deploy. Confirme rede privada e quais sinais são necessários. Confira node_exporter para host, cAdvisor para containers e redis_exporter para Redis quando presentes. Não publique endpoints de telemetria nem use IDs de clientes como rótulos.
2. Configure jobs, alvos, autenticação por referência, ambiente e serviço. Dimensione intervalo, timeout e retenção. Evite duplicar séries ou alertas. Valide com promtool check config e promtool check rules nos arquivos correspondentes. Teste regras sintéticas com promtool test rules.
3. Após autorização, publique pelo mecanismo existente, com versão anterior recuperável. Confira readiness, targets, última coleta e up por instância. up igual a 1 prova coleta. Teste separadamente a saúde de negócio. Trate série ausente, coleta falha e valor zero como estados distintos.
4. Teste alerta, recuperação e roteamento em canal de teste autorizado. Verifique cardinalidade e consumo após a mudança. Se houver regressão, restaure a configuração anterior autorizada e confira nova coleta.

[promtool](https://prometheus.io/docs/prometheus/latest/command-line/promtool/)

**Use quando pedirem** “Configure Prometheus para os containers”. Para configurar painéis use provisionar-grafana.
