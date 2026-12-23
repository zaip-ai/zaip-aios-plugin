# Guias do projeto

**Primeiro acesso?** Abra a pasta no Codex e peça “Faça um check-up da instalação do ZAIP-AIOS”. Para personalizar as respostas, diga “Continue a configuração da empresa”.

**Painel local** — dê dois cliques em `ZAIP-AIOS Dashboard.html` na raiz ou abra `.agents/dashboard/index.html`. A página procura mudanças a cada 10 segundos. Clique no cartão do Kanban para seguir PRD, SPEC, tarefa e provas. Consulte entregas, análises, decisões e conversas em Memórias. A engrenagem abre ajuda, câmbio e configuração. Após edições manuais, rode `python -B .agents/tools/dashboard.py` na raiz. Saldos e pausas dependem do executor protegido. Versione o atalho e `.agents/dashboard/index.html`. O cache descartável fica em `.local/dashboard/` na raiz. Depois de clonar, abra o HTML no Chrome ou Edge e clique em **Selecionar pasta e reconstruir**. Selecione a raiz do repositório e permita a gravação. Para refazer a prévia, use a engrenagem e **Reconstruir dados locais**. O navegador não valida aprovações nem recupera o histórico da operação. Nesses casos, use o setup. Preserve `.local/zaip-aios/` e nunca publique `.local/`.

Abra apenas o guia da sua dúvida.

Para excluir uma memória ou corrigir links, consulte [Histórico do Brain](workflow.md#histórico-do-brain). O Git guarda as revisões e o GitHub reúne as versões publicadas.

| Quero… | Consultar |
| --- | --- |
| Saber quando basta uma resposta e quando criar uma tarefa | [Fluxo de trabalho](workflow.md) |
| Escolher entre Balanced, Economic e Uniform | [Perfis dos agentes](agent-effort.md) |
| Conferir o que ficou salvo ou recuperar uma conversa | [Memória](../../references/conversations.md) |
| Ver o Kanban, retomar uma tarefa ou validar a entrega | [Fila](../../../coordenar-trabalho/references/queue.md) |
| Descobrir quem pode aprovar uma mudança | [Decisões](decisions.md) |
| Instalar, agendar ou atualizar uma rotina | [Rotinas](../../../criar-automacao/references/routines.md) |
| Conferir o que é necessário para trabalhar nesta pasta | [Requisitos técnicos](stack.md) |

Para preparar as ferramentas da equipe, peça “Instale os plugins salvos deste projeto”. A lista é opcional. O organograma e os exemplos de pedidos ficam em `.agents/zaip-aios/README.md`.

## Onde guardar e consultar

Use `python -B .agents/tools/task_queue.py mapa` antes de ler ou escrever. Os caminhos lógicos apontam para a mesma fonte em todos os agentes. As oito pastas ficam em `.agents/context/`. Crie subpastas só quando usadas.

| Pasta | Responsável | Escopo e exemplo | Onde guardar os demais materiais |
|---|---|---|---|
| `business/` | Dave · CEO | Perfil, modelo de negócios, estratégia e decisões empresariais vigentes. Exemplo em `company.md`. | Metas numéricas em goals e histórico em memories. |
| `documents/` | Acervo oficial | Documentos oficiais, contratos assinados, certidões, políticas institucionais e modelos. Exemplo em `contracts/registry.md`. | Análise jurídica em finance/legal. Prefira referência externa protegida para documentos sensíveis. |
| `finance/` | John · CFO | Finanças, contabilidade, jurídico, compliance e governança. Exemplo em `legal/contract-review.md`. | Contrato assinado em documents/contracts e permissões em policies. |
| `growth/` | Ana · CGO | Marketing, vendas, canais, CRM, tracking e métricas comerciais. Exemplo em `sales/playbook.md`. | Pipeline de dados em technology e metas aprovadas em goals. |
| `operations/` | Clara · COO | Administração, pessoas, atendimento, sucesso do cliente e implantação. Exemplo em `customer-success/onboarding.md`. | Estratégia de retenção de produto em product. |
| `product/` | Manu · CPO | Produto, branding, design, experiência e retenção. Exemplo em `branding/brandbook.md`. | Arquivo do logotipo em media e atendimento em operations. |
| `technology/` | Rafa · CTO | Desenvolvimento, arquitetura, infraestrutura, engenharia de dados, segurança e integrações. Exemplo em `data-engineering/pipeline.md`. | Definição da métrica comercial em growth. |
| `media/` | Acervo compartilhado | Imagens, logotipos, áudio, vídeo e licenças de uso. Exemplo em `logos/primary.svg`. | Brandbook em product/branding. Referencie mídias sensíveis, com origem e direitos de uso. |

Antes de criar conteúdo, procure o original pelo assunto, produto e vigência. A diretoria que mantém a fonte guarda a versão vigente e o playbook. As demais apontam para ela. Entre duas versões do mesmo escopo, prevalece a aprovada e vigente pela área responsável. Se ambas divergirem ou faltar prova da vigência, preserve as duas, suspenda a decisão afetada e solicite confirmação ao responsável. A data de modificação isolada não decide.

Metas aprovadas ficam em `.agents/goals/goals.json`, criado sob demanda. O mandato e os limites de rotinas ficam em `.agents/policies/ceo-mandate.md` e `.agents/policies/autonomy-policy.json`. Resultados e histórico ficam em `.agents/memories/`. Para localizar uma referência antiga, use `python -B .agents/tools/task_queue.py mapa --referencia CAMINHO`.
