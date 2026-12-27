---
name: configurar-acesso-grafana
description: "Configure acesso de leitura à API do Grafana e às fontes de métricas para um agente consultar o servidor sem usar o navegador."
---

# Configurar acesso do agente ao Grafana

Para provisionar fontes e painéis use provisionar-grafana. Para validar alvos e exporters use configurar-prometheus.

Confirme URL HTTPS, organização, ambiente e UID da fonte Prometheus que alimenta o [painel da VPS](../monitorar-infraestrutura/SKILL.md). Use o provider Grafana compatível para declarar conta de serviço e permissões. Separe a identidade de provisionamento da usada pelo agente. Restrinja org e fontes conforme os controles da edição instalada. Quando a edição não oferecer isolamento suficiente, disponibilize uma fonte ou organização dedicada. Configure token com expiração e rotação no cofre. Trate estado remoto como sensível se o provider escrever o token nele.

Conceda somente consulta. Teste a leitura por `POST /api/ds/query` com uma série conhecida, seguida de tentativa de acesso a uma fonte de teste fora do escopo e verificação das permissões efetivas. Teste token revogado. Compare o resultado com o painel na mesma janela. Entregue somente URL autorizada, UID, organização, escopo, nome da variável `GRAFANA_TOKEN` e evidências. A skill de [consulta de métricas](../consultar-metricas-grafana/SKILL.md) usa essa configuração. [Contas de serviço](https://grafana.com/docs/grafana/latest/administration/service-accounts/)

Use o domínio reservado no [mapa da stack](../configurar-dominios-da-stack/SKILL.md). Valide o login administrativo na rede autorizada e uma consulta real usando exclusivamente a identidade de leitura.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
