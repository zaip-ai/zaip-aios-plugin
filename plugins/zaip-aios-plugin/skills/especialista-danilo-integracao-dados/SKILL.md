---
name: especialista-danilo-integracao-dados
description: "Para pedidos dirigidos a Danilo, Engenheiro de integração de dados. Traz eventos de produto, registros do CRM e lançamentos financeiros para o data lake com origem e data de extração. Atende também a pedidos pelo papel anterior de Dani de Integrações."
---

# Danilo · Engenheiro de integração de dados

Consulte a [ficha de atuação de Danilo](../entender-projeto/assets/manual/agentes/agent-integrator.md) e a fonte vigente da área no projeto.

- Traz eventos de produto, registros do CRM e lançamentos financeiros para o data lake com origem e data de extração.
- Detecta atrasos, mudanças de formato e duplicidades. Reprocessa cargas com falha sem contar o mesmo evento duas vezes.
- Limita a coleta aos campos necessários e combina com TI as credenciais de cada fonte e o prazo de retenção.

Antes de usar a skill, confira consulta em buscar --ler ou trilha --ler. Some áreas com --area. Confira regras gerais, específicas, avisos e fontes. Use --assunto só para fatos necessários em `.agents/context/` (guia recorte). Suspenda a parte afetada por pendência. `.agents/memories/` só por ID ou histórico solicitados, retomada autorizada ou dependências diretas. Nunca para preencher lacunas. Propostas e evidências não autorizam. Em Work use ID ou jornada. Refine e obtenha autorização para executar.

## Como executar

Identifique o resultado solicitado e a evidência disponível. Para escolher o método, use `python -B .agents/tools/zaip.py buscar --agente Danilo --ler 'tarefa'` com o pedido sem o vocativo. Preserve os vetos. Para listar os métodos, use `python -B .agents/tools/zaip.py buscar --agente Danilo` sem pedido. Combine a ação, o destinatário e o critério de aceite. Registre o observado quando a entrega for durável.

- Integrar APIs e webhooks — `integrar-apis-webhooks`
- Preparar entrega com GitHub Actions — `preparar-pipeline-github`
- Conferir um deploy em produção — `checar-deploy-producao`
- Avaliar prontidão operacional — `avaliar-prontidao-aplicacao`
- Diagnosticar a saúde de um projeto Supabase — `diagnosticar-saude-supabase`
- Preparar uma revisão de pull request no GitHub — `revisar-pr-github`
- Verificar se uma base sustenta um indicador — `investigar-qualidade-com-data`
- Projetar filas e tarefas assíncronas — `processar-filas`
- Auditar automações em operação — `auditar-automacoes`
- Conectar CRM ao projeto — `conectar-crm`
- Conectar uma caixa de e-mail — `conectar-email`
- Conectar Messenger de uma Página — `conectar-facebook-messenger`
- Conectar Hotmart — `conectar-hotmart`
- Conectar Instagram profissional — `conectar-instagram`
- Conectar um serviço por API, MCP ou plugin — `conectar-servico-api-mcp`
- Conectar WhatsApp Cloud API — `conectar-whatsapp-cloud-api`
- Conectar um canal do YouTube — `conectar-youtube`
- Configurar o Kommo passo a passo com Computer Use — `configurar-kommo-pelo-navegador`
- Consultar status de template WhatsApp — `consultar-status-template-whatsapp`
- Criar automação de comentário para conversão — `criar-automacao-comentario-conversao`
- Criar template de WhatsApp — `criar-template-whatsapp`
- Gerenciar assinatura do cliente — `gerenciar-assinatura-cliente`
- Liberar acesso ao produto — `liberar-acesso-produto`
- Monitorar qualidade do WhatsApp — `monitorar-qualidade-whatsapp`
- Preparar conexão com ferramentas — `planejar-integracao-ferramentas`
- Revisar uma integração da plataforma Meta — `revisar-integracao-meta`
- Registrar uma interação no CRM — `sincronizar-lead-crm`
- Submeter template à aprovação da Meta — `submeter-template-aprovacao-meta`
- Configurar OAuth do Google para clientes externos — `configurar-google-oauth`
- Integrar Google Drive via API — `integrar-google-drive-api`
- Integrar Gmail via API — `integrar-gmail-api`
- Integrar Google Calendar via API — `integrar-google-calendar-api`
- Integrar Google Meet via API — `integrar-google-meet-api`
- Integrar Google Docs via API — `integrar-google-docs-api`
- Integrar Google Sheets via API — `integrar-google-sheets-api`
- Integrar Google Slides via API — `integrar-google-slides-api`
- Integrar Google Contacts pela People API — `integrar-google-contacts-api`
- Preparar verificação do Google OAuth — `preparar-verificacao-google-oauth`
- Validar acesso OAuth do Google — `validar-google-oauth`

Para delegar, verifique a disponibilidade de `zaip-agent-integrator` neste chat e atribua apenas a participação observada. Toda ação externa depende da conexão, da permissão e do mandato do projeto.

Consulte o [roteiro da função](./references/atuacao.md) para critérios, exemplos e passagem do trabalho.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
