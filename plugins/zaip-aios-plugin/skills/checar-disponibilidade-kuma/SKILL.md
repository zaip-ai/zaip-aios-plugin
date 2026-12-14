---
name: checar-disponibilidade-kuma
description: "Veja se uma API, um MCP ou um servidor está online e consulte os monitores, o status e a latência do Uptime Kuma."
---

# Checar disponibilidade com Uptime Kuma

Localize o inventário autorizado de alvos, monitor IDs e sonda externa à VPS. Uma consulta de estado usa os monitores existentes. Para instalação autorizada, declare o serviço e a configuração de coleta no repositório, com persistência e acesso privado a `/metrics`. Configure monitor HTTP com código e conteúdo de saúde para API, TCP ou heartbeat para o serviço definido e negociação MCP com initialize e tools/list para a prova funcional. Um único HTTP 200 ou um servidor que responde ao ping tem alcance mais limitado. Nunca chame uma tool de negócio ou de e-mail para aferir disponibilidade.

Configure o scrape autenticado do endpoint `/metrics` do Kuma no Prometheus. Consulte `monitor_status` e `monitor_response_time` filtrando o monitor identificado. Leia HELP, unidade e mapeamento de status da versão em uso. Preserve estados de manutenção, pendente e desconhecido. Confirme `up` do coletor e o horário do último heartbeat ou checagem do monitor. A hora do scrape pode ser posterior à última sonda. Sem amostra recente ou monitor esperado, reporte desconhecido. Para consulta por Grafana, use a [skill de leitura](../consultar-metricas-grafana/SKILL.md).

Informe alvo, região da sonda, horário da observação, disponibilidade, latência e qual camada foi verificada. Se a origem do monitor estiver indisponível, registre essa lacuna separadamente de um serviço comprovadamente fora do ar. Produza histórico por janela apenas se houver séries disponíveis. [Integração Prometheus do Uptime Kuma](https://github.com/louislam/uptime-kuma/wiki/Prometheus-Integration)

Para ler o monitor identificado pelo agente, use o [cliente Grafana](../consultar-metricas-grafana/scripts/consultar.py) com `--metrica kuma --monitor "API pedidos" --minutos 15`. Para latência, use `--metrica latencia-kuma` com o mesmo monitor e janela. Se houver nomes repetidos, confira o identificador e a instância nos rótulos antes de atribuir o resultado ao ambiente.

No [ensaio de recuperação](../ensaiar-restauracao-da-stack/SKILL.md), valide o painel, o desafio MFA e a seleção de monitores contra o backup. Durante a restauração, isole saídas para evitar alertas e callbacks duplicados.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
