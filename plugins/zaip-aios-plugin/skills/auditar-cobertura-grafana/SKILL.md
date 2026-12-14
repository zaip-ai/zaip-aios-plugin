---
name: auditar-cobertura-grafana
description: "Confira se todo o backend está monitorado no Grafana. Audite logs, métricas, dados operacionais e dashboards por serviço e teste se o operador consegue investigar falhas sem sair do Grafana."
---

# Auditar a cobertura do backend no Grafana

Use quando o pedido for “está tudo monitorado?”, “quais serviços estão sem logs?” ou “os dashboards funcionam?”. Para uma leitura pontual de CPU, memória ou disponibilidade, use [consultar métricas](../consultar-metricas-grafana/SKILL.md).

## Estabelecer o que precisa aparecer

Confirme ambiente, organização, período e perfil de leitura do operador. Obtenha o inventário vigente de implantação, incluindo APIs, workers, filas, tarefas agendadas, bancos, integrações e componentes gerenciados usados pelo backend. Confronte o declarado com o que está em execução ou teve atividade na janela. Registre a fonte, a revisão ou a data e as exclusões justificadas. Se houver apenas o catálogo de dashboards, a visibilidade dos componentes ausentes continua desconhecida.

Para cada componente liste os sinais necessários para responder a uma pergunta operacional. Em APIs, verifique tráfego, latência e erros. Em filas e workers, verifique volume pendente, idade do item mais antigo, falhas e tentativas. Em tarefas periódicas, procure última execução, duração e resultado. Para bancos e dependências, considere conexões, saturação, erros e o impacto na aplicação. Inclua traces quando a jornada distribuída exigir esse sinal. Use a cadência de emissão, o atraso de ingestão esperado e a retenção contratada para definir janelas e limites de frescor.

## Conferir o que o operador vê

1. Acesse a organização aprovada com o [perfil de leitura](../configurar-acesso-grafana/SKILL.md). Liste dashboards e fontes que esse perfil consegue abrir. Na interface ou pela API de leitura disponível, identifique UID, pasta, painel, fonte, variáveis e filtros de ambiente e serviço. Resolva variáveis com valores reais. Um JSON provisionado comprova configuração.
2. Para cada painel necessário, execute a consulta no Grafana com os filtros e o intervalo usados pelo operador. Confira erros por consulta, inclusive em respostas HTTP 200, campos, rótulos, unidade, timestamps e valores nulos. Abra o dashboard e verifique a visualização, legenda, transformações e filtros. Troque de serviço ou ambiente quando o painel for compartilhado e confira se o dado exibido corresponde ao selecionado. Se houver apenas API, registre consulta verificada e renderização pendente.
3. Em Explore ou no painel de logs, localize um evento conhecido do serviço usando janela e identificador aprovados. Valide fonte (por exemplo, Loki), ambiente, serviço, horário e nível, além da disponibilidade do histórico requerido. Compare com uma execução conhecida para workers esporádicos. Registre apenas referência e horário, omitindo payloads, tokens e dados pessoais. Um painel de CPU do host não comprova logs da aplicação.
4. Refaça uma investigação representativa por jornada crítica, partindo do painel de visão geral. Siga um erro ou atraso já observado até o componente, suas métricas, os logs correspondentes e, quando aplicável, o trace. Preserve janela, ambiente e correlação por request ID, job ID ou outro identificador disponível. Registre o dashboard e o painel de cada passagem, inclusive quando o caminho exigir console do provedor, SSH ou consulta direta ao banco. Use evidência histórica quando disponível. A auditoria é de leitura.

## Entregar cobertura e lacunas

Entregue uma matriz por ambiente com componente, sinais exigidos, última amostra ou evento, dashboard/painel, estado e evidência. Use **comprovado** quando o perfil do operador puder consultar os sinais esperados e visualizar o painel com dados do componente. Use **lacuna** para defeitos observados, como fonte quebrada, filtro incorreto, ausência confirmada de coleta ou dependência de console externo. Use **inconclusivo** para acesso insuficiente, inventário incompleto ou ausência de atividade verificável na janela. Um zero medido, uma consulta vazia e uma coleta atrasada têm resultados distintos.

Informe quantos componentes estão comprovados sobre o total inventariado e quantas jornadas puderam ser investigadas inteiramente no Grafana. Conserve inconclusivos no denominador. Só declare cobertura integral com inventário conciliado, todos os requisitos comprovados e jornadas concluídas. Para cada lacuna, indique impacto, correção proposta e reteste observável. Exemplo: se a API e o worker têm dashboards e apenas a API tem logs consultáveis, apresente a cobertura parcial e identifique qual evidência falta para o worker.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
