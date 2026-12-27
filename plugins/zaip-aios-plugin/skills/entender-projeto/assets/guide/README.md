# Guias do projeto

## Guia passo a passo

Siga as etapas abaixo ou abra a **Central de ajuda** pela engrenagem do Dashboard ou pelo menu do Brain ou do Mundi. No guia, escolha um assunto pelo menu, avance ou volte pelo rodapé e abra as capturas para ampliar. Use a seta do cabeçalho para voltar aos canais de atendimento. O percurso e as imagens estão disponíveis offline. Os formulários do Jira exigem internet.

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

- **Dashboard** · Abra Configurações → Central de ajuda. As etapas 01 a 20 apresentam o ZAIP-AIOS e a operação do projeto.
- **Brain** · Abra Central de ajuda → Abrir guia. No celular, abra Menu primeiro. O percurso tem 18 etapas. A ordem dos arquivos é 18, 11, 12, 21, 22, 13, 23, 27, 28, 29, 14, 15, 30, 31, 32, 24, 33 e 16. Escolha o assunto pelo título ou avance pelo rodapé.
- **Mundi** · Abra Central de ajuda no menu de importação ou em Configurações. Siga 19, 25 e 26 para preparar uma base, importar e interpretar os resultados.
- **Referências R01 a R08** · Na central de qualquer painel, escolha Referências técnicas. O menu de assuntos reúne o conteúdo integral dos guias de operação. A numeração do rodapé indica a posição dentro do percurso escolhido.

## Referências para consulta

Os guias de consulta usam prefixos R01 a R08. Os comandos continuam localizando cada seção pelo assunto. O percurso numerado é para leitura humana. Em um projeto já existente, confira os assuntos disponíveis com `python -B .agents/tools/zaip.py guia`. A presença destas páginas não instala recursos nem migra dados.

**Primeiro acesso?** Abra a pasta no Codex e peça “Faça um check-up da instalação do ZAIP-AIOS”. Para personalizar as respostas, diga “Continue a configuração da empresa”.

**Painel local** — dê dois cliques em `ZAIP-AIOS Dashboard.html` na raiz ou abra `.agents/dashboard/index.html`. A página procura mudanças a cada 10 segundos. Em Tarefas, use **Jornadas e curadoria** para ver agrupamentos e pendências. Clique no cartão do Kanban para conferir evidências e, quando existirem, vínculos com PRD e Spec. Consulte entregas, análises e conversas em Memórias e as escolhas em Decisões. A engrenagem abre ajuda, câmbio e configuração. Após edições manuais, rode `python -B .agents/tools/dashboard.py` na raiz. Saldos e pausas dependem do executor protegido. Versione o atalho e `.agents/dashboard/index.html`. O cache descartável fica em `.local/dashboard/` na raiz. Depois de clonar, abra o HTML no Chrome ou Edge e clique em **Selecionar pasta e reconstruir**. Selecione a raiz do repositório e permita a gravação. Para refazer a prévia, use a engrenagem e **Reconstruir dados locais**. O navegador não valida aprovações nem recupera o histórico da operação. Nesses casos, use o setup. Preserve `.local/zaip-aios/` e nunca publique `.local/`.

## Atendimento por assunto

Na raiz do projeto preparado, execute `python -B .agents/tools/zaip.py guia` para listar assuntos. Acrescente o nome escolhido, por exemplo `python -B .agents/tools/zaip.py guia planejamento`. Os pedidos abaixo também podem ser feitos em linguagem comum. Abra apenas a seção necessária.

| Pedido | Assunto do guia | Resultado esperado |
|---|---|---|
| Qual regra vale para esta venda? | `fontes`, `consulta` | Escopo, vigência e obrigações da área |
| A proposta deve virar uma regra? | `policies`, `decisao`, `alcada` | Prévia, aprovador humano, efeito e histórico |
| Isso precisa de uma jornada? | `planejamento`, `jornadas` | Avulsa, jornada ou frente com aceite próprio |
| Como levar o rascunho à fila? | `fila`, `nivel`, `aceite`, `retomada` | Refinamento, autorização separada e prova |
| Onde está o original? | `drive` | Provedor, pasta privada e referência |
| O que ficou combinado no Meet? | `reunioes` | Memória, propostas e rascunhos vinculados |
| O que devo decidir primeiro? | `curadoria` | Prioridade, prazo, responsável e opções de resposta |
| Como resumir tarefas antigas? | `historico` | Diagnóstico e consolidação manual por período |
| Como consultar as páginas offline? | `painel-work`, `brain-work`, `mapa-offline` | Dashboard, Brain e Mundi |
| Como atualizar um projeto antigo? | `migracao-work` | Prévia, backup, conversão autorizada e recuperação |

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

Metas aprovadas ficam em `.agents/goals/goals.json`, criado sob demanda. O mandato e os limites de rotinas ficam em `.agents/rules/ceo-mandate.md` e `.agents/rules/autonomy-policy.json`. Em Work, consulte as tarefas em `.agents/work/tasks/` e os vínculos em `.agents/work/journeys/index.json`. Consulte `.agents/memories/` para a origem histórica e `.agents/decisions/<área>/` para escolhas e propostas. Para localizar uma referência antiga, use `python -B .agents/tools/task_queue.py mapa --referencia CAMINHO`.
