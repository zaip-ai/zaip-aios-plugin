---
name: monitorar-infraestrutura
description: "Monte um dashboard Grafana de CPU, memória, disco e rede da VPS ou investigue um pico de consumo por projeto e serviço Docker Compose usando Prometheus, Node Exporter e cAdvisor."
---

# Monitorar infraestrutura com Grafana

Consulte primeiro um intervalo curto e o serviço afetado. Amplie apenas se houver desvio ou lacuna. Registre período, ambiente, revisão e métrica agregada. Reutilize o painel existente e verifique a origem dos dados antes de criar outro.

Identifique o host, o ambiente, os projetos Compose e o intervalo com fuso. Para “quem consumiu memória ontem?”, consulte o histórico disponível em leitura. Para “monte o dashboard”, localize o repositório que entrega a configuração de monitoramento. Confira os coletores e as permissões já disponíveis no ambiente.

## Preparar o painel

1. No projeto Compose de monitoramento, configure o Prometheus para coletar Node Exporter e cAdvisor em rede privada. Confira se os coletores enxergam o host e os contêineres corretos. Dimensione a retenção e o volume persistente conforme a janela de investigação e o espaço disponível. Restrinja os acessos ao Grafana e aos coletores.
2. Use séries do Node Exporter para CPU ocupada, memória disponível, rede e espaço disponível por filesystem. Use cAdvisor para CPU em núcleos e memória de trabalho por contêiner. Confira nas séries reais as etiquetas de projeto e serviço do Compose e quais contêineres ficaram sem identificação. Para métricas internas do Redis, inclua o Redis Exporter quando esse serviço fizer parte da aplicação.
3. Provisione pelo Git a fonte Prometheus no Grafana com UID `prometheus` e o provedor de dashboards apontando para o diretório montado. Adapte o [painel inicial de VPS e projetos](./assets/vps-projetos.json) e entregue o JSON pelo mesmo pipeline da configuração. O modelo pressupõe uma VPS por fonte de dados, coleta a cada 60 segundos ou menos e etiquetas padrão do Compose exportadas pelo cAdvisor. Em fontes com várias VPS, acrescente um rótulo comum de host e filtre todas as consultas por ele.
4. Confirme que os alvos estão ativos no Prometheus, que há amostras recentes de cada coletor e que o Grafana renderiza os serviços esperados de dois projetos. Confira o uso de memória de um serviço contra a série correspondente no mesmo instante. Uma consulta vazia ou desatualizada deve aparecer como falta de dados. Para disponibilidade externa, posicione a sonda do Uptime Kuma fora da VPS monitorada.

## Investigar um pico

Compare o intervalo do pico com uma janela anterior equivalente. Localize o recurso saturado no host, abra o consumo por projeto e serviço no mesmo período e confira a revisão implantada. Reporte unidade, horário, valor observado, fonte e hipótese. Atribua causa somente com evidência adicional, como logs de um worker ou uma mudança de carga. Se faltar acesso ou histórico, registre qual série e qual intervalo faltam. Encaminhe métricas de uma jornada da aplicação para [instrumentar aplicação](../instrumentar-aplicacao/SKILL.md).

Para acesso programático, use [configurar acesso do agente](../configurar-acesso-grafana/SKILL.md) e [consultar métricas](../consultar-metricas-grafana/SKILL.md). Para saúde de endpoints, siga [checar disponibilidade no Kuma](../checar-disponibilidade-kuma/SKILL.md).

Na [instalação da stack](../instalar-stack-1-vps/SKILL.md), confira a origem das métricas do host, a idade da última coleta e o painel por ambiente. Exercite ausência de série: o operador deve enxergar estado desconhecido. Uma sonda fora dessa VPS é necessária para observar sua perda completa.

Em uma VPS, confira no Grafana o estado esperado do beta e a quantidade de contêineres ativos. Quando a janela está fechada e todos pararam, a ausência das séries da fila de beta é esperada. Se o beta era esperado ativo, investigue a falha de coleta. Mantenha a sonda de produção permanente. No par de VPS, monitore beta e produção no nó ativo e verifique separadamente o estado de reserva do outro nó.

Para observar a perda completa da VPS, copie o [Worker de disponibilidade](./assets/sonda-externa/worker.mjs) e o [exemplo Wrangler](./assets/sonda-externa/wrangler.example.jsonc). Associe seu KV, defina o domínio e os caminhos de leitura, cadastre o webhook autorizado como secret ALERT_URL e confira a franquia da conta antes do deploy. O cron usa duas falhas seguidas para abrir incidente e uma recuperação para encerrá-lo. Valide a entrega com destinatário de teste.

Para conferir a cobertura de todo o backend e investigar falhas sem sair dos painéis, use a [auditoria de cobertura no Grafana](../auditar-cobertura-grafana/SKILL.md).

Na infraestrutura compartilhada, compare por ambiente, projeto e serviço a pressão antes, durante e depois da publicação. Relacione CPU consumida, espera pelo hipervisor (steal), limitação por cota, memória, reinícios, conexões e latência. Meça idade do job mais antigo, tentativas, falhas finais e resultados persistidos. Separe sondas do tráfego de clientes. Para logs externos, comprove uma entrega recente na origem e no destino. Um receptor saudável pode estar sem fluxo. Correlacione com os vizinhos antes de atribuir a causa ao provedor.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
