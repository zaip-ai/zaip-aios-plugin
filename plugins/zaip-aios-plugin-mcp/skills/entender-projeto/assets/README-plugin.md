# ZAIP-AIOS v4

Com o ZAIP-AIOS, você pode pedir ao Codex que analise arquivos, prepare materiais e acompanhe tarefas com os 42 especialistas da equipe. Comece pelo resultado que precisa e indique a fonte dos dados.

[Baixar o plugin](https://github.com/zaip-ai/zaip-aios-plugin-mcp/releases/latest) · [Primeiros passos](#comece-pelo-projeto-aberto-no-codex) · [Retomar e conferir uma entrega](#fila-evidência-e-retomada) · [Perfis](#qual-perfil-usar) · [Guias do projeto](./guide/README.md) · [Catálogo de skills](manual/CATALOGO.md) · [Kanban](#acompanhar-o-trabalho) · [Plugins da equipe](#preparar-os-plugins-da-equipe)

## Comece pelo projeto aberto no Codex

Se você ainda precisa do pacote, abra a [release mais recente](https://github.com/zaip-ai/zaip-aios-plugin-mcp/releases/latest) com uma conta que tenha acesso ao repositório. Em **Assets**, escolha **ZAIP-AIOS v4.zip**. Os arquivos **Source code** contêm o código do repositório.

Com o plugin habilitado, você já pode usar os métodos no chat. Para guardar decisões e retomar o trabalho em outras conversas, abra a pasta do projeto no Codex e siga os passos abaixo.

**Antes de instalar ou atualizar**, guarde uma cópia de instruções próprias que queira manter. O setup substitui todo o conteúdo de `AGENTS.md` pelo padrão do plugin. É necessário ter Python 3.11 ou superior e permissão de escrita.

1. Peça **“Instale o ZAIP-AIOS neste projeto”**. O instalador prepara os arquivos e inicia a verificação automática. **100/100** confirma que o projeto foi instalado e testado. Se faltar algo, siga a orientação recebida e peça **“Faça um check-up da instalação do ZAIP-AIOS”** para repetir o teste quando quiser.
2. Ao receber o convite para configurar a empresa, conte o que ela faz e quem atende. Você pode pular essa etapa e pedir **“Continue a configuração da empresa”** depois.
3. Abra um novo chat na mesma pasta para carregar os perfis. Se o Codex solicitar, confirme a confiança na pasta que você reconhece.
4. Faça o primeiro pedido com uma fonte. Por exemplo, **“Use esta exportação do CRM para listar as contas que renovam este mês, com data de renovação e responsável.”**

**Já usa o ZAIP-AIOS?** Atualize o plugin no aplicativo e, em cada pasta que quiser atualizar, peça **“Atualize o ZAIP-AIOS neste projeto e confira a instalação.”** O instalador verifica os arquivos gerenciados e aponta conflitos. As preferências de perfil, delegação e pausa ficam em `.agents/zaip-aios/setup.json`.

[Guia de instalação](../SKILL.md) · [Configuração do projeto](../references/setup-projeto.md) · [Política de privacidade do ZAIP-AIOS](https://zaip.com.br/zaip-aios/privacidade/)

Sem uma pasta acessível, inclusive em chats no Dot, você pode continuar a conversa com os recursos disponíveis. A memória deste projeto exige uma pasta preparada e acesso de escrita. Para saber o que está disponível, peça **“Confira se posso guardar decisões neste projeto”**.

## Qual perfil usar

**Na dúvida, comece com o Balanced.** Ele já vem ativo na primeira instalação. O perfil define como o ZAIP-AIOS escolhe o modelo e o esforço de raciocínio dos agentes que recebem tarefas. Os mesmos 42 especialistas e suas skills continuam disponíveis nos três perfis.

| Perfil | Quando escolher | Como funciona | O que dizer no chat |
| --- | --- | --- | --- |
| **Balanced** | Sua equipe alterna tarefas simples e decisões importantes. | A maioria dos agentes ajusta o esforço conforme o impacto da tarefa. Conferir uma lista exige menos análise que planejar uma migração de dados. | “Volte ao perfil Balanced neste projeto.” |
| **Economic** | Você faz muitas tarefas de rotina, como organizar registros ou resumir reuniões. | Reduz o esforço nas tarefas comuns e críticas dos agentes que se ajustam à tarefa. As leves já usam o nível baixo. A economia real depende do trabalho. | “Use o perfil Economic neste projeto.” |
| **Uniform** | Você já escolheu o modelo e o esforço no chat e quer que toda a equipe siga essa escolha. | Os agentes seguem a configuração da conversa quando o aplicativo permite. Em outro chat, acompanham a escolha daquele chat. | “Use o perfil Uniform neste projeto.” |

O Balanced e o Economic usam **GPT-6.3 Astra** por padrão e respeitam as preferências individuais dos agentes. O Uniform guarda essas preferências para quando você voltar a um dos outros dois perfis.

Para conferir, pergunte **“Qual perfil está ativo neste projeto?”** A escolha fica salva na pasta e é mantida nas atualizações. Depois de trocar, abra um novo chat na mesma pasta para carregar a configuração. [Níveis de esforço e exemplos de tarefas](guide/agent-effort.md)

### Quando usar o modo persistente

O modo persistente vale só para o trabalho solicitado e mantém o perfil do projeto. Defina a meta, o critério de conclusão e um limite. Por exemplo, **“Use o modo persistente por até 30 minutos para descobrir por que os totais divergem. Termine quando conseguir explicar a diferença por pedido.”** O agente verifica se o aplicativo e o perfil permitem esse modo, testa hipóteses e relata o que conseguiu comprovar. [Modo persistente](../../coordenar-trabalho/references/persistencia.md)

## Como as camadas se complementam

| Tipo | Nome | Responsabilidade |
| --- | --- | --- |
| Modelo de IA (*AI model*) | Modelo selecionado no Codex | Interpreta o pedido, avalia as evidências e usa as ferramentas disponíveis. O [perfil do projeto](#qual-perfil-usar) orienta a escolha de modelo e esforço nas delegações. [Critérios técnicos](../../coordenar-trabalho/references/calibracao.md) |
| Ambiente de execução (*AI harness*) | Codex | Conecta o modelo ao projeto. Oferece acesso a arquivos, terminal, skills e subagentes conforme as permissões da sessão. Ao delegar uma tarefa ou agendar uma rotina, é o Codex que realiza a chamada ou mantém o agendamento. |
| Metodologia de trabalho | ZAIP-AIOS | Define como os agentes e squads usam o contexto da empresa, guardam decisões na memória e organizam entregas. Um PRD descreve o problema, uma spec estabelece os critérios de aceite e a fila ordena as tarefas pelas dependências. Quem executa registra o resultado e as evidências na própria tarefa. |

## Como um pedido encontra a equipe certa

Uma *skill* descreve um método de trabalho. Um agente é um especialista, um *squad* reúne os papéis necessários a uma entrega e uma tribo agrupa squads da mesma área.

| Quando você conhece… | Exemplo de pedido | Como o Codex pode atender |
| --- | --- | --- |
| O resultado | “Paguei e continuo sem acesso. Descubra o que aconteceu.” | Usa o método que cruza checkout, pagamento, fatura, assinatura e direito de uso. [Diagnóstico de cobrança e acesso](../../diagnosticar-cobranca-e-acesso/SKILL.md) |
| O especialista | “Vera, confira a cobrança desta assinatura.” | Consulta a ficha de Vera e escolhe o método pela pergunta. Para delegar, confere se o perfil está disponível no chat. [Skill de Vera](../../especialista-vera-payments-billing/SKILL.md) |
| A equipe | “Acione Payments e Billing para investigar este chamado.” | Consulta a composição do squad e combina quem investiga, quem precisa ser consultado e quem assume a próxima ação. [Skill do squad](../../squad-gestao-payments-billing/SKILL.md) |

No caso **“paguei e continuo sem acesso”**, Nina mantém o ID do chamado. Vera verifica se os registros pertencem ao mesmo cliente, conta e ambiente. Dois avisos sobre o mesmo pagamento exigem conferir quantos lançamentos foram liquidados. Com fatura quitada e assinatura vigente, Danilo pode investigar o provisionamento. Se o cadastro de direitos estiver indisponível, o resultado identifica a última etapa comprovada e a consulta que falta. Nina encerra após confirmar o acesso ao produto correto. Maia acompanha o impacto na renovação quando houver risco para a conta.

Cada um dos 42 agentes e dos 20 squads tem uma skill própria. Se você conhece apenas o problema, descreva o resultado que espera. A skill de coordenação consulta o contexto e indica quem conduz o trabalho, quais especialistas precisam participar e que evidência encerra a entrega. Um chat pode aplicar um método em leitura. A participação de um especialista como executor ou revisor depende de atuação observada. [Catálogo de métodos](manual/CATALOGO.md) · [Coordenação do trabalho](../../coordenar-trabalho/SKILL.md)

Outros pedidos incluem analisar concorrentes, priorizar contas de prospecção e adaptar conteúdo aprovado para vários canais. Para revisar o próprio projeto, você pode pedir uma auditoria das automações ou verificar onde duas skills cobrem o mesmo trabalho.

## Acompanhar o trabalho

Peça **“Mostre o Kanban do projeto”** para ver em que etapa estão os PRDs, as especificações e as tarefas vinculadas. No terminal, execute `python .agents/tools/task_queue.py kanban --markdown` na raiz do projeto. Para consultar um total, peça **“Quantas tarefas concluímos nesta semana?”**. [Estados, vínculos e critérios de aceite](../../coordenar-trabalho/references/queue.md)

## Analisar áudio e vídeo

Anexe a gravação e peça o resultado que deseja. Por exemplo, **“Onde a negociação travou nesta ligação?”**, **“Quais cortes desta live funcionam como Reels?”** ou **“Compare esta execução com o procedimento da equipe.”** Os 15 métodos de análise de gravações indicam os trechos que sustentam cada conclusão. A cobertura depende do acesso do cliente ao som e à imagem. [Catálogo por tarefa](manual/CATALOGO.md)

## Construir um negócio com Alpa Canvas

Peça **“Monte comigo um Alpa Canvas para testar uma ideia de negócio.”** A oficina aplica o método de David Alpa em nove etapas. Começa pelo problema e pela jornada atual do cliente, passa pela proposta de valor e pelo MVP e acompanha os testes de preço, vendas e entrega. O agente redige a etapa com você e espera sua confirmação. O pitch deck final reúne 15 slides e identifica o que foi observado, o que é projeção e que teste falta para sustentar cada hipótese. [Oficina de Alpa Canvas](../../montar-alpa-canvas/SKILL.md)

## Instalar ou recuperar uma stack em VPS

Para adotar um servidor, comece por [instalar em uma VPS](../../instalar-stack-1-vps/SKILL.md) e [proteger os acessos](../../proteger-stack-1-vps/SKILL.md). O perfil de duas máquinas combina [instalação do par](../../instalar-stack-2-vps/SKILL.md), [segurança entre nós](../../proteger-stack-2-vps/SKILL.md) e [promoção da contingência](../../promover-vps-de-contingencia/SKILL.md).

Os dois perfis compartilham os procedimentos de [domínios e rotas](../../configurar-dominios-da-stack/SKILL.md), [Supabase por ambiente](../../configurar-supabase-por-ambiente/SKILL.md) e [ensaio de restauração](../../ensaiar-restauracao-da-stack/SKILL.md).

Nos templates, a homologação opera sob demanda no modelo de uma VPS, com limite agregado de recursos. No modelo de duas VPS, o nó ativo mantém a homologação disponível. Os templates incluem o [Bull Board para acompanhar filas BullMQ](../../configurar-bull-board/SKILL.md), frontend Cloudflare, banco e autenticação Supabase, monitoramento e recuperação. Consulte o [guia dos templates e resultados dos ensaios](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/ensaio-vps-3.8.0.md).

## Monitorar a VPS e publicar um projeto Compose

Peça **“Mostre a CPU e a memória da VPS e abra o consumo por projeto no Grafana.”** O painel usa métricas do host e dos serviços Compose coletadas pelo Prometheus. Para atualizar um backend na Hostinger, o fluxo conecta o plano Terraform, quando necessário, ao deploy do projeto pelo GitHub Actions e à checagem da versão no destino. [Monitoramento com Grafana](../../monitorar-infraestrutura/SKILL.md) · [Implantação na Hostinger](../../planejar-infraestrutura/SKILL.md)

## Operar infraestrutura, APIs e MCPs

Para [resumir o consumo do servidor](../../resumir-consumo-servidor/SKILL.md), peça o uso de CPU, memória e disco. O padrão é de seis horas e o período pode ser ajustado.

Para verificar a cobertura do backend, peça **“Quais serviços estão sem logs, métricas ou painéis no Grafana?”**. A auditoria aponta as lacunas por serviço. [Auditoria de cobertura](../../auditar-cobertura-grafana/SKILL.md)

Peça **“checkup VPS1”**, **“checkup VPS2”** ou **“checkup de segurança”** conforme o ambiente que deseja avaliar. [Critérios e exemplos de uso](../../checkup-infra/references/aceite-vps.md)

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

O responsável humano define o mandato em `ceo-mandate.md`, na área de governança do projeto. O mandato começa vazio. Nele, a empresa pode delegar decisões com escopo, limites e vigência. O parecer, a decisão e a evidência ficam na task, e a fila indica quem precisa decidir.

| Tribo | Direção | Decisões dentro da alçada delegada |
| --- | --- | --- |
| Finance | John · CFO | Caixa, cobrança, conciliação, margem e prioridades financeiras dentro do orçamento autorizado. |
| Growth | Ana · CGO | Canais, aquisição, vendas, experimentos de campanha e distribuição da verba comercial. |
| Ops | Clara · COO | Capacidade de entrega, implantação, atendimento, pessoas, fornecedores e auditoria de entregas. |
| Produto | Manu · CPO | Portfólio, prioridades de produto, marca, experiência, ativação e instrumentação. |
| Tech | Rafa · CTO | Implementação, infraestrutura, segurança, integrações, manutenção e recuperação de serviços. |

**Dave é o CEO operacional.** Sua lotação principal fica em Finance e seu mandato pode abranger as cinco tribos. Uma consulta entre áreas continua com o diretor de origem. Se uma campanha exigir adiar uma implantação contratada, Ana e Clara apresentam alternativas, impacto e prazo a Dave. Ele decide quando o conflito cabe no mandato executivo. Uma decisão reservada, uma assinatura pessoal ou uma ampliação das próprias alçadas volta ao responsável humano. Gastos, contatos externos, mudanças de acesso e deploys exigem autorização aplicável e permissão no sistema de destino. [Matriz de decisões e exemplos](guide/decisions.md)

Em chamadas por nome atual, use o papel técnico da ficha. Se a pessoa usar um nome antigo, considere também a função que ela pediu. Dani qualifica leads, Dan mantém infraestrutura em nuvem e Danilo integra dados. “Paula de RH” chega a Marina e “Ana de auditoria” chega a Paula. Ana dirige Growth e Robert cuida de marca. John responde por finanças e Dave pela direção executiva. Pergunte qual entrega a pessoa deseja quando nome e cargo indicarem papéis incompatíveis.

## Os 42 agentes por tribo

As cinco tribos estão organizadas por squad principal. Clique no nome para abrir a ficha de atuação. Para delegar pelo identificador técnico, consulte o [índice de papéis nativos](manual/INDICE.md#nomes-completos-das-delegações).

No perfil Balanced, 38 agentes usam esforço dinâmico conforme a tarefa. Quatro têm esforço fixo por função. Lia em `low`, Elisa em `medium`, Luiz e Nanda em `high`. Dani, Gui, Nina e Sol passam a usar a escala dinâmica. A escala dinâmica usa `low` para tarefas leves, `medium` para normais e `high` para críticas. [Guia de esforço e exemplos por agente](guide/agent-effort.md)

### Growth · 9 agentes

| Foto | # | Persona / função | Especialidade | Squad principal | Esforço no Balanced e motivo |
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

| Foto | # | Persona / função | Especialidade | Squad principal | Esforço no Balanced e motivo |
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

| Foto | # | Persona / função | Especialidade | Squad principal | Esforço no Balanced e motivo |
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

| Foto | # | Persona / função | Especialidade | Squad principal | Esforço no Balanced e motivo |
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

| Foto | # | Persona / função | Especialidade | Squad principal | Esforço no Balanced e motivo |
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

| Quando precisar | O que pedir ao ZAIP-AIOS |
| --- | --- |
| Confirmar uma entrega | “Confira se os arquivos da tarefa T-12 continuam iguais aos que passaram nos testes.” |
| Retomar uma publicação interrompida | “Retome a T-12 e confira se a tag e o ZIP já chegaram ao GitHub. Não repita o envio.” |
| Recuperar um arquivo alterado | “Restaure o manifesto da versão aprovada e rode o teste de novo. Se falhar, desfaça a correção.” |
| Pedir uma segunda revisão | “Antes de começar, configure a tarefa para exigir a assinatura do revisor. Se algum arquivo mudar, peça uma nova revisão.” |
| Dividir um trabalho | “Separe os arquivos de conteúdo e de design. Revise as duas partes antes de integrar.” |
| Consultar uma regra | “Qual é o preço vigente? Mostre a fonte e avise se houver informação conflitante.” |

A recuperação automática exige um arquivo autorizado com o SHA-256 aprovado, que identifica o conteúdo esperado. A revisão assinada exige a chave pública do revisor cadastrada antes da aprovação da tarefa. Para conferir uma publicação, registre o destino na fila antes de enviar. Se o GitHub estiver indisponível ou o conteúdo divergir, a ação continua pendente.

O coordenador pode pedir a saída compacta com `--resumo`. O histórico completo permanece acessível em `python .agents/tools/task_queue.py detalhes T-12`. Para usar verificações objetivas e registrar marcos, siga o [guia da fila](../../coordenar-trabalho/references/queue.md).

Uma rodada toma no máximo um card elegível. Os executores precisam compartilhar o mesmo checkout físico em disco local e manter aberto o processo que detém a trava. Uma tentativa em aberto exige inspeção antes da retomada pelo mesmo ID. Para executar a fila em outro chat, consulte os comandos e as condições de recuperação no [guia da fila](../../coordenar-trabalho/references/queue.md).

### Contexto e memória

Peça **“O que ficou pendente nesta conversa?”**. Se estiver em outro chat, informe o ID da conversa ou da tarefa.

| Onde consultar | O que encontrar | Exemplo |
| --- | --- | --- |
| `.agents/context/` | Informações confirmadas que a equipe usa em novos trabalhos, com fonte e vigência. | A definição aprovada de “conta em risco”. |
| `.agents/memories/` | Resumos por conversa, análises, decisões, entregas e tarefas. | Por que a definição mudou e quem aprovou. |
| Sistema conectado | Dados atuais da conta autorizada. | Quais clientes se enquadram na definição hoje. |

Com o fluxo ativo e registro permitido, o agente inicia um resumo por chat e registra resultados úteis e pendências. A fila registra os próprios eventos. Para conferir o registro, execute `python -B .agents/tools/conversation.py status` na pasta do projeto. [Consulta e recuperação da memória](../references/conversations.md) · [Recibos da fila](../../coordenar-trabalho/references/queue.md)

**Quando duas fontes discordam**, peça **“Confira os prazos de entrega na área de vendas e mostre onde os textos divergem.”** A busca local sinaliza possíveis conflitos em português e aponta as linhas para conferir. Por exemplo, “48 horas” e “2 dias” são equivalentes. Se outra fonte disser “3 dias”, confirme a regra vigente antes de mudar o contexto.

Os caminhos gerenciados usam inglês. A atualização converte os antigos e sinaliza conflitos de destino. Use `.agents/context/media/` para imagens, áudios, vídeos e referências com autorização de uso.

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
│   ├── setup.json                    Perfil e preferências deste projeto
│   ├── version.md
│   └── guide/README.md              Índice dos sete guias por assunto
├── plugins/project-plugins.md        Recomendações e usos confirmados
├── context/
│   ├── media/                        Imagens, áudio, vídeo e referências de uso
│   ├── business/                     Empresa, oferta e decisões vigentes
│   ├── governance/ceo-mandate.md     Alçadas da direção
│   ├── operations/project-sources.md
│   ├── development/architecture/     Decisões técnicas do projeto
│   └── …                             Outras áreas do mapa
├── memories/
│   ├── installation.md                 Registro inicial do setup
│   ├── conversations/                Um Markdown por ID de chat, por ano/mês/dia
│   ├── decisions/                     Um recibo por decisão
│   ├── deliveries/                     Um recibo por entrega
│   ├── analyses/                     Um recibo por análise
│   ├── prds/                         Problema e resultado esperado
│   ├── specs/                        Escopo e critérios de aceite
│   └── tasks/                        Um JSON por tarefa executável
├── routines/process-queue.md         Exemplo inativo até pedido de agendamento
├── rules/zaip-workflow.md               Como trabalhar no projeto
├── requirements/zaip-queue.md         Garantias verificáveis da fila
└── tools/                            task_queue.py, conversation.py e authority.py
.codex/
└── agents/                           Perfis dos subagentes
```

</details>

O `AGENTS.md` orienta o agente a localizar as regras e as fontes do projeto. As skills permanecem no pacote. Consulte `.agents/zaip-aios/guide/` para os procedimentos de trabalho e o [guia de stack](guide/stack.md) para as dependências do projeto.

Em `.agents/context/`, `channels/` identifica os canais e as contas autorizadas, e `data/` registra definições de métricas e suas fontes. Uma entrega de área fica no caminho indicado pelo mapa. A tarefa guarda a referência, os testes e o resultado.

O setup inicia as áreas sem dados da empresa com **“Contexto ainda não configurado”**. A instalação completa já prepara as áreas de CS, administração, RH, finanças, jurídico e compliance em `customer-success`, `administration`, `people`, `finance`, `legal` e `compliance`. Antes de guardar documentos sensíveis, identifique quem pode ler o projeto e quais originais permanecem no sistema restrito.

Na raiz do projeto preparado, estes comandos consultam o mapa efetivo e a fila. Use os caminhos exibidos pelo mapa para localizar as fontes da equipe.

```sh
python .agents/tools/task_queue.py mapa
python .agents/tools/task_queue.py kanban
```

## Grafos de trabalho e Obsidian

**Para saber o que pode começar, consulte a fila.** O grafo de dependências (*Graph Engineering*) descreve quais tarefas precisam ser aceitas antes de outras. Por exemplo, para corrigir o caso “paguei e continuo sem acesso”, a tarefa de testar a correção pode depender da tarefa que a implementa. Registre essa dependência pelo ID ao preparar o card. Na raiz do projeto, leia o Kanban com `python .agents/tools/task_queue.py kanban`. A cada rodada, a fila assume no máximo uma tarefa pronta com os pré-requisitos aceitos. O ciclo de trabalho (*Loop Engineering*) acontece nesse mesmo ID: executar, comparar o resultado com o critério e registrar a evidência ou o bloqueio.

**Para entender de onde veio uma entrega, abra as notas no Obsidian.** O grafo local mostra as ligações entre documentos. Ele ajuda, por exemplo, a voltar de uma spec ao PRD que explica o problema e à conversa em que surgiu a decisão.

1. No Obsidian, escolha **Abrir pasta como cofre** e selecione a pasta existente `.agents/memories/` do projeto. Em uma instalação legada, use `python .agents/tools/task_queue.py mapa` para localizar as fontes antes de escolher a pasta. [Como abrir uma pasta existente](https://help.obsidian.md/Files+and+folders/Manage+vaults)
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

O exemplo de consumo da fila começa inativo. Para usá-lo, defina o escopo e o horário e torne a rotina vigente. O Codex informa pendências por arquivo. O cadastro confirma o agendamento, e o resultado da primeira rodada confirma a execução. [Guia de rotinas](../../criar-automacao/references/routines.md)

## Preparar os plugins da equipe

A lista opcional em `.agents/plugins/project-plugins.md` reúne recomendações e usos confirmados. O setup preserva a lista nas atualizações. Peça **“Atualize a lista de plugins usados neste projeto”** para registrar usos com evidência.

Peça **“Instale os plugins salvos deste projeto”** para ver o que está disponível, o que falta instalar e quais contas ainda precisam de conexão. O agente oferece a instalação pelo cliente quando possível. Login e permissões ficam com cada pessoa.

Para compartilhar uma indicação, diga **“Registre o Canva como plugin recomendado para a equipe”**. A lista orienta o onboarding. Todos os plugins disponíveis e autorizados podem ser usados, mesmo com a lista vazia ou ausente. [Instalar plugins do projeto](../../instalar-plugins-do-projeto/SKILL.md) · [Registrar recomendações e usos](../../atualizar-plugins-usados/SKILL.md)

## Usar os plugins conectados

O índice reúne as 350 skills distribuídas, incluindo 20 para aplicativos conectados, criação de plugins ZAIP e suporte. Habilite no mesmo chat o aplicativo que tem acesso à fonte. Confira conta, período, ambiente e permissões. Quando faltar acesso, um documento ou uma exportação pode permitir continuar a análise.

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

**ZAIP-AIOS · 96/100 na avaliação interna de engenharia de software de 13 de dezembro de 2026.** São 87 pontos nos nove critérios em comum e 9 em governança. A [avaliação interna](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/operacao.md#validação-da-v451) mede os recursos testados pela equipe. Para saber se a sua pasta está pronta, use o [check-up de instalação](#comece-pelo-projeto-aberto-no-codex).

A tabela compara apenas os **nove critérios em comum**, que somam até 90 pontos. Os dados dos demais produtos vêm da [matriz de 6 de agosto de 2026](https://github.com/zaip-ai/zaip-aios-builder/blob/6ec7173dbe2bdf5365007ca5d4dc6cdaabb5c7cc/README.md#compara%C3%A7%C3%A3o-com-os-principais-frameworks-concorrentes), que não avaliou governança separadamente.

| Produto | Pontos em comum /90 | Capacidade em destaque | Quando considerar |
| --- | ---: | --- | --- |
| **ZAIP-AIOS** | **87** | 350 skills, 42 agentes, 20 squads e 5 tribos com contexto, memória e fila por projeto. | Coordenar entregas entre áreas e retomar uma tarefa pela evidência registrada. |
| [Traycer](https://docs.traycer.ai/) | 78 | Planejamento e coordenação da implementação por agentes de código. | Dividir uma mudança de software em etapas e acompanhar a execução. |
| [AIOX Core](https://github.com/SynkraAI/aiox-core) | 76 | Framework com papéis de produto, desenvolvimento e qualidade. | Coordenar uma equipe de agentes ao longo da entrega de software. |
| [TLC Spec-Driven](https://github.com/tech-leads-club/agent-skills/blob/main/packages/skills-catalog/skills/%28development%29/tlc-spec-driven/SKILL.md) | 75 | Skill que liga requisitos a tarefas, testes e verificação independente. | Demonstrar quais critérios de uma spec foram cobertos antes do aceite. |
| [Kilo Code](https://github.com/Kilo-Org/kilocode) | 74 | Agente de programação com integração a editores e CLI. | Editar, depurar e revisar código no ambiente de desenvolvimento. |
| [Superpowers](https://github.com/obra/superpowers) | 74 | Método de programação com skills para planejamento, TDD e revisão. | Orientar um agente a testar e revisar a implementação em etapas pequenas. |
| [Roo Code](https://github.com/RooCodeInc/Roo-Code) | 73 | Extensão com modos para arquitetura, código e depuração. | Referência histórica de trabalho no editor. O mantenedor informa que a extensão foi encerrada. |
| [OpenClaw](https://github.com/openclaw/openclaw) | 67 | Assistente pessoal com sessões, ferramentas e canais de mensagens. | Atender pedidos de uma mesma pessoa em vários canais. |
| [OpenSpec](https://github.com/Fission-AI/OpenSpec) | 66 | Fluxo de propostas de mudança e especificações versionadas. | Revisar o comportamento esperado antes de incorporá-lo à especificação do projeto. |
| [Hermes Agent](https://github.com/NousResearch/hermes-agent) | 65 | Assistente com memória persistente, skills e agendamento. | Retomar preferências de um usuário e executar rotinas recorrentes. |
| [OpenCode](https://github.com/anomalyco/opencode) | 56 | Agente de programação de código aberto com interface de terminal. | Trabalhar diretamente no repositório e escolher o provedor de modelo. |

<details>
<summary>Como o ZAIP-AIOS chegou a 96/100</summary>

| Critério | Pontos /10 | Evidências e limites |
| --- | ---: | --- |
| Especificação e rastreabilidade | 10 | A aprovação vincula tarefa, revisão da spec, dependências, critérios, regras objetivas e partições. A entrega registra referências, hashes e o recibo. |
| Planejar, editar, testar e corrigir | 10 | O autorreparo recupera arquivos com hash aprovado, repete o teste e reverte em caso de falha. A validação usou o manifesto e o inventário assinado de uma distribuição. Mudanças de lógica exigem outra estratégia. |
| Multiagentes e isolamento | 9 | A tarefa delimita os arquivos por especialista. O coordenador revisa e integra cópias, recusando sobreposição e alterações concorrentes. O isolamento de permissões depende do cliente. |
| Arquitetura e repositório | 9 | O índice local seleciona fontes, módulos e dependências. As referências exigem revisão quando o destino muda. A análise de importações é parcial. |
| Testes, revisão e evidência | 10 | A fila permite exigir revisão assinada. A assinatura vincula observações, critérios, arquivos, execução e teste. A equipe administra as chaves e avalia a qualidade do parecer. |
| Retomada e idempotência | 10 | O executor reconcilia branches, tags e anexos do GitHub com o hash esperado. Falha ou divergência mantém o efeito pendente. Outros serviços exigem conferência manual. |
| Integridade da distribuição | 10 | O pacote reproduzível e seu inventário têm assinaturas Ed25519 separadas. O verificador confere a chave, o ZIP e os componentes. A confiança inicial na chave deve ser verificada fora do pacote. |
| Memória do projeto | 10 | A busca cruza fatos vigentes e sinaliza possíveis contradições em português sobre valores, prazos e regras. A revisão humana resolve ambiguidades e confirma a fonte. |
| [Governança e alçadas de decisão](guide/decisions.md) | 9 | A fila confere o responsável, o escopo e a validade da autorização. Revalida o mandato na conclusão e reserva decisões sensíveis à aprovação humana. A identidade declarada depende do controle de acesso ao projeto. |
| Uso em CLI, IDE e Codex | 9 | O diagnóstico identifica pasta ausente, instalação parcial, pausa e leitura restrita. A validação automatizada usa Codex e Python. O funcionamento no Dot depende dos recursos da sessão. |
| **Total** | **96/100** | |

A avaliação considera os recursos desta distribuição, os [testes de instalação e atualização](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/operacao.md) e os registros da fila. A verificação de perfis usou o Codex com respostas simuladas localmente.

</details>

<details>
<summary>Comparar os nove critérios em comum</summary>

Cada coluna soma até 90 pontos. Notas de 9 a 10 indicam capacidade de referência, de 7 a 8 indicam capacidade forte, de 5 a 6 indicam cobertura parcial e de 0 a 4 indicam pouca evidência no critério.

| Critério | ZAIP-AIOS | OpenClaw | Traycer | Kilo Code | Hermes Agent | AIOX Core | Roo Code | OpenCode | TLC Spec-Driven | Superpowers | OpenSpec |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Especificação e rastreabilidade | 10 | 6 | 7 | 6 | 6 | 9 | 6 | 3 | 9 | 8 | 9 |
| Planejar, editar, testar e corrigir | 10 | 7 | 9 | 10 | 7 | 9 | 9 | 8 | 9 | 9 | 6 |
| Multiagentes e isolamento | 9 | 9 | 9 | 8 | 7 | 9 | 8 | 4 | 8 | 9 | 5 |
| Arquitetura e repositório | 9 | 8 | 9 | 8 | 7 | 8 | 8 | 8 | 7 | 7 | 8 |
| Testes, revisão e evidência | 10 | 9 | 9 | 9 | 8 | 9 | 9 | 5 | 9 | 9 | 8 |
| Retomada e idempotência | 10 | 7 | 9 | 7 | 7 | 8 | 7 | 6 | 8 | 8 | 7 |
| Integridade da distribuição | 10 | 8 | 8 | 8 | 8 | 7 | 8 | 6 | 7 | 7 | 6 |
| Memória do projeto | 10 | 8 | 9 | 8 | 9 | 9 | 8 | 7 | 9 | 8 | 8 |
| Uso em CLI, IDE e Codex | 9 | 5 | 9 | 10 | 6 | 8 | 10 | 9 | 9 | 9 | 9 |
| **Total /90** | **87** | **67** | **78** | **74** | **65** | **76** | **73** | **56** | **75** | **74** | **66** |

Os comandos e os limites do fluxo local estão no [guia da fila](../../coordenar-trabalho/references/queue.md). A [matriz de decisões](guide/decisions.md) explica quais ações cabem ao diretor, ao CEO e ao responsável humano.

</details>

## Preparar o ZIP de envio

O arquivo para compartilhar é **`dist/ZAIP-AIOS v4.zip`**. A cópia `dist/zaip-aios-<versão>-envio.zip` tem o mesmo conteúdo e identifica a versão testada. Na raiz deste repositório, use PowerShell e Python 3.11 ou superior para gerar e verificar o ZIP do manifesto vigente.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe tools/pacote.py inventario
.\.venv\Scripts\python.exe tools/pacote.py envio --offline
$versaoPlugin = (Get-Content -Raw plugin/plugin.json | ConvertFrom-Json).version
$pacoteZaip = "dist/zaip-aios-$versaoPlugin-envio.zip"
.\.venv\Scripts\python.exe tools/pacote.py verificar $pacoteZaip --offline
.\.venv\Scripts\python.exe -m unittest discover -s tests -p 'test_*.py' -v
```

Na [Release do GitHub](https://github.com/zaip-ai/zaip-aios-plugin-mcp/releases), baixe o ZIP versionado, o inventário `.components.json` e as duas assinaturas `.sig` na mesma pasta. Confira a chave de confiança e execute `python tools/release_integrity.py CAMINHO_DO_ZIP` com OpenSSH instalado. Consulte o [procedimento de validação](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/operacao.md#validação-da-v451) e a [comparação de tokens](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/auditoria-contexto-v4.md).

A verificação offline compara o conteúdo extraído com o inventário. O ensaio opcional `tests/ensaio_negocio.py` usa uma sessão autenticada do Codex para avaliar decisões com dados fictícios. Para reproduzir os testes de instalação e descoberta dos perfis, consulte o guia de operação. [Pacotes disponíveis](https://github.com/zaip-ai/zaip-aios-plugin-mcp/tree/main/dist/) · [Inventário](../../../assets/inventory.json) · [Guia de operação e testes](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/operacao.md)

Para publicar a entrega atual no GitHub, peça **“faça deploy”**. Esse pedido autoriza a publicação no destino definido. Para uma versão fechada do plugin, o agente confere o ZIP com o recibo de distribuição. O [recibo de distribuição](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/operacao.md#histórico-da-distribuição) identifica a versão e o SHA-256 do ZIP aprovado. [Deploy no GitHub](../../deploy-github/SKILL.md)
