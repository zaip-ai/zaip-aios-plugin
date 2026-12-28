# Guias do projeto

## Guia passo a passo

Abra a **Central de ajuda** no painel que estiver usando e escolha **Abrir guia**. Selecione o assunto pelo menu ou avance pelo rodapé. Clique nas capturas para ampliá-las. O guia e as imagens funcionam offline. Os formulários de atendimento abrem em outra aba e exigem internet.

1. [Instalação](01-instalacao.md) · Como começar em um projeto?
2. [Primeiros passos](02-primeiros-passos.md) · Como apresentar a empresa ao agente?
3. [Visão geral](03-visao-geral.md) · O que o ZAIP-AIOS pode fazer pela equipe?
4. [Áreas e squads](04-equipes.md) · A quem pedir ajuda?
5. [Setup do projeto](05-setup.md) · Como controlar o funcionamento nesta pasta?
6. [Perfis e velocidade](06-perfis.md) · Como equilibrar qualidade, tempo e consumo?
7. [Plugins e acessos](07-plugins.md) · Quando preciso conectar um serviço?
8. [Mapa das pastas](08-pastas.md) · Onde encontro cada parte do projeto?
9. [Regras e skills](09-metodos.md) · Como o agente escolhe o que fazer?
10. [Codex e dados locais](10-ambiente.md) · O que é compartilhado e o que fica na máquina?
11. [Contexto e regras](11-contexto.md) · Qual regra vale para o meu caso?
12. [Memórias e decisões](12-memorias.md) · Como distinguir o que aconteceu do que foi decidido?
13. [Da reunião à tarefa](13-reunioes.md) · Como transformar uma reunião em próximos passos?
14. [Jornadas e tarefas](14-work.md) · Como acompanhar uma entrega do início ao fim?
15. [Prioridade e aceite](15-fila.md) · Como saber o que executar primeiro?
16. [Rotinas e histórico](16-rotinas.md) · Como acompanhar pendências e preservar o histórico?
17. [Dashboard](17-dashboard.md) · Como acompanhar o projeto no Dashboard?
18. [Brain local](18-brain.md) · Como começar a explorar o projeto?
19. [Mundi](19-mundi.md) · Como ler o mapa de clientes no Mundi?
20. [Ajuda e revisão](20-ajuda.md) · Como tirar dúvidas e pedir suporte?
21. [Documentos e acesso](21-drive.md) · Como consultar o original de um documento?
22. [Transcrições do Meet](22-meet.md) · Como encontrar a transcrição certa?
23. [Aprovação e vigência](23-aprovacao.md) · Quando uma escolha passa a orientar a equipe?
24. [Perguntar ao Brain](24-pesquisa.md) · Como investigar uma pergunta com fontes?
25. [Importar contatos](25-planilha.md) · Como preparar uma planilha para o mapa?
26. [Leitura do mapa](26-mapa.md) · Como interpretar uma concentração de clientes?
27. [Revisões e exceções](27-revisoes.md) · Como mudar uma regra sem interromper o trabalho?
28. [Histórico das decisões](28-decisoes.md) · O que mudou desde a aprovação?
29. [Filtros e reprodução](29-filtros.md) · Como explorar o cérebro ao longo do tempo?
30. [Calendário](30-calendario.md) · O que aconteceu em uma data específica?
31. [Portfólio](31-portfolio.md) · Como conferir o estágio de um produto ou projeto?
32. [Aprendizados e insights](32-aprendizados.md) · Como avaliar o resultado de uma decisão?
33. [Ações e arquivos](33-acoes.md) · Como conferir o que aconteceu depois de um pedido?

## Percursos por painel

- **Dashboard** · Em **Abrir guia**, consulte o funcionamento do ZAIP-AIOS e as 14 páginas do painel. **Como usar** abre a etapa da página atual. Em **Referências técnicas**, D01 a D15 explicam as telas, os filtros e os cálculos. R01 a R08 detalham o funcionamento do ZAIP-AIOS. O X ou Esc volta um nível.
- **Brain** · Abra Central de ajuda → Abrir guia. No celular, abra Menu primeiro. O percurso tem 18 etapas. A ordem dos arquivos é 18, 11, 12, 21, 22, 13, 23, 27, 28, 29, 14, 15, 30, 31, 32, 24, 33 e 16. No computador, pesquise por assunto nos dois guias. No celular, escolha a etapa na lista. Em Referências técnicas, B01 a B15 explicam o mapa, metadados, filtros, vigência, revogação, jornadas, análises e fontes. R01 a R08 detalham a operação do ZAIP-AIOS.
- **Mundi** · Abra Central de ajuda no menu de importação ou em Configurações. Siga 19, 25 e 26 para preparar uma base, importar e interpretar os resultados.
- **Referências R01 a R08** · Na central de qualquer painel, escolha Referências técnicas. O menu de assuntos reúne o conteúdo integral dos guias de operação. A numeração do rodapé indica a posição dentro do percurso escolhido.

## Referências para consulta

Os guias de consulta usam prefixos R01 a R08. Os comandos continuam localizando cada seção pelo assunto. O percurso numerado é para leitura humana. Em um projeto já existente, confira os assuntos disponíveis com `python -B .agents/tools/zaip.py guia`. A presença destas páginas não instala recursos nem migra dados.

**Primeiro acesso?** Abra a pasta no Codex e peça “Faça um check-up da instalação do ZAIP-AIOS”. Para personalizar as respostas, diga “Continue a configuração da empresa”.

**Painel local** · Abra `ZAIP-AIOS Dashboard.html` na raiz ou `.agents/dashboard/index.html`. Em Tarefas, abra um cartão para conferir etapas, evidências e vínculos com PRD e Spec. Em **Jornadas e curadoria**, revise os agrupamentos. Consulte entregas, análises e conversas em Memórias. Use Pendências para revisar tarefas e decisões. Em Governança, confira a autonomia e os recibos das rotinas.

**Atualização** · O painel procura mudanças a cada 10 segundos. Após editar os arquivos do projeto, rode `python -B .agents/tools/dashboard.py` na raiz. Preserve os controles de `.local/zaip-aios/`. O cache do painel fica em `.local/dashboard/`. Nunca publique `.local/` e confira os dados de cada HTML antes de compartilhar.

**Após clonar** · Abra o painel no Chrome ou Edge. Clique em **Selecionar pasta e reconstruir**, escolha a raiz do repositório e permita a gravação. Para refazer a prévia, abra a engrenagem e **Reconstruir dados locais**. O navegador não valida aprovações nem recupera o histórico da operação. Consulte a instalação e as fontes de origem para conferir esses registros.

**Comparar Dashboard e Brain** · Confira se os dois painéis mostram o mesmo projeto e se os filtros e as datas de atualização coincidem. No Dashboard, o filtro de tarefas considera a última movimentação. O período exclui registros sem data. Cada tarefa conta uma vez, ainda que apareça em duas frentes. Jornadas e subjornadas não entram no total. O cálculo de progresso da base exclui rascunhos e tarefas canceladas. Com sete tarefas, uma cancelada, um rascunho e três concluídas, o progresso é 3/5. Sem tarefas elegíveis, aparece um traço. Gere as duas cópias juntas com `python -B .agents/tools/zaip.py paineis`.

**Abrir o mesmo registro** · Use o atalho entre painéis em uma tarefa, decisão ou entrega. Confira o projeto e o ID na outra aba. Volte à aba original para manter a busca e a posição. Se o navegador bloquear o acesso ou a outra cópia estiver ausente, abra o painel do mesmo projeto e busque o ID.

## Como escolher entre os 29 novos métodos da v6.3

Descreva o resultado desejado em linguagem comum. O primeiro nome indica o titular. Quando houver apoio, ele aparece entre parênteses. Uma sugestão de método não concede acesso nem autoriza a execução.

### Demonstração, registros e trabalho

Para uma demo, indique se quer uma apresentação, um protótipo, uma conta na aplicação ou um ambiente separado. Reutilize somente um cadastro de demonstração confirmado. Use dados fictícios, bloqueie cobranças e envios reais e combine o prazo de acesso e a limpeza. Para avaliar uma gravação, use `analisar-demonstracao-produto`.

| Exemplo de pedido | Método | Titular (apoio) |
|---|---|---|
| Prepare uma conta demo no sistema atual. | Preparar demonstração no sistema existente · `preparar-demonstracao-sistema` | Leo (Luiz) |
| Crie uma pasta para contratos no Drive. | Criar estrutura de pastas · `criar-estrutura-pastas` | Leo |
| Registre um conhecimento de vendas no contexto. | Registrar conhecimento verificável · `registrar-conhecimento` | Lia |
| Registre uma síntese desta conversa com data e origem. | Registrar conversa · `registrar-conversa` | Lia |
| Registre a proposta de desconto para aprovação. | Registrar decisão ou proposta · `registrar-decisao` | Renata |
| Crie uma tarefa em rascunho. | Criar tarefa em rascunho · `criar-tarefa` | Manu |
| Crie uma jornada para reduzir o tempo de atendimento. | Criar jornada · `criar-jornada` | Manu |
| Separe a revisão da triagem dentro dessa jornada. | Criar subjornada · `criar-subjornada` | Manu |

### Análises e resultados

Para começar, peça `realizar-analise` e indique a pergunta e as fontes. Para novas evidências sobre a mesma questão, cite o ID da versão anterior. Uma conversa, ata ou tarefa isolada não gera perguntas, aprendizados ou insights.

| Exemplo de pedido | Método | Titular (apoio) |
|---|---|---|
| Revise a conclusão da análise A-42 com a nova revisão da ata. | Revisar análise · `revisar-analise` | Gabi |
| Investigue a pergunta em aberto sobre os atrasos. | Investigar pergunta de uma análise · `investigar-pergunta` | Gabi |
| Teste a hipótese do insight I-7 com os resultados do mês seguinte. | Validar hipótese de um insight · `validar-insight` | Iris |
| Confira se o aprendizado do piloto vale na nova região. | Revisar aprendizados · `revisar-aprendizados` | Bia |
| Compare as análises sem contar duas vezes a mesma ata. | Consolidar análises · `consolidar-analises` | Gabi |
| Liste perguntas abertas das análises. | Consultar resultados de análises · `consultar-resultados-analises` | Lia |

### Mudanças em estruturas existentes

| Exemplo de pedido | Método | Titular (apoio) |
|---|---|---|
| Planeje a reorganização das pastas e dos caminhos usados. | Refatorar estrutura de pastas · `refatorar-estrutura-pastas` | Tati |
| Refatore o banco de dados sem perder dados. | Refatorar banco de dados · `refatorar-banco-dados` | Tati |

### Google no sistema do cliente

Para consultar uma conta já conectada no Codex, confira o plugin e a permissão. Para integrar o Google ao seu produto, configure o OAuth, escolha a API e valide o acesso por empresa e usuário. Solicite apenas as permissões de cada função. Mantenha segredos fora do chat. A preparação para verificação, o envio ao Google e a aprovação são etapas distintas.

| Exemplo de pedido | Método | Titular (apoio) |
|---|---|---|
| Configure OAuth do Google no meu SaaS para clientes externos. | Configurar OAuth do Google para clientes externos · `configurar-google-oauth` | Danilo (Luiz) |
| Conecte o Google Drive ao meu sistema via OAuth. | Integrar Google Drive via API · `integrar-google-drive-api` | Danilo |
| Integre a API do Gmail no meu sistema. | Integrar Gmail via API · `integrar-gmail-api` | Danilo |
| Use a API do Google Calendar para agendar um evento. | Integrar Google Calendar via API · `integrar-google-calendar-api` | Danilo |
| Crie uma sala usando a API do Google Meet. | Integrar Google Meet via API · `integrar-google-meet-api` | Danilo |
| Edite um documento via API do Google Docs. | Integrar Google Docs via API · `integrar-google-docs-api` | Danilo |
| Importe o intervalo combinado da planilha. | Integrar Google Sheets via API · `integrar-google-sheets-api` | Danilo |
| Crie uma apresentação usando a API do Google Slides. | Integrar Google Slides via API · `integrar-google-slides-api` | Danilo |
| Liste os contatos de teste pela People API. | Integrar Google Contacts pela People API · `integrar-google-contacts-api` | Danilo |
| Implemente a API do Google Ads no meu sistema via OAuth. | Integrar Google Ads via API · `integrar-google-ads-api` | Enzo |
| Consulte um relatório do GA4 pela Analytics Data API com OAuth. | Integrar Google Analytics GA4 via API · `integrar-google-analytics-api` | Hugo |
| Teste a renovação e a revogação do OAuth Google já instalado para dois clientes. | Validar acesso OAuth do Google · `validar-google-oauth` | Luiz (Danilo) |
| Prepare as evidências para a revisão do Google sem enviar. | Preparar verificação do Google OAuth · `preparar-verificacao-google-oauth` | Danilo (Luiz) |

## Atendimento por assunto

Na raiz do projeto preparado, execute `python -B .agents/tools/zaip.py guia` para listar assuntos. Acrescente o nome escolhido, por exemplo `python -B .agents/tools/zaip.py guia planejamento`. Os pedidos abaixo também podem ser feitos em linguagem comum. Abra apenas a seção necessária.

| Pedido | Assunto do guia | Resultado esperado |
|---|---|---|
| Qual regra vale para esta venda? | `fontes`, `consulta` | Escopo, vigência e obrigações da área |
| A proposta deve virar uma regra? | `policies`, `decisao`, `alcada` | Prévia, aprovador humano, efeito e histórico |
| Isso precisa de uma jornada? | `planejamento`, `jornadas` | Avulsa, jornada ou frente com aceite próprio |
| Como levar o rascunho à fila? | `fila`, `nivel`, `aceite`, `retomada` | Refinamento, autorização separada e prova |
| Onde está o original? | `drive` | Provedor, pasta privada e referência |
| O que ficou combinado no Meet? | `reunioes` | Ata e, quando solicitados, propostas e rascunhos vinculados |
| O que os dados permitem concluir? | `analises` | Questão, fontes, evidências, limites e conclusões da análise |
| O que devo decidir primeiro? | `curadoria` | Prioridade, prazo, responsável e opções de resposta |
| Como resumir tarefas antigas? | `historico` | Diagnóstico e consolidação manual por período |
| Como consultar as páginas offline? | `painel-work`, `brain-work`, `mapa-offline` | Dashboard, Brain e Mundi |
| Como atualizar um projeto antigo? | `migracao-work` | Prévia, backup, conversão autorizada e recuperação |

Para investigar uma reunião, peça “Analise a ata e registre apenas os aprendizados que tenham evidência de resultado”. A skill `realizar-analise` pode reutilizar uma ata já processada. Para receber apenas a síntese, peça “só ata”. Para manter o resultado no chat, diga “sem registro”.

O [guia de curadoria](R06-curation.md) reúne as etapas e exemplos. Confira o layout do projeto antes de usar os comandos de Work.

Para excluir uma memória ou corrigir links, consulte [Histórico do Brain](R01-workflow.md#histórico-do-brain). O Git guarda as revisões e o GitHub reúne as versões publicadas.

| Nº | Quero… | Consultar |
| --- | --- | --- |
| R01 | Saber quando basta uma resposta e quando criar uma tarefa | [Fluxo de trabalho](R01-workflow.md) |
| R02 | Escolher entre Balanced, Economic e Uniform | [Perfis dos agentes](R02-agent-effort.md) |
| R03 | Conferir o que ficou salvo ou recuperar uma conversa | [Memória](../../references/conversations.md) |
| R04 | Ver o Kanban, retomar uma tarefa ou validar a entrega | [Fila](../../../coordenar-trabalho/references/queue.md) |
| R05 | Descobrir quem pode aprovar uma mudança | [Decisões](R05-decisions.md) |
| R06 | Encontrar políticas, propor uma decisão e conferir sua vigência | [Curadoria](R06-curation.md) |
| R07 | Instalar, agendar ou atualizar uma rotina | [Rotinas](../../../criar-automacao/references/routines.md) |
| R08 | Conferir o que é necessário para trabalhar nesta pasta | [Requisitos técnicos](R08-stack.md) |

Para preparar as ferramentas da equipe, peça “Instale os plugins salvos deste projeto”. A lista é opcional.

## Onde guardar e consultar

Use `python -B .agents/tools/zaip.py guia contexto` para escolher a fonte vigente e saber quando consultar o histórico. Antes de ler ou escrever, consulte `python -B .agents/tools/zaip.py task_queue mapa`. Os caminhos lógicos apontam para a mesma fonte em todos os agentes. As seis áreas de `.agents/context/` organizam Conhecimento em `knowledge/` e Regras em `rules/`. Crie subpastas só quando usadas.

Mapa de cada área em `knowledge/README.md`. Consulte as regras gerais e as da subárea em `rules/` antes de agir. Em Operações, as fontes e a configuração das equipes ficam em `operations/knowledge/project-sources.md` e `operations/knowledge/team-setup.md`.

| Pasta | Responsável | Escopo e exemplo | Onde guardar os demais materiais |
|---|---|---|---|
| `business/` | Dave · CEO | Perfil, modelo de negócios, estratégia e definições empresariais vigentes. Exemplo em `knowledge/company.md`. | Metas numéricas em goals e histórico em memories. |
| `finance/` | John · CFO | Finanças, contabilidade, jurídico, compliance e governança. Exemplo em `knowledge/legal/contract-review.md`. | Original no armazenamento privado e conhecimento confirmado em finance/knowledge/contracts. |
| `growth/` | Ana · CGO | Marketing, vendas, canais, CRM, tracking e métricas comerciais. Exemplo em `knowledge/sales/playbook.md`. | Pipeline de dados em technology e metas aprovadas em goals. |
| `operations/` | Clara · COO | Administração, pessoas, atendimento, sucesso do cliente e implantação. Exemplo em `knowledge/customer-success/onboarding.md`. | Estratégia de retenção de produto em product. |
| `product/` | Manu · CPO | Produto, branding, design, experiência e retenção. Exemplo em `knowledge/branding/brandbook.md`. | Arquivo do logotipo no provedor configurado e atendimento em operations. |
| `technology/` | Rafa · CTO | Desenvolvimento, arquitetura, infraestrutura, engenharia de dados, segurança e integrações. Exemplo em `knowledge/data-engineering/pipeline.md`. | Definição da métrica comercial em growth. |

Antes de criar conteúdo, procure o original pelo assunto, produto e vigência. A diretoria que mantém a fonte guarda a versão vigente e o playbook. As demais apontam para ela. Entre duas versões do mesmo escopo, prevalece a aprovada e vigente pela área responsável. Se ambas divergirem ou faltar prova da vigência, preserve as duas, suspenda a decisão afetada e solicite confirmação ao responsável. A data de modificação isolada não decide.

Guarde entregas em `.agents/memories/deliveries/` e análises em `.agents/memories/analyses/`. Cada ficha de `insights/`, `learnings/` ou `questions/` dentro de `analyses/` exige o `analysis_id` de uma análise existente. Uma conversa, tarefa ou ata pode motivar uma análise. Se faltar a origem de uma ficha antiga, confira as evidências antes de conciliá-la.

Metas aprovadas ficam em `.agents/goals/goals.json`, criado sob demanda. O mandato e os limites de rotinas ficam em `.agents/rules/ceo-mandate.md` e `.agents/rules/autonomy-policy.json`. Em Work, consulte as tarefas em `.agents/work/tasks/` e os vínculos em `.agents/work/journeys/index.json`. Consulte `.agents/decisions/<área>/` para escolhas e propostas. Leia o histórico em `.agents/memories/` apenas por pedido de histórico, ID, retomada autorizada ou dependência direta da tarefa. Para localizar uma referência antiga, use `python -B .agents/tools/task_queue.py mapa --referencia CAMINHO`.
