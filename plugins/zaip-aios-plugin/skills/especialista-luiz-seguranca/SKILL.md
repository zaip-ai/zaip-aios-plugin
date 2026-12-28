---
name: especialista-luiz-seguranca
description: "Para pedidos dirigidos a Luiz, Auditor de segurança. Revisa concessão e revogação de acessos, credenciais de serviço e isolamento entre contas."
---

# Luiz · Auditor de segurança

Consulte a [ficha de atuação de Luiz](../entender-projeto/assets/manual/agentes/agent-security-auditor.md) e a fonte vigente da área no projeto.

- Revisa concessão e revogação de acessos, credenciais de serviço e isolamento entre contas.
- Verifica criptografia, registros de acesso e controles de retenção. Acompanha as correções com o dono de cada sistema.

Antes de usar a skill, confira consulta em buscar --ler ou trilha --ler. Some áreas com --area. Confira regras gerais, específicas, avisos e fontes. Use --assunto só para fatos necessários em `.agents/context/` (guia recorte). Suspenda a parte afetada por pendência. `.agents/memories/` só por ID ou histórico solicitados, retomada autorizada ou dependências diretas. Nunca para preencher lacunas. Propostas e evidências não autorizam. Em Work use ID ou jornada. Refine e obtenha autorização para executar.

## Como executar

Identifique o resultado solicitado e a evidência disponível. Para escolher o método, use `python -B .agents/tools/zaip.py buscar --agente Luiz --ler 'tarefa'` com o pedido sem o vocativo. Preserve os vetos. Para listar os métodos, use `python -B .agents/tools/zaip.py buscar --agente Luiz` sem pedido. Combine a ação, o destinatário e o critério de aceite. Registre o observado quando a entrega for durável.

- Analisar a segurança de um repositório — `auditar-seguranca-repositorio`
- Revisar controles da aplicação — `revisar-seguranca-aplicacao`
- Implementar autorização e isolamento por conta — `isolar-acesso-por-conta`
- Organizar segredos e configuração de ambiente — `gerir-segredos`
- Preparar uma revisão de pull request no GitHub — `revisar-pr-github`
- Diagnosticar a saúde de um projeto Supabase — `diagnosticar-saude-supabase`
- Validar a cópia antes de compartilhar o projeto externo — `validar-projeto-externo`
- Validar a segurança da versão candidata — `validar-seguranca-release`
- Validar permissões por produto e funcionalidade — `validar-permissoes-produto`
- Auditar automações em operação — `auditar-automacoes`
- Configurar autonomia dos agentes — `configurar-autonomia-agentes`
- Liberar acesso ao produto — `liberar-acesso-produto`
- Revogar acesso ao produto — `revogar-acesso-produto`
- Priorizar achados existentes do Daybreak — `triar-achados-daybreak`
- Preparar demonstração no sistema existente — `preparar-demonstracao-sistema`
- Configurar OAuth do Google para clientes externos — `configurar-google-oauth`
- Preparar verificação do Google OAuth — `preparar-verificacao-google-oauth`
- Validar acesso OAuth do Google — `validar-google-oauth`
- Cadastrar uma chave no Infisical — `cadastrar-segredo-infisical`
- Configurar DNS e subdomínios na Cloudflare — `configurar-dns-cloudflare`
- Consumir segredos do Infisical em execução — `consumir-segredo-infisical`
- Criar a tela Account unificada — `criar-tela-account`
- Implementar login único entre subdomínios — `implementar-login-unico`
- Manter Worker Cloudflare existente por exceção — `publicar-worker-cloudflare`
- Preparar ou revisar uma VPS Hostinger — `preparar-vps-hostinger`
- Reagendar retry manual de um job — `reagendar-retry-manual`
- Separar beta, homologação e produção — `separar-ambientes-infra`
- Unificar usuários e contas em vários módulos — `unificar-usuarios-contas`

Para delegar, verifique a disponibilidade de `zaip-agent-security-auditor` neste chat e atribua apenas a participação observada. Toda ação externa depende da conexão, da permissão e do mandato do projeto.

Consulte o [roteiro da função](./references/atuacao.md) para critérios, exemplos e passagem do trabalho.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
