---
name: provisionar-grafana
description: "Configure fontes Prometheus, pastas, painéis e alertas reproduzíveis no Grafana."
---

# Provisionar Grafana e painéis

1. Confirme organização, ambiente, origem da configuração e acesso mínimo. Para permissões use configurar-acesso-grafana. Descubra UIDs existentes. Identifique se o painel é provisionado antes de editar a interface. Preserve alterações legítimas e não habilite remoção automática.
2. Configure datasource pela rede interna com segredo referenciado. Fixe UIDs de fonte e painel por ambiente. Valide consulta simples e amostra recente antes de escrever o dashboard. Comece por disponibilidade, erros, latência, saturação e filas com filtros de ambiente, serviço e nó. Defina unidade, fuso, janela e estado sem amostras.
3. Teste provisionamento e segunda aplicação sem duplicatas em ambiente isolado. Após autorização, publique pela fonte responsável. Compare a consulta no Prometheus com o painel no mesmo período e rótulos. Confira permissões, alerta de ausência e recuperação. Não dispare notificações reais em teste.
4. Entregue UIDs permitidos, cobertura, lacunas e reversão. Para interpretar métricas já coletadas use consultar-metricas-grafana.

[Provisionamento](https://grafana.com/docs/grafana/latest/administration/provisioning/)

**Use quando pedirem** “Configure Grafana com datasource Prometheus e dashboards”. Para verificar lacunas use auditar-cobertura-grafana.
