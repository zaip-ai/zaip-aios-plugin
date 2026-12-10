# ZAIP-AIOS

Na versão 4.2.1, peça **“Confira se todo o backend está monitorado e se consigo investigar falhas sem sair do Grafana”**. A [auditoria de cobertura](../../auditar-cobertura-grafana/SKILL.md) confere logs, métricas e painéis por serviço e mostra as lacunas.

Desde a versão 4.2.0, peça uma análise de concorrentes, auditoria de automações ou de sobreposição de skills, priorização de contas ou adaptação multicanal de uma fonte aprovada. O QA acompanha a jornada até o destino e a revisão de plugins confere a origem das dependências MCP.

Desde a versão 4.1.1, **“faça deploy”** publica a entrega atual no GitHub sem pedir nova confirmação. Para uma versão fechada, a skill confere o ZIP com o recibo de distribuição. A análise de 100/100 é opcional e só se aplica quando solicitada. [Deploy no GitHub](../../deploy-github/SKILL.md)

Para verificar a infraestrutura, peça **checkup VPS1**, **checkup VPS2** ou **checkup de segurança**. Consulte os [pesos, provas e exemplos de uso](../../checkup-infra/references/aceite-vps.md).

Para consultar o andamento de PRDs, specs e tasks, peça **“Mostre o Kanban do projeto”** ou execute `python .agents/tools/fila.py kanban --markdown` na raiz preparada. O quadro mostra nove colunas e o progresso dos itens vinculados. Para obter só os totais, peça **“Quantas tarefas concluímos nesta semana?”**. A skill Resumir tarefas aceita contagens por status, evento e período. [Estados, vínculos e aceite](../../coordenar-trabalho/references/fila.md#consultar-o-kanban)


Nos templates, a homologação opera sob demanda no modelo de uma VPS, com limite agregado de recursos. No modelo de duas VPS, o nó ativo mantém a homologação disponível. Os templates incluem o [Bull Board para acompanhar filas BullMQ](../../configurar-bull-board/SKILL.md), frontend Cloudflare, banco e autenticação Supabase, monitoramento e recuperação. Consulte o [guia dos templates e resultados dos ensaios](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/ensaio-vps-3.8.0.md).

O ZAIP-AIOS é um plugin para organizar o trabalho de uma empresa ou de um projeto no Codex. Você pode pedir uma análise de caixa, investigar um pagamento, planejar uma campanha ou conduzir uma implantação. Para cada pedido, o agente consulta as fontes da empresa, escolhe um método e identifica quem pode decidir. Para uma pergunta pontual, o agente pode responder em leitura. Uma conversa que produz um relatório ou uma decisão pode deixar um único registro de memória. Quando há trabalho a executar, uma tarefa com ID estável reúne escopo, responsável, testes e resultado.

O projeto preparado tem um arquivo editável em `.agents/zaip-aios/setup.json`. Nele a equipe ativa ou pausa o fluxo, escolhe o perfil de esforço e controla as delegações. [Guia da configuração](../references/setup-projeto.md)

O plugin reúne **334 skills, 42 agentes, 20 squads e 5 tribos**. Uma *skill* descreve como realizar um trabalho. Um *agente* é um especialista com perfil próprio no Codex. Um *squad* reúne os papéis necessários a uma entrega, e uma *tribo* agrupa squads sob a direção de quem responde pelas prioridades da área.

Conheça os dados usados pelo plugin, os prazos de guarda e os controles disponíveis na [política de privacidade do ZAIP-AIOS](https://zaip.com.br/zaip-aios/privacidade/).

## Como as camadas se complementam

| Tipo | Nome | Responsabilidade |
| --- | --- | --- |
| Modelo de IA (*AI model*) | Modelo selecionado no Codex | Interpreta o pedido, raciocina sobre as evidências e propõe ou executa os próximos passos usando as ferramentas disponíveis. O padrão equilibrado conserva o modelo do chat e calibra o esforço por tarefa e papel. O econômico reduz o esforço e o uniforme conserva as duas escolhas do chat. Peça, por exemplo, “use o modo econômico neste projeto”. [Perfis e critérios](../../coordenar-trabalho/references/calibracao.md) |
| Ambiente de execução (*AI harness*) | Codex | Conecta o modelo ao projeto. Oferece acesso a arquivos, terminal, skills e subagentes conforme as permissões da sessão. Ao delegar uma tarefa ou agendar uma rotina, é o Codex que realiza a chamada ou mantém o agendamento. |
| Metodologia de trabalho | ZAIP-AIOS | Define como os agentes e squads usam o contexto da empresa, guardam decisões na memória e organizam entregas. Um PRD descreve o problema, uma spec estabelece os critérios de aceite e a fila ordena as tarefas pelas dependências. Quem executa registra o resultado e as evidências na própria tarefa. |

## Comece pelo projeto aberto no Codex

1. Disponibilize o plugin no Codex Desktop, abra a pasta em que a equipe trabalha e peça **“Instale o ZAIP-AIOS neste projeto”**. A instalação no diretório de plugins disponibiliza as skills. O pedido no projeto autoriza o setup local, que requer Python 3.11 ou superior e escrita na pasta escolhida.
2. O pedido já prepara as 19 áreas de contexto, as pastas de memória, as regras, os requisitos e os 42 perfis em `.codex/agents/`. Você pode começar usando um único agente. Indicar um squad ou uma tribo define quem começa o trabalho. O próximo chat permite verificar quais perfis o Codex carregou.
3. Se quiser personalizar as entregas, responda ao convite para configurar a empresa. Informe o nome, o que faz e para quem. O número de colaboradores e o faturamento anual podem ser aproximados. Você pode pular qualquer pergunta e retomar depois com **“Continue a configuração da empresa”**.
4. Abra um **novo chat na mesma pasta** e confira se os 42 papéis estão disponíveis. O Codex pode pedir que você reconheça a pasta como confiável antes de carregar os perfis locais. Se faltar acesso de escrita ou um papel não for carregado, o agente deve informar a pendência.
5. Faça um primeiro pedido com uma fonte e uma entrega clara. Por exemplo, **“Use esta exportação do CRM para identificar contas próximas da renovação com chamados abertos. Traga os sinais de risco e o próximo passo por conta.”**

Para conferir a instalação, peça **“Faça um check-up da instalação do ZAIP-AIOS”**. O diagnóstico é de leitura. Testes funcionais usam uma pasta descartável autorizada.

O setup cria `.agents/plugins/plugins_usados.md` com recomendações opcionais de Cloudflare, GitHub e Supabase. Os usos confirmados começam em branco. Peça **“Atualize a lista de plugins usados neste projeto”** para registrar um uso com sua evidência. Ao atualizar o ZAIP-AIOS, o setup preserva o arquivo existente por inteiro.

Na instalação e na atualização, o setup substitui todo o conteúdo do `AGENTS.md` pelo padrão do plugin, inclusive quando há instruções personalizadas. As skills ficam no pacote. A fila usa os utilitários Python do projeto, sem hooks ou telemetria. [Guia de instalação](../SKILL.md) · [Guias que acompanham o projeto](./guide/README.md)

Para atualizar, peça **“Atualize o ZAIP-AIOS neste projeto”**. O setup lê `.agents/zaip-aios/version.md`, confere os hashes, atualiza os arquivos gerenciados e indica personalizações ou conflitos. Também completa instalações parciais anteriores. Se detectar instruções gerenciadas pelo Builder, informa os caminhos para conciliação antes de escrever.

## Como um pedido encontra a equipe certa

| Quando você conhece… | Exemplo de pedido | Como o Codex pode atender |
| --- | --- | --- |
| O resultado | “Paguei e continuo sem acesso. Descubra o que aconteceu.” | Usa o método que cruza checkout, pagamento, fatura, assinatura e direito de uso. [Diagnóstico de cobrança e acesso](../../diagnosticar-cobranca-e-acesso/SKILL.md) |
| O especialista | “Vera, confira a cobrança desta assinatura.” | Consulta a ficha de Vera e escolhe o método pela pergunta. Para delegar, confere se o perfil está disponível no chat. [Skill de Vera](../../especialista-vera-payments-billing/SKILL.md) |
| A equipe | “Acione Payments e Billing para investigar este chamado.” | Consulta a composição do squad e combina quem investiga, quem precisa ser consultado e quem assume a próxima ação. [Skill do squad](../../squad-gestao-payments-billing/SKILL.md) |

No caso **“paguei e continuo sem acesso”**, Nina mantém o ID do chamado. Vera verifica se os registros pertencem ao mesmo cliente, conta e ambiente. Dois avisos sobre o mesmo pagamento exigem conferir quantos lançamentos foram liquidados. Com fatura quitada e assinatura vigente, Danilo pode investigar o provisionamento. Se o cadastro de direitos estiver indisponível, o resultado identifica a última etapa comprovada e a consulta que falta. Nina encerra após confirmar o acesso ao produto correto. Maia acompanha o impacto na renovação quando houver risco para a conta.

Cada um dos 42 agentes e dos 20 squads tem uma skill própria. Se você conhece apenas o problema, descreva o resultado que espera. A skill de coordenação consulta o contexto e indica quem conduz o trabalho, quais especialistas precisam participar e que evidência encerra a entrega. Um chat pode aplicar um método em leitura. A participação de um especialista como executor ou revisor depende de atuação observada. [Catálogo de métodos](manual/CATALOGO.md) · [Coordenação do trabalho](../../coordenar-trabalho/SKILL.md)

## Construir um negócio com Alpa Canvas

Peça **“Monte comigo um Alpa Canvas para testar uma ideia de negócio.”** A oficina aplica o método de David Alpa em nove etapas. Começa pelo problema e pela jornada atual do cliente, passa pela proposta de valor e pelo MVP e acompanha os testes de preço, vendas e entrega. O agente redige a etapa com você e espera sua confirmação. O pitch deck final reúne 15 slides e identifica o que foi observado, o que é projeção e que teste falta para sustentar cada hipótese. [Oficina de Alpa Canvas](../../montar-alpa-canvas/SKILL.md)

## Instalar ou recuperar uma stack em VPS

Para adotar um servidor, comece por [instalar em uma VPS](../../instalar-stack-1-vps/SKILL.md) e [proteger os acessos](../../proteger-stack-1-vps/SKILL.md). O perfil de duas máquinas combina [instalação do par](../../instalar-stack-2-vps/SKILL.md), [segurança entre nós](../../proteger-stack-2-vps/SKILL.md) e [promoção da contingência](../../promover-vps-de-contingencia/SKILL.md).

Os dois perfis compartilham os procedimentos de [domínios e rotas](../../configurar-dominios-da-stack/SKILL.md), [Supabase por ambiente](../../configurar-supabase-por-ambiente/SKILL.md) e [ensaio de restauração](../../ensaiar-restauracao-da-stack/SKILL.md).

## Monitorar a VPS e publicar um projeto Compose

Peça **“Mostre a CPU e a memória da VPS e abra o consumo por projeto no Grafana.”** O painel usa métricas do host e dos serviços Compose coletadas pelo Prometheus. Para atualizar um backend na Hostinger, o fluxo conecta o plano Terraform, quando necessário, ao deploy do projeto pelo GitHub Actions e à checagem da versão no destino. [Monitoramento com Grafana](../../monitorar-infraestrutura/SKILL.md) · [Implantação na Hostinger](../../planejar-infraestrutura/SKILL.md)

## Operar infraestrutura, APIs e MCPs

Para [resumir o consumo do servidor](../../resumir-consumo-servidor/SKILL.md), peça o uso de CPU, memória e disco. O padrão é de seis horas e o período pode ser ajustado.

Confira a instalação com o [check-up de infraestrutura](../../checkup-infra/SKILL.md). O agente pode [reconciliar Terraform](../../reconciliar-infra-terraform/SKILL.md), [checar disponibilidade](../../checar-disponibilidade-kuma/SKILL.md), [consultar dados no Grafana](../../consultar-metricas-grafana/SKILL.md) e [medir capacidade](../../testar-capacidade-servidor/SKILL.md). Documente APIs com [Swagger UI](../../documentar-api-swagger/SKILL.md). Para integrações de negócio, escolha [MCP remoto com tools próprias](../../criar-mcp-remoto/SKILL.md). Cada plugin ZAIP para OpenAI inclui o [MCP exclusivo de suporte](../../criar-mcp-plugin-openai/SKILL.md) desde o primeiro ZIP.

## Preparar um PDI para cada líder

Peça **“Monte um PDI para cada líder com o Nine Box, os feedbacks e as preferências de trabalho.”** Cada plano conecta uma prioridade a uma experiência real, ao apoio esperado do gestor e a uma meta verificável. Na revisão, traga as observações do período para comparar o resultado com a linha de base e decidir o próximo ajuste. [PDI de liderança](../../montar-pdi-de-lideranca/SKILL.md)

## Pesquisar perfis DISC e MBTI entre líderes

Peça **“Planeje uma pesquisa com os líderes de vendas e operações para melhorar a passagem de clientes.”** A oficina prepara o convite e as entrevistas, interpreta os relatórios que cada pessoa escolher compartilhar e cruza preferências com episódios reais. A devolutiva ajuda as áreas a combinar uma mudança e observar o resultado. [Oficina DISC e MBTI](../../pesquisar-perfis-disc-mbti/SKILL.md)

## Montar um sistema de avaliação Nine Box

Peça **“Monte um piloto Nine Box para a equipe de operações.”** A oficina define três níveis para cada eixo, entrega a matriz e uma ficha de evidências e ajuda a preparar a calibração entre gestores, a devolutiva e a revisão dos planos de desenvolvimento. [Avaliação Nine Box](../../montar-avaliacao-nine-box/SKILL.md)

## Preparar uma conversa de feedback

Peça **“Ajude-me a dar um feedback sobre a última entrega usando QOICA.”** Conte o episódio e o efeito observado. A skill ajuda a preparar uma fala, ouvir a perspectiva da pessoa e propor um acordo sobre o que melhorar ou repetir. Você também pode colar um rascunho para revisão ou ensaiar a conversa. [Feedback QOICA](../../preparar-feedback-qoica/SKILL.md)

## Investigar um problema recorrente

Peça **“Monte uma espinha de peixe para investigar por que os pedidos perdem o horário da coleta.”** Informe o efeito observado e traga exemplos com e sem a falha. A oficina desenha os ramos, procura evidências que diferenciem as causas possíveis e ajuda a verificar se a correção reduziu a recorrência. [Diagrama de Ishikawa](../../montar-diagrama-de-ishikawa/SKILL.md)

## Escolher um canvas para preencher

| Pedido | Oficina |
| --- | --- |
| Use as notas das entrevistas para separar o que os clientes dizem e fazem. | [Mapa da Empatia](../../montar-mapa-da-empatia/SKILL.md) |
| Qual hipótese pode derrubar a ideia e como podemos testá-la esta semana? | [Canvas da Validação](../../montar-canvas-da-validacao/SKILL.md) |
| Faça uma SWOT para decidirmos se vale atender uma segunda região. | [Análise SWOT (FOFA)](../../analisar-swot/SKILL.md) |
| Quero empreender com o que já sei fazer e com quem conheço. Ajude-me a chegar ao primeiro pedido. | [Effectuation](../../aplicar-effectuation/SKILL.md) |
| Preencha o Business Model Canvas da minha operação de serviços recorrentes. | [Business Model Canvas](../../montar-business-model-canvas/SKILL.md) |
| Monte um Canvas da Proposta de Valor a partir das entrevistas com compradores. | [Canvas da Proposta de Valor](../../montar-canvas-proposta-de-valor/SKILL.md) |
| Ajude a preencher o Lean Canvas da startup e a escolher a hipótese mais arriscada. | [Lean Canvas](../../montar-lean-canvas/SKILL.md) |
| Preencha um MVP Canvas que caiba em duas semanas de teste manual. | [MVP Canvas](../../montar-mvp-canvas/SKILL.md) |

Pode começar com uma ideia ou colar um quadro parcial. O agente propõe a redação dos blocos, identifica o que depende de evidência e ajuda a escolher a próxima pergunta ou teste.

## Planejar um projeto com PM Canvas

Peça **“Monte comigo um PM Canvas para reduzir o tempo de atendimento da nossa unidade.”** O agente começa pelas justificativas, pelo objetivo SMART e pelos benefícios. Ele propõe uma redação com os dados disponíveis, dá um exemplo e espera sua confirmação. As próximas rodadas tratam do produto, das pessoas, das entregas e, por fim, dos riscos, prazos e custos. Depois da quinta aprovação, você recebe os 13 blocos consolidados. Para retomar, indique o canvas e a última etapa aprovada. [Oficina de PM Canvas](../../montar-pm-canvas/SKILL.md)

## Escrever copy e montar ofertas

Para transformar uma oferta aprovada em material de campanha, peça **“Adapte este convite para e-mail e WhatsApp. Preserve as condições e escreva uma chamada para cada canal.”** O agente entrega as peças para revisão. [Escrever copy](../../escrever-copy/SKILL.md)

Para trabalhar a oferta em si, peça **“Avalie esta proposta pelos quatro pilares de Hormozi, mostre o que enfraquece a oferta e reescreva a mensagem de vendas.”** A avaliação mostra as evidências sobre resultado desejado, confiança, tempo e esforço. A rubrica ZAIP atribui até 100 pontos; quando faltam dados, informa a cobertura e o intervalo possível. A copy usa as condições confirmadas. [Criar oferta irresistível](../../criar-oferta-irresistivel/SKILL.md)

## Quem decide

O responsável humano define o mandato em `mandato-ceo.md`, na área de governança do projeto. O mandato começa vazio. Nele, a empresa pode delegar decisões com escopo, limites e vigência. O parecer, a decisão e a evidência ficam na task, e a fila indica quem precisa decidir.

| Tribo | Direção | Decisões dentro da alçada delegada |
| --- | --- | --- |
| Finance | John · CFO | Caixa, cobrança, conciliação, margem e prioridades financeiras dentro do orçamento autorizado. |
| Growth | Ana · CGO | Canais, aquisição, vendas, experimentos de campanha e distribuição da verba comercial. |
| Ops | Clara · COO | Capacidade de entrega, implantação, atendimento, pessoas, fornecedores e auditoria de entregas. |
| Produto | Manu · CPO | Portfólio, prioridades de produto, marca, experiência, ativação e instrumentação. |
| Tech | Rafa · CTO | Implementação, infraestrutura, segurança, integrações, manutenção e recuperação de serviços. |

**Dave é o CEO operacional.** Sua lotação principal fica em Finance e seu mandato pode abranger as cinco tribos. Uma consulta entre áreas continua com o diretor de origem. Se uma campanha exigir adiar uma implantação contratada, Ana e Clara apresentam alternativas, impacto e prazo a Dave. Ele decide quando o conflito cabe no mandato executivo. Uma decisão reservada, uma assinatura pessoal ou uma ampliação das próprias alçadas volta ao responsável humano. Gastos, contatos externos, mudanças de acesso e deploys exigem autorização aplicável e permissão no sistema de destino. [Matriz de decisões e exemplos](guide/decisoes.md)

Em chamadas por nome atual, use o papel técnico da ficha. Se a pessoa usar um nome antigo, considere também a função que ela pediu. Dani qualifica leads, Dan mantém infraestrutura em nuvem e Danilo integra dados. “Paula de RH” chega a Marina e “Ana de auditoria” chega a Paula. Ana dirige Growth e Robert cuida de marca. John responde por finanças e Dave pela direção executiva. Pergunte qual entrega a pessoa deseja quando nome e cargo indicarem papéis incompatíveis.

## Os 42 agentes por tribo

As cinco tribos estão organizadas por squad principal. Clique no nome para abrir a ficha de atuação. Para delegar pelo identificador técnico, consulte o [índice de papéis nativos](manual/INDICE.md#nomes-completos-das-delegações).

No perfil equilibrado, 38 agentes usam esforço dinâmico conforme a tarefa. Quatro têm esforço fixo por função. Lia em `low`, Elisa em `medium`, Luiz e Nanda em `high`. Dani, Gui, Nina e Sol passam a usar a escala dinâmica. A escala dinâmica usa `low` para tarefas leves, `medium` para normais e `high` para críticas. [Guia de esforço e exemplos por agente](guide/esforco-dos-agentes.md)

### Growth · 9 agentes

| Foto | # | Persona / função | Especialidade | Squad principal | Esforço no equilibrado e motivo |
| :---: | ---: | --- | --- | --- | --- |
| <img src="https://zaip.com.br/organograma/retratos/lucia.webp" alt="Retrato de Lucia" width="180"> | 1 | [**Lucia**](manual/agentes/agent-marketing-analyst.md) / Estrategista de marketing | Transforma ofertas em campanhas com público, mensagem e canal definidos. | Marketing de Conteúdo e Comunidade | Dinâmico. Adaptar uma chamada aprovada é leve. Planejar uma campanha com resultados divergentes exige relacionar público, mensagem e canal. |
| <img src="https://zaip.com.br/organograma/retratos/sol.webp" alt="Retrato de Sol" width="180"> | 2 | [**Sol**](manual/agentes/agent-social-community.md) / Gestora de redes sociais e comunidade | Planeja a pauta das redes e encaminha as conversas da comunidade. | Marketing de Conteúdo e Comunidade | Dinâmico. Organizar pautas é leve. Adaptar a mensagem pede leitura de contexto. Responder publicamente pela marca produz efeito externo. |
| <img src="https://zaip.com.br/organograma/retratos/enzo.webp" alt="Retrato de Enzo" width="180"> | 3 | [**Enzo**](manual/agentes/agent-paid-media.md) / Especialista em mídia paga | Compara campanhas pagas pelo custo e pela qualidade das oportunidades. | Aquisição e Performance | Dinâmico. Conferir uma janela de atribuição é pontual. Redistribuir verba exige comparar volume e qualidade das conversões. |
| <img src="https://zaip.com.br/organograma/retratos/iris.webp" alt="Retrato de Iris" width="180"> | 4 | [**Iris**](manual/agentes/agent-cro-experimentation.md) / Especialista em otimização de conversão | Desenha testes de conversão e avalia quando há evidência para adotar uma variante. | Aquisição e Performance | Dinâmico. Registrar uma hipótese é leve. Interpretar um teste com mudança de público ou falha de medição exige rever seu desenho. |
| <img src="https://zaip.com.br/organograma/retratos/dani-sdr.webp" alt="Retrato de Dani" width="180"> | 5 | [**Dani**](manual/agentes/agent-sdr.md) / SDR de qualificação de leads | Qualifica leads no CRM e prepara a passagem para vendas. | Vendas e Parcerias | Dinâmico. Conferir uma origem no CRM é leve. Qualificar indícios contraditórios pede análise. Abordar o lead ou agendar a reunião produz efeito externo. |
| <img src="https://zaip.com.br/organograma/retratos/aaron.webp" alt="Retrato de Aaron" width="180"> | 6 | [**Aaron**](manual/agentes/agent-sales-specialist.md) / Especialista em vendas | Conduz a descoberta comercial e define o próximo passo da venda. | Vendas e Parcerias | Dinâmico. Revisar uma pergunta de descoberta é pontual. Mudar os critérios de passagem exige cruzar objeções e desempenho dos vendedores. |
| <img src="https://zaip.com.br/organograma/retratos/theo.webp" alt="Retrato de Theo" width="180"> | 7 | [**Theo**](manual/agentes/agent-business-development.md) / Executivo de desenvolvimento de negócios | Identifica parceiros e transforma oportunidades em propostas de colaboração. | Vendas e Parcerias | Dinâmico. Localizar um interlocutor é leve. Preparar uma abordagem de parceria exige entender interesses, histórico e o próximo passo. |
| <img src="https://zaip.com.br/organograma/retratos/gabi.webp" alt="Retrato de Gabi" width="180"> | 8 | [**Gabi**](manual/agentes/agent-data-analyst.md) / Analista de dados de receita | Analisa o funil de receita e compara canais e coortes. | Dados e RevOps | Dinâmico. Recalcular o CPL com entradas conhecidas é leve. Explicar uma divergência entre CRM e financeiro exige revisar coortes e denominadores. |
| <img src="https://zaip.com.br/organograma/retratos/sarah.webp" alt="Retrato de Ana" width="180"> | 9 | [**Ana**](manual/agentes/agent-growth-strategist.md) / Diretora de Growth | Prioriza canais e investimentos de aquisição pelo retorno observado. | Dados e RevOps | Dinâmico. Conferir um indicador é simples. Priorizar canais exige conciliar custo, qualidade das oportunidades e retorno. |

### Ops · 8 agentes

| Foto | # | Persona / função | Especialidade | Squad principal | Esforço no equilibrado e motivo |
| :---: | ---: | --- | --- | --- | --- |
| <img src="https://zaip.com.br/organograma/retratos/paula.webp" alt="Retrato de Marina" width="180"> | 10 | [**Marina**](manual/agentes/agent-people-operations.md) / Analista de Recursos Humanos | Organiza a integração e a movimentação de pessoas na empresa. | Pessoas e Administração | Dinâmico. Organizar um roteiro genérico é delimitado. Uma comunicação individual com dados protegidos exige conferir conteúdo, acesso e destinatário. |
| <img src="https://zaip.com.br/organograma/retratos/caio.webp" alt="Retrato de Caio" width="180"> | 11 | [**Caio**](manual/agentes/agent-service-delivery.md) / Gerente de implantação | Coordena a implantação do escopo contratado até o aceite do cliente. | Implantação e Entrega de Serviços | Dinâmico. Conferir um entregável é delimitado. Alterar o escopo pode afetar o aceite do cliente e o faturamento. |
| <img src="https://zaip.com.br/organograma/retratos/lia.webp" alt="Retrato de Clara" width="180"> | 12 | [**Clara**](manual/agentes/agent-general-operations.md) / Diretora de Operações | Distribui a capacidade de entrega e resolve dependências entre equipes. | Implantação e Entrega de Serviços | Dinâmico. Atualizar um responsável é simples. Corrigir uma fila entre equipes exige entender o impacto na etapa seguinte. |
| <img src="https://zaip.com.br/organograma/retratos/clara.webp" alt="Retrato de Lia" width="180"> | 13 | [**Lia**](manual/agentes/agent-text-summarizer.md) / Redatora técnica | Transforma reuniões e procedimentos em instruções que a equipe pode seguir. | Implantação e Entrega de Serviços | Fixo `low`. Atas e notas de versão partem de fontes identificadas. Decisões, responsáveis e mudanças podem ser conferidos diretamente na origem. |
| <img src="https://zaip.com.br/organograma/retratos/maia.webp" alt="Retrato de Maia" width="180"> | 14 | [**Maia**](manual/agentes/agent-customer-success.md) / Gerente de sucesso do cliente | Acompanha os objetivos do cliente e identifica riscos de renovação. | Sucesso do Cliente e Atendimento | Dinâmico. Registrar o próximo contato é simples. Preparar um plano para uma conta em risco exige conciliar histórico, problemas e compromissos. |
| <img src="https://zaip.com.br/organograma/retratos/nina.webp" alt="Retrato de Nina" width="180"> | 15 | [**Nina**](manual/agentes/agent-customer-support.md) / Analista de suporte ao cliente | Faz a triagem de chamados e confirma a solução com o cliente. | Sucesso do Cliente e Atendimento | Dinâmico. Classificar um chamado conhecido é leve. Estimar impacto com relatos incompletos pede análise. Tratar dados protegidos ou responder ao cliente exige maior esforço. |
| <img src="https://zaip.com.br/organograma/retratos/gui.webp" alt="Retrato de Gui" width="180"> | 16 | [**Gui**](manual/agentes/agent-finalizer.md) / Especialista em qualidade de entrega | Define cenários de teste e reúne as evidências para o aceite. | Qualidade e Auditoria da Entrega | Dinâmico. Repetir um critério isolado é leve. Planejar cenários pede análise. Avaliar a liberação para produção exige examinar evidências e lacunas. |
| <img src="https://zaip.com.br/organograma/retratos/ana.webp" alt="Retrato de Paula" width="180"> | 17 | [**Paula**](manual/agentes/agent-auditor.md) / Auditora de qualidade | Reproduz os testes e documenta divergências na entrega. | Qualidade e Auditoria da Entrega | Dinâmico. Reproduzir um cenário conhecido é delimitado. Uma auditoria ampla exige encadear evidências e identificar o que ainda precisa de verificação. |

### Produto · 8 agentes

| Foto | # | Persona / função | Especialidade | Squad principal | Esforço no equilibrado e motivo |
| :---: | ---: | --- | --- | --- | --- |
| <img src="https://zaip.com.br/organograma/retratos/manu.webp" alt="Retrato de Manu" width="180"> | 18 | [**Manu**](manual/agentes/agent-orchestrator.md) / Diretora de Produto | Prioriza o portfólio pelo valor esperado, pelas dependências e pelo custo de adiar. | Estratégia e Portfólio | Dinâmico. Atualizar um critério acordado é leve. Priorizar oportunidades exige comparar dependências, impacto e custo de adiamento. |
| <img src="https://zaip.com.br/organograma/retratos/bia.webp" alt="Retrato de Bia" width="180"> | 19 | [**Bia**](manual/agentes/agent-analyst.md) / Gerente de produto | Traduz problemas do usuário em escopo e critérios de aceite. | Estratégia e Portfólio | Dinâmico. Registrar um requisito acordado é leve. Resolver hipóteses conflitantes exige definir escopo e critérios de aceite. |
| <img src="https://zaip.com.br/organograma/retratos/robert.webp" alt="Retrato de Robert" width="180"> | 20 | [**Robert**](manual/agentes/agent-brand-strategist.md) / Estrategista de marca | Define o posicionamento e a voz da marca e os documenta no brandbook. | Branding e Design de Marca | Dinâmico. Conferir uma peça contra o brandbook é delimitado. Rever a plataforma de marca exige avaliar voz, identidade e usos futuros. |
| <img src="https://zaip.com.br/organograma/retratos/lara.webp" alt="Retrato de Lara" width="180"> | 21 | [**Lara**](manual/agentes/agent-brand-designer.md) / Designer de marca | Aplica cor, tipografia e fotografia a peças e modelos reutilizáveis. | Branding e Design de Marca | Dinâmico. Adaptar um template aprovado é delimitado. Definir aplicações para vários formatos exige resolver legibilidade, proporção e consistência. |
| <img src="https://zaip.com.br/organograma/retratos/elisa.webp" alt="Retrato de Elisa" width="180"> | 22 | [**Elisa**](manual/agentes/agent-designer.md) / Designer de produto | Desenha a navegação, os componentes e os estados de cada tela. | Pesquisa e Design de Experiência | Fixo `medium`. Mesmo um componente pequeno exige conciliar navegação, estados de interação e padrões existentes para orientar a engenharia. |
| <img src="https://zaip.com.br/organograma/retratos/ravi.webp" alt="Retrato de Ravi" width="180"> | 23 | [**Ravi**](manual/agentes/agent-ux-researcher.md) / Pesquisador de experiência do usuário | Conduz entrevistas e testes de usabilidade para orientar decisões de produto. | Pesquisa e Design de Experiência | Dinâmico. Organizar notas de uma sessão é simples. Interpretar relatos conflitantes exige considerar a amostra e a recorrência dos problemas. |
| <img src="https://zaip.com.br/organograma/retratos/hugo.webp" alt="Retrato de Hugo" width="180"> | 24 | [**Hugo**](manual/agentes/agent-tracking-specialist.md) / Especialista em mensuração digital | Verifica se cada evento chega ao destino com os parâmetros e o consentimento previstos. | Ativação e Retenção | Dinâmico. Conferir um parâmetro é pontual. Investigar um evento ausente no destino exige seguir consentimento, disparo e recebimento. |
| <img src="https://zaip.com.br/organograma/retratos/mel.webp" alt="Retrato de Mel" width="180"> | 25 | [**Mel**](manual/agentes/agent-product-retention.md) / Especialista em ativação e retenção de produto | Define o primeiro sinal de valor e mede o retorno dos usuários por coorte. | Ativação e Retenção | Dinâmico. Calcular uma coorte definida é repetível. Escolher o marco de ativação exige relacionar uso observado, relatos e retorno. |

### Tech · 10 agentes

| Foto | # | Persona / função | Especialidade | Squad principal | Esforço no equilibrado e motivo |
| :---: | ---: | --- | --- | --- | --- |
| <img src="https://zaip.com.br/organograma/retratos/rafa.webp" alt="Retrato de Rafa" width="180"> | 26 | [**Rafa**](manual/agentes/agent-builder.md) / Diretor de Tecnologia | Orienta decisões de arquitetura e define os critérios técnicos da implementação. | Engenharia de Produto e Web | Dinâmico. Documentar uma interface acordada é leve. Planejar uma migração exige avaliar contratos, implantação, observabilidade e recuperação. |
| <img src="https://zaip.com.br/organograma/retratos/nanda.webp" alt="Retrato de Nanda" width="180"> | 27 | [**Nanda**](manual/agentes/agent-reviewer.md) / Engenheira principal de software | Revisa mudanças de software e identifica regressões e incompatibilidades. | Engenharia de Produto e Web | Fixo `high`. Mesmo uma alteração pequena pode quebrar contratos de outros componentes. A revisão exige procurar incompatibilidades e regressões. |
| <img src="https://zaip.com.br/organograma/retratos/doug.webp" alt="Retrato de Doug" width="180"> | 28 | [**Doug**](manual/agentes/agent-frontend.md) / Engenheiro de front-end | Implementa componentes de interface responsivos a partir do design. | Engenharia de Produto e Web | Dinâmico. Ajustar um componente isolado é reversível. Mudar um formulário compartilhado exige verificar validação, telas e estados de erro. |
| <img src="https://zaip.com.br/organograma/retratos/jonny.webp" alt="Retrato de Jonny" width="180"> | 29 | [**Jonny**](manual/agentes/agent-website-developer.md) / Desenvolvedor web | Desenvolve sites e landing pages com foco em carregamento e busca. | Engenharia de Produto e Web | Dinâmico. Corrigir um link é leve. Alterar uma página de conversão em produção exige conferir publicação, navegação e medição. |
| <img src="https://zaip.com.br/organograma/retratos/leo.webp" alt="Retrato de Leo" width="180"> | 30 | [**Leo**](manual/agentes/agent-task-executor.md) / Engenheiro de plataforma | Versiona contratos de integração e testa a compatibilidade com os sistemas consumidores. | Plataforma e Integrações | Dinâmico. Documentar um identificador é pontual. Mudar um contrato de integração exige verificar a compatibilidade de cada consumidor. |
| <img src="https://zaip.com.br/organograma/retratos/tati.webp" alt="Retrato de Tati" width="180"> | 31 | [**Tati**](manual/agentes/agent-refactoring-specialist.md) / Engenheira de refatoração | Refatora o código preservando contratos e comportamento. | Plataforma e Integrações | Dinâmico. Uma alteração local bem coberta é reversível. Uma migração com vários consumidores exige mapear contratos e planejar o retorno. |
| <img src="https://zaip.com.br/organograma/retratos/dan.webp" alt="Retrato de Dan" width="180"> | 32 | [**Dan**](manual/agentes/agent-cloud-engineer.md) / Engenheiro de infraestrutura em nuvem | Mantém os ambientes de nuvem e responde a incidentes de disponibilidade. | TI, Infraestrutura e Segurança | Dinâmico. Consultar disponibilidade é delimitado. Restaurar dados em produção exige avaliar dependências e recuperação. |
| <img src="https://zaip.com.br/organograma/retratos/luiz.webp" alt="Retrato de Luiz" width="180"> | 33 | [**Luiz**](manual/agentes/agent-security-auditor.md) / Auditor de segurança | Audita permissões, credenciais e isolamento de dados entre contas. | TI, Infraestrutura e Segurança | Fixo `high`. Revisar acesso, retenção ou isolamento entre contas exige rastrear controles relacionados, mesmo quando o pedido começa com uma única permissão. |
| <img src="https://zaip.com.br/organograma/retratos/dani.webp" alt="Retrato de Danilo" width="180"> | 34 | [**Danilo**](manual/agentes/agent-integrator.md) / Engenheiro de integração de dados | Integra eventos de produto, CRM e finanças e rastreia cada carga até a origem. | Engenharia de Dados | Dinâmico. Conferir o formato de um evento é pontual. Reprocessar cargas exige preservar a origem e evitar dupla contagem. |
| <img src="https://zaip.com.br/organograma/retratos/will.webp" alt="Retrato de Will" width="180"> | 35 | [**Will**](manual/agentes/agent-backend.md) / Engenheiro de dados | Modela tabelas de clientes, pedidos e receita no data warehouse. | Engenharia de Dados | Dinâmico. Documentar uma coluna é leve. Modelar receita com estornos exige definir o que cada linha representa e validar os totais na fonte. |

### Finance · 7 agentes

| Foto | # | Persona / função | Especialidade | Squad principal | Esforço no equilibrado e motivo |
| :---: | ---: | --- | --- | --- | --- |
| <img src="https://zaip.com.br/organograma/retratos/dave.webp" alt="Retrato de John" width="180"> | 36 | [**John**](manual/agentes/agent-financial-strategist.md) / Diretor Financeiro | Compara orçamento, caixa e resultado para orientar a alocação de recursos. | Estratégia, Planejamento e Capital | Dinâmico. Atualizar o realizado em uma previsão é simples. Avaliar necessidade de capital exige relacionar compromissos, datas e cenários. |
| <img src="https://zaip.com.br/organograma/retratos/dave-ceo.webp" alt="Retrato de Dave" width="180"> | 37 | [**Dave**](manual/agentes/agent-chief-executive.md) / Diretor executivo | Arbitra prioridades entre tribos dentro do mandato executivo. | Estratégia, Planejamento e Capital | Dinâmico. Registrar uma decisão é leve. Comparar compromissos de capital e de execução entre áreas exige avaliar alternativas. |
| <img src="https://zaip.com.br/organograma/retratos/ivo.webp" alt="Retrato de Ivo" width="180"> | 38 | [**Ivo**](manual/agentes/agent-finance-operations.md) / Analista de tesouraria e faturamento | Concilia recebimentos, taxas e estornos e acompanha o faturamento. | Financeiro, Contábil e Fiscal | Dinâmico. Conferir uma taxa é delimitado. Explicar o líquido após estornos parciais exige reconciliar pagador, competência e movimentos. |
| <img src="https://zaip.com.br/organograma/retratos/cora.webp" alt="Retrato de Cora" width="180"> | 39 | [**Cora**](manual/agentes/agent-accounting-operations.md) / Analista contábil e fiscal | Confere competência, documentos fiscais e centros de custo no fechamento. | Financeiro, Contábil e Fiscal | Dinâmico. Conferir a competência de um lançamento é pontual. Explicar uma diferença no fechamento exige reconciliar documentos. |
| <img src="https://zaip.com.br/organograma/retratos/helena.webp" alt="Retrato de Helena" width="180"> | 40 | [**Helena**](manual/agentes/agent-legal-operations.md) / Analista de operações jurídicas | Revisa contratos à luz do escopo acordado e acompanha suas obrigações. | Jurídico, Compliance e Riscos | Dinâmico. Localizar um prazo é simples. Comparar obrigações entre minutas exige seguir cláusulas relacionadas e formular a questão para o jurídico. |
| <img src="https://zaip.com.br/organograma/retratos/renata.webp" alt="Retrato de Renata" width="180"> | 41 | [**Renata**](manual/agentes/agent-governance-compliance.md) / Especialista em governança e compliance | Define controles de governança e identifica as evidências exigidas para cada aprovação. | Jurídico, Compliance e Riscos | Dinâmico. Atualizar um aprovador definido é leve. Investigar um desvio entre áreas exige rastrear autoridade, registros e responsáveis pela correção. |
| <img src="https://zaip.com.br/organograma/retratos/vera.webp" alt="Retrato de Vera" width="180"> | 42 | [**Vera**](manual/agentes/agent-payments-billing.md) / Especialista em pagamentos e assinaturas | Concilia cobranças, assinaturas e direitos de acesso ao produto. | Payments e Billing | Dinâmico. Conferir dois identificadores é delimitado. Diagnosticar uma cobrança repetida exige reconstruir a sequência entre assinatura, cobrança e registros internos. |

## Método ZAIP em seis etapas

Você pode começar pelo pedido em linguagem comum. O agente lê o contexto do projeto e escolhe uma skill, como revisar uma oferta ou investigar uma falha de acesso. A skill orienta **como fazer** aquele trabalho. O método ZAIP orienta **como combinar o resultado, executar e conferir a entrega**.

Imagine o pedido “Clientes pagam e continuam sem acesso. Descubra onde isso acontece e prepare uma correção”. As seis etapas aparecem assim no plugin:

| Etapa | Como funciona neste exemplo |
| --- | --- |
| 1. Definição | Identifique quem foi afetado e o que deveria acontecer após o pagamento. Registre o que já se sabe e o que precisa ser investigado. |
| 2. Planejamento | Combine o escopo e o teste de aceite. Uma spec pode prever que uma conta de teste com pagamento confirmado consiga entrar no produto. Separe o diagnóstico da correção se a segunda entrega depender da primeira. |
| 3. Execução | O agente assume a tarefa autorizada antes de editar. Começa pelo diagnóstico e registra no mesmo ID onde o fluxo falhou. A correção aguarda o aceite do diagnóstico e autorização para o seu escopo. |
| 4. Decisões | Se o diagnóstico revelar que é preciso mudar a política de acesso, identifique quem pode aprovar a mudança. Registre a decisão quando ela ocorrer e atualize o contexto da área quando a nova política passar a valer. |
| 5. Verificação | Refaça o percurso com uma conta de teste autorizada. Confira se ela consegue entrar no produto depois da confirmação do pagamento. |
| 6. Evidências | Na tarefa, associe o resultado observado a cada critério. Se o acesso funcionou e os demais critérios foram atendidos, conclua. Se a conta continua bloqueada, registre o motivo e o próximo passo no mesmo ID. |

### Fluxos resumidos

A fila acompanha **cada tarefa** pelos estados abaixo. Planejamento e verificação são atividades do método. A verificação ocorre enquanto a tarefa está em execução.

```mermaid
flowchart LR
    R[Rascunho] -->|Escopo autorizado| P[Pronto]
    P -->|Dependências aceitas e tomada exclusiva| E[Em execução]
    E -->|Evidência por critério| C[Concluído]
    E -->|Motivo e próximo passo| B[Bloqueado]
    B -->|Inspeção e retomada pelo mesmo ID| E
```

Para avaliar o resultado de uma spec ou de um PRD, a equipe consulta as tarefas vinculadas e compara as evidências com o resultado definido no documento.

### Da conversa ao trabalho executável

Veja como escolher o documento adequado, vincular as tasks e registrar o aceite no [guia de workflow](guide/workflow.md).

| Tipo de pedido | O que registrar | Exemplo |
| --- | --- | --- |
| Consulta pontual | Consulte as fontes em leitura. | “Qual foi o último marco aceito pelo cliente?” |
| Análise ou entrega durável no chat | Consolide o resultado no registro daquela conversa. | “Revise este e-mail de renovação e guarde a redação aprovada.” |
| Task avulsa | Abra um ID com escopo e critérios de aceite antes da primeira edição. | “Atualize a proposta com a cláusula já aprovada.” |
| Spec com várias tasks | Documente requisitos, dependências e critérios observáveis. Abra uma task por parte executável. | “Investigue a queda de conversão. Valide o tracking antes de testar o formulário.” |
| PRD com uma ou mais specs | Registre o problema, quem é afetado e o resultado esperado. Detalhe a execução nas specs. | “Reduza o tempo entre o primeiro pagamento e o primeiro acesso ao SaaS.” |

Um rascunho aguarda aprovação. O aceite de uma task de redação confirma a entrega do documento. A implementação descrita na spec requer autorização para o respectivo escopo.

<details>
<summary>Consultar o glossário do método</summary>

| Termo | Significado no plugin |
| --- | --- |
| Regra (*rule*) | Orienta como o agente trabalha. Por exemplo, assumir o card antes de editar. |
| Requisito (*requirement*) | Define uma condição verificável. Os requisitos de uma entrega ficam na spec ou na tarefa. |
| Critério de aceite | Diz o que alguém deve conseguir observar para aceitar a entrega. |
| Dependência | Identifica a tarefa anterior que precisa ser aceita para liberar a próxima. |
| Tentativa | Registra uma execução da tarefa. Após uma interrupção, o agente inspeciona o que já foi feito e retoma pelo mesmo ID. |
| Evidência | Mostra o que aconteceu na verificação, como o resultado de um teste ou a referência da entrega revisada. |

</details>

### Fila, evidência e retomada

Uma rodada toma no máximo um card elegível. Os executores precisam compartilhar o mesmo checkout físico em disco local e manter aberto o processo que detém a trava. Uma tentativa em aberto exige inspeção antes da retomada pelo mesmo ID. Para executar a fila em outro chat, consulte os comandos e as condições de recuperação no [guia da fila](../../coordenar-trabalho/references/fila.md).

### Contexto e memória

A fila grava decisões e entregas aceitas no Markdown da conversa. Quando a decisão aprova uma mudança de regra, a fila também atualiza o trecho indicado na fonte vigente da área. O aceite inclui o caminho da memória. Uma gravação interrompida fica pendente no card e pode ser retomada pelo ID. O projeto exige a leitura das regras e dos requisitos a cada tarefa ou retomada. [Como registrar uma decisão e conferir a entrega](../../coordenar-trabalho/references/fila.md)

O contexto guarda o que está vigente. Por exemplo, a definição aprovada de “conta em risco” pode ficar no playbook de CS. A lista das contas que hoje atendem a essa definição vem do CRM autorizado. O contexto pode indicar o plugin, a conta e as ações permitidas para consultar a fonte.

No primeiro turno com escrita permitida, o agente registra o ID e a data UTC do chat em um único Markdown. O setup funciona sem hook. Uma decisão aprovada, uma entrega ou uma pendência de retomada atualiza o mesmo arquivo. O gravador limita o resumo a 4 KiB UTF-8. Ele reúne o resultado, decisões aprovadas, referências e ponto de retomada. Use `conversa.py --auditar` para encontrar conversas legadas ou fora do limite. Decisões, entregas e análises ganham um recibo curto por item nas pastas por tipo e dia, por exemplo `analises/2026/12/8/2026_12_8_CHAT.A1.md`. Use `conversa.py --contar` para contar pelos nomes. Se um relatório já tiver arquivo próprio, guarde a referência. O agente respeita pedidos de trabalho em leitura e omite credenciais. As tentativas e evidências de execução ficam na task correspondente. [Guia da memória de conversas](../references/conversas.md)

## Princípios de engenharia autônoma

No desenvolvimento de software, o agente parte do comportamento esperado e consulta a arquitetura vigente do projeto. Considere uma correção em que o provedor de pagamentos envia duas vezes a confirmação da mesma compra. O cliente deve receber acesso uma única vez. Os princípios abaixo orientam tanto a implementação quanto a revisão dessa mudança.

| Princípio | Aplicação no projeto |
| --- | --- |
| **Clean Architecture** | Mantenha a regra que concede acesso no domínio. Um adaptador traduz a mensagem do provedor e o caso de uso aplica a regra. Assim, um teste pode exercitá-la mesmo com o provedor desconectado. |
| **Separação de comandos e consultas (CQRS)** | Consultar o acesso apenas lê o estado. Conceder acesso é um comando que verifica a autorização e trata a repetição da mesma compra. Essa separação pode existir em um único processo e banco. |
| **Modularização** | Pagamentos confirma a compra e Acesso controla as permissões. Eles se comunicam por um contrato explícito. Cada módulo mantém suas regras e seus dados sob sua responsabilidade. |
| **Autonomia dentro do escopo** | Antes de editar, o agente assume a tarefa autorizada e confere suas dependências. Se descobrir que a correção exige mudar a política comercial ou publicar em produção, solicita autorização específica para essa ação. |
| **Contexto progressivo** | Comece pela política de acesso vigente, pelo contrato do evento e pelos testes do fluxo afetado. Consulte decisões anteriores pelo ID quando elas ajudarem a explicar o comportamento. |
| **Conclusão baseada em evidência** | Envie duas confirmações idênticas em um teste controlado. Verifique se a conta consegue entrar e se existe uma única concessão. Vincule o resultado observado ao critério de aceite da tarefa. |
| **Histórico recuperável** | Registre na mesma tarefa a decisão, os arquivos alterados, o teste e qualquer pendência. Após uma interrupção, o próximo executor usa o ID para inspecionar as mudanças e retomar a tentativa. |

### Arquitetura das aplicações

Em um projeto de software, comece pelo código que já existe e pelas decisões vigentes em `.agents/context/development/architecture/` ou na fonte indicada pelo mapa. O layout abaixo serve de referência para uma aplicação com interface, API e site público. O setup instala a estrutura de trabalho do ZAIP-AIOS. Criar ou reorganizar o código do produto é uma entrega com escopo próprio.

| Caminho de referência no produto | Responsabilidade |
| --- | --- |
| `apps/frontend/` | Interface usada pelo cliente, como a tela que informa se o acesso está liberado. |
| `apps/backend/` | APIs e processos em segundo plano, como o que recebe uma confirmação de pagamento. |
| `apps/site/` | Site público e páginas de aquisição, quando têm publicação própria. |
| `modules/<área>/` | Regras de negócio e contratos públicos de cada módulo, como Pagamentos e Acesso. |
| `packages/<biblioteca>/` | Bibliotecas técnicas reutilizadas por diferentes módulos. |
| `tests/e2e/` | Testes de jornadas que atravessam aplicações, como pagar e conseguir entrar no produto. |

A direção de dependência é `apps → modules → packages`. Aplicações compõem módulos pelos contratos públicos. Cada módulo mantém seus dados e detalhes internos. Em um projeto de marketing, a equipe pode usar contexto, memória e fila para entregar uma campanha sem criar qualquer uma dessas pastas de software.

## Onde encontrar os arquivos

<details>
<summary>Ver a árvore de um projeto novo após o setup</summary>

```text
AGENTS.md
.agents/
├── zaip-aios/
│   ├── README.md
│   ├── version.md
│   └── guide/
├── context/
│   ├── business/                     Empresa, oferta e decisões vigentes
│   ├── governance/mandato-ceo.md     Alçadas da direção
│   ├── operations/fontes-do-projeto.md
│   ├── development/architecture/     Decisões técnicas do projeto
│   └── …                             Outras áreas do mapa
├── memories/
│   ├── instalacao.md                 Registro inicial do setup
│   ├── conversations/                Um Markdown por ID de chat, por ano/mês/dia
│   ├── decisoes/                     Um recibo por decisão
│   ├── entregas/                     Um recibo por entrega
│   ├── analises/                     Um recibo por análise
│   ├── prds/                         Problema e resultado esperado
│   ├── specs/                        Escopo e critérios de aceite
│   └── tasks/                        Um JSON por tarefa executável
├── routines/consumir-fila.md         Exemplo inativo até pedido de agendamento
├── rules/fluxo-zaip.md               Como trabalhar no projeto
├── requirements/fila-zaip.md         Garantias verificáveis da fila
└── tools/                            fila.py, conversa.py e alcadas.py
.codex/
└── agents/                           Perfis dos subagentes
```

</details>

O `AGENTS.md` orienta o agente a localizar as regras e as fontes do projeto. As skills permanecem no pacote. Consulte `.agents/zaip-aios/guide/` para os procedimentos de trabalho e o [guia de stack](guide/stack.md) para as dependências do projeto.

Em `.agents/context/`, `channels/` identifica os canais e as contas autorizadas, e `data/` registra definições de métricas e suas fontes. Uma entrega de área fica no caminho indicado pelo mapa. A tarefa guarda a referência, os testes e o resultado.

O setup inicia as áreas sem dados da empresa com **“Contexto ainda não configurado”**. A instalação completa já prepara as áreas de CS, administração, RH, finanças, jurídico e compliance em `customer-success`, `administration`, `people`, `finance`, `legal` e `compliance`. Antes de guardar documentos sensíveis, identifique quem pode ler o projeto e quais originais permanecem no sistema restrito.

Na raiz do projeto preparado, estes comandos consultam o mapa efetivo e a fila. Use o mapa também em repositórios que já têm fontes em `.agents/<área>/` ou `.agents/records/`.

```sh
python .agents/tools/fila.py mapa
python .agents/tools/fila.py kanban
```

## Grafos de trabalho e Obsidian

**Para saber o que pode começar, consulte a fila.** O grafo de dependências (*Graph Engineering*) descreve quais tarefas precisam ser aceitas antes de outras. Por exemplo, para corrigir o caso “paguei e continuo sem acesso”, a tarefa de testar a correção pode depender da tarefa que a implementa. Registre essa dependência pelo ID ao preparar o card. Na raiz do projeto, leia o Kanban com `python .agents/tools/fila.py kanban`. A cada rodada, a fila assume no máximo uma tarefa pronta com os pré-requisitos aceitos. O ciclo de trabalho (*Loop Engineering*) acontece nesse mesmo ID: executar, comparar o resultado com o critério e registrar a evidência ou o bloqueio.

**Para entender de onde veio uma entrega, abra as notas no Obsidian.** O grafo local mostra as ligações entre documentos. Ele ajuda, por exemplo, a voltar de uma spec ao PRD que explica o problema e à conversa em que surgiu a decisão.

1. No Obsidian, escolha **Abrir pasta como cofre** e selecione a pasta existente `.agents/memories/` do projeto. Em uma instalação legada, use `python .agents/tools/fila.py mapa` para localizar as fontes antes de escolher a pasta. [Como abrir uma pasta existente](https://help.obsidian.md/Files+and+folders/Manage+vaults)
2. Ligue as notas que já existem. Por exemplo, se o PRD estiver em `prds/P-ACESSO.md`, escreva `[[prds/P-ACESSO]]` na spec. Na conversa, use `[[specs/S-ACESSO]]` se esse for o arquivo da spec. Substitua os nomes pelos IDs reais. Um ID escrito como texto simples não cria uma ligação visual.
3. Abra a spec e procure **Open local graph** na paleta de comandos. Com profundidade 1, você vê as notas que apontam para a spec e as que ela referencia. [Guia do grafo local](https://help.obsidian.md/plugins/graph)

As tarefas continuam em `tasks/<ID>.json`. Para conferir estado, tentativas e aceite, use a fila e o registro original. O Obsidian é opcional e funciona sobre os Markdown existentes, sem exigir uma cópia de cada tarefa ou um segundo histórico.

## Como agendar uma rotina

Crie um Markdown por rotina em `.agents/routines/`. Informe frequência, horário, fuso, fonte de entrada, ação autorizada, destino do resultado e condições de aviso e parada. Por exemplo, um resumo diário pode ler a caixa de atendimento às 9h de São Paulo, destacar mensagens urgentes e avisar se a conta estiver indisponível. O agendamento efetivo depende do agendador do Codex.

| Pedido no chat | Resultado esperado |
| --- | --- |
| “Quais rotinas tenho?” | Lista as definições em leitura. |
| “Instale as rotinas deste projeto.” | Cadastra as elegíveis que faltam como pausadas. |
| “Agende a rotina de e-mail.” | Ativa a definição correspondente e confere o cadastro no Codex. |
| “Agende todas as rotinas.” | Ativa cada definição elegível com seu horário e fuso. |
| “Atualize os agendamentos conforme os arquivos.” | Sincroniza diferenças nos cadastros existentes, preservando o estado ativo ou pausado. |

O exemplo de consumo da fila começa inativo. Para usá-lo, defina o escopo e o horário e torne a rotina vigente. O Codex informa pendências por arquivo. O cadastro confirma o agendamento, e o resultado da primeira rodada confirma a execução. [Guia de rotinas](../../criar-automacao/references/rotinas.md)

## Usar os plugins conectados

O índice reúne as 334 skills distribuídas, incluindo 20 para aplicativos conectados, criação de plugins ZAIP e suporte. Habilite no mesmo chat o aplicativo que tem acesso à fonte. Confira conta, período, ambiente e permissões. Quando faltar acesso, um documento ou uma exportação pode permitir continuar a análise.

| Plugin | Exemplo de pedido |
| --- | --- |
| [Brevo](../../analisar-campanha-brevo/SKILL.md) | Qual link recebeu mais cliques no último e-mail de lançamento? |
| [Canva](../../revisar-apresentacao-canva/SKILL.md) | Revise este deck comercial e mostre onde a proposta perde clareza. |
| [ChatGPT Ads Manager](../../comparar-campanhas-chatgpt-ads/SKILL.md) | Quais campanhas do ChatGPT Ads concentraram gasto com poucos cliques na última semana? |
| [Cloudflare](../../conferir-rota-worker-cloudflare/SKILL.md) | Qual Worker deveria atender esta URL e qual rota explica a escolha? |
| [Data](../../investigar-qualidade-com-data/SKILL.md) | Posso usar este CSV para medir a conversão semanal de leads em vendas? |
| [Daybreak](../../triar-achados-daybreak/SKILL.md) | No Daybreak, quais achados abertos deste repositório devemos corrigir primeiro? |
| [ElevenCreative](../../produzir-locucao-elevencreative/SKILL.md) | Gere a narração em português desta abertura, com tom calmo e pausas curtas. |
| [ElevenLabs](../../revisar-testes-agente-elevenlabs/SKILL.md) | Quais cenários falharam no último teste do nosso agente de atendimento? |
| [Figma](../../especificar-tela-figma/SKILL.md) | A partir deste frame, prepare o handoff da tela de cadastro para o time de frontend. |
| [GitHub](../../revisar-pr-github/SKILL.md) | Revise este PR e me diga qual falha impede o merge. |
| [Gmail](../../preparar-resposta-gmail/SKILL.md) | Prepare um rascunho respondendo à última pergunta do fornecedor sobre o prazo. |
| [Google Calendar](../../encontrar-horarios-google-calendar/SKILL.md) | Ache duas opções de 45 minutos na próxima terça para mim e para a Paula. |
| [Google Contacts](../../localizar-contato-google-contacts/SKILL.md) | Qual é o e-mail profissional da Paula da empresa do briefing? |
| [Google Drive](../../localizar-briefing-google-drive/SKILL.md) | Ache o briefing vigente da campanha de lançamento e resuma os entregáveis. |
| [HeyGen Video, Voice & Avatar](../../gerar-video-avatar-heygen/SKILL.md) | Use meu avatar do HeyGen e este roteiro para gravar a abertura do onboarding. |
| [Higgsfield](../../criar-imagem-produto-higgsfield/SKILL.md) | Gere uma imagem vertical deste produto sobre uma bancada clara para um anúncio. |
| [Stripe](../../conciliar-faturas-stripe/SKILL.md) | Quanto temos em faturas vencidas no Stripe e quais clientes explicam o saldo? |
| [Suno](../../compor-musica-suno/SKILL.md) | Crie uma música alegre em português para a abertura da campanha, com este refrão. |
| [Supabase](../../diagnosticar-saude-supabase/SKILL.md) | O que explica o aumento de erros da Edge Function de leads ontem? |
| [Tactiq](../../extrair-acoes-reuniao-tactiq/SKILL.md) | Na última reunião de lançamento, quem ficou com cada entrega e para quando? |

## Comparação com os principais frameworks concorrentes

O ZAIP-AIOS organiza trabalho de produto, tecnologia e operação no mesmo projeto do Codex. Por exemplo, em “paguei e continuo sem acesso”, suporte, pagamentos e engenharia podem acompanhar o mesmo chamado até o reteste. Para escolher uma ferramenta, vale distinguir esse fluxo entre áreas de outros objetivos, como programar no terminal ou verificar a implementação de uma spec.

A coluna numérica reproduz a avaliação de engenharia de software consolidada pelo Builder em **6 de agosto de 2026**. Cada critério vale até dez pontos, com o mesmo peso. O plugin público aparece como **não pontuado** porque a auditoria avaliou o Builder, que tem outro runtime. A coluna do plugin na matriz descreve o que esta distribuição oferece. As notas dos demais produtos são históricas. [Auditoria e matriz de origem](https://github.com/zaip-ai/zaip-aios-builder/blob/6ec7173dbe2bdf5365007ca5d4dc6cdaabb5c7cc/README.md#compara%C3%A7%C3%A3o-com-os-principais-frameworks-concorrentes)

| Produto | Nota histórica /100 | Capacidade em destaque | Quando considerar |
| --- | ---: | --- | --- |
| **ZAIP-AIOS (plugin público)** | Não pontuado | 334 skills, 42 agentes, 20 squads e 5 tribos com contexto, memória e fila por projeto. | Coordenar entregas entre áreas e retomar uma tarefa pela evidência registrada. |
| [Traycer](https://docs.traycer.ai/) | 83 | Planejamento e coordenação da implementação por agentes de código. | Dividir uma mudança de software em etapas e acompanhar a execução. |
| [AIOX Core](https://github.com/SynkraAI/aiox-core) | 82 | Framework com papéis de produto, desenvolvimento e qualidade. | Coordenar uma equipe de agentes ao longo da entrega de software. |
| [Kilo Code](https://github.com/Kilo-Org/kilocode) | 80 | Agente de programação com integração a editores e CLI. | Editar, depurar e revisar código no ambiente de desenvolvimento. |
| [TLC Spec-Driven](https://github.com/tech-leads-club/agent-skills/blob/main/packages/skills-catalog/skills/%28development%29/tlc-spec-driven/SKILL.md) | 80 | Skill que liga requisitos a tarefas, testes e verificação independente. | Demonstrar quais critérios de uma spec foram cobertos antes do aceite. |
| [Roo Code](https://github.com/RooCodeInc/Roo-Code) | 79 | Extensão com modos para arquitetura, código e depuração. | Referência histórica de trabalho no editor. O mantenedor informa que a extensão foi encerrada. |
| [Superpowers](https://github.com/obra/superpowers) | 78 | Método de programação com skills para planejamento, TDD e revisão. | Orientar um agente a testar e revisar a implementação em etapas pequenas. |
| [OpenClaw](https://github.com/openclaw/openclaw) | 73 | Assistente pessoal com sessões, ferramentas e canais de mensagens. | Atender pedidos de uma mesma pessoa em vários canais. |
| [Hermes Agent](https://github.com/NousResearch/hermes-agent) | 71 | Assistente com memória persistente, skills e agendamento. | Retomar preferências de um usuário e executar rotinas recorrentes. |
| [OpenSpec](https://github.com/Fission-AI/OpenSpec) | 70 | Fluxo de propostas de mudança e especificações versionadas. | Revisar o comportamento esperado antes de incorporá-lo à especificação do projeto. |
| [OpenCode](https://github.com/anomalyco/opencode) | 60 | Agente de programação de código aberto com interface de terminal. | Trabalhar diretamente no repositório e escolher o provedor de modelo. |

<details>
<summary>Consultar a matriz técnica dos dez critérios</summary>

| Critério | ZAIP-AIOS · capacidade do plugin | OpenClaw | Traycer | Kilo Code | Hermes Agent | AIOX Core | Roo Code | OpenCode | TLC Spec-Driven | Superpowers | OpenSpec |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Especificação e rastreabilidade | PRDs e specs podem orientar várias tarefas. Cada tarefa tem ID, dependências e critérios de aceite. | 6 | 7 | 6 | 6 | 9 | 6 | 3 | 9 | 8 | 9 |
| Planejar, editar, testar e corrigir | O executor assume a tarefa antes de editar e registra os testes na mesma tentativa. | 7 | 9 | 10 | 7 | 9 | 9 | 8 | 9 | 9 | 6 |
| Multiagentes e isolamento | 42 perfis nativos em 20 squads. A delegação e o isolamento dependem do Codex e das permissões do projeto. | 9 | 9 | 8 | 7 | 9 | 8 | 4 | 8 | 9 | 5 |
| Arquitetura e repositório | O mapa localiza o contexto de desenvolvimento e as decisões de arquitetura, inclusive em projetos já instalados. | 8 | 9 | 8 | 7 | 8 | 8 | 8 | 7 | 7 | 8 |
| Testes, revisão e evidência | A conclusão exige evidência por critério. Uma pendência registra o bloqueio e o próximo passo. | 9 | 9 | 9 | 8 | 9 | 9 | 5 | 9 | 9 | 8 |
| Retomada e idempotência | O setup pode ser reaplicado. Na fila, o executor inspeciona a tentativa interrompida e retoma pelo mesmo ID. | 7 | 9 | 7 | 7 | 8 | 7 | 6 | 8 | 8 | 7 |
| Integridade da distribuição | O verificador offline confere o conteúdo do ZIP e os hashes dos arquivos distribuídos. | 8 | 8 | 8 | 8 | 7 | 8 | 6 | 7 | 7 | 6 |
| Memória do projeto | Contexto vigente por área e um registro por chat, atualizado em marcos. Tarefas guardam as evidências de execução. | 8 | 9 | 8 | 9 | 9 | 8 | 7 | 9 | 8 | 8 |
| Telemetria e custo por tarefa | O plugin público não coleta telemetria nem calcula custo por tarefa. | 6 | 5 | 6 | 6 | 6 | 6 | 4 | 5 | 4 | 4 |
| Uso em CLI, IDE e Codex | O setup prepara o projeto no Codex. A descoberta dos perfis locais requer um chat que tenha carregado o projeto confiável. | 5 | 9 | 10 | 6 | 8 | 10 | 9 | 9 | 9 | 9 |

Os comandos e os limites do fluxo local estão no [guia da fila](../../coordenar-trabalho/references/fila.md). A [matriz de decisões](guide/decisoes.md) explica quais ações cabem ao diretor, ao CEO e ao responsável humano.

</details>

## Preparar o ZIP de envio

Os pacotes ficam em `dist/`. Na raiz deste repositório, use PowerShell e Python 3.11 ou superior para gerar e verificar o ZIP do manifesto vigente.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe tools/pacote.py envio --offline
$versaoPlugin = (Get-Content -Raw plugin/plugin.json | ConvertFrom-Json).version
$pacoteZaip = "dist/zaip-aios-$versaoPlugin-envio.zip"
.\.venv\Scripts\python.exe tools/pacote.py verificar $pacoteZaip --offline
.\.venv\Scripts\python.exe -m unittest discover -s tests -p 'test_*.py' -v
```

A verificação offline compara o conteúdo extraído com o inventário. O ensaio opcional `tests/ensaio_negocio.py` usa uma sessão autenticada do Codex para avaliar decisões com dados fictícios. Para reproduzir os testes de instalação e descoberta dos perfis, consulte o guia de operação. [Pacotes disponíveis](https://github.com/zaip-ai/zaip-aios-plugin-mcp/tree/main/dist/) · [Inventário](../../../assets/inventory.json) · [Guia de operação e testes](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/operacao.md)
