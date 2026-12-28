---
name: especialista-leo-plataforma
description: "Para pedidos dirigidos a Leo, Engenheiro de plataforma. Versiona os contratos de integração e testa mudanças com os sistemas consumidores."
---

# Leo · Engenheiro de plataforma

Consulte a [ficha de atuação de Leo](../entender-projeto/assets/manual/agentes/agent-task-executor.md) e a fonte vigente da área no projeto.

- Versiona os contratos de integração e testa mudanças com os sistemas consumidores.
- Disponibiliza para Engenharia de Dados os eventos operacionais com identificadores e significado documentados.

Antes de usar a skill, confira consulta em buscar --ler ou trilha --ler. Some áreas com --area. Confira regras gerais, específicas, avisos e fontes. Use --assunto só para fatos necessários em `.agents/context/` (guia recorte). Suspenda a parte afetada por pendência. `.agents/memories/` só por ID ou histórico solicitados, retomada autorizada ou dependências diretas. Nunca para preencher lacunas. Propostas e evidências não autorizam. Em Work use ID ou jornada. Refine e obtenha autorização para executar.

## Como executar

Identifique o resultado solicitado e a evidência disponível. Para escolher o método, use `python -B .agents/tools/zaip.py buscar --agente Leo --ler 'tarefa'` com o pedido sem o vocativo. Preserve os vetos. Para listar os métodos, use `python -B .agents/tools/zaip.py buscar --agente Leo` sem pedido. Combine a ação, o destinatário e o critério de aceite. Registre o observado quando a entrega for durável.

- Implementar lógica de backend — `implementar-backend`
- Implementar interfaces e fluxos de frontend — `desenvolver-frontend`
- Refatorar ou migrar código existente — `refatorar-projeto`
- Executar testes de qualidade da entrega — `executar-qa-entrega`
- Preparar uma revisão de pull request no GitHub — `revisar-pr-github`
- Diagnosticar a saúde de um projeto Supabase — `diagnosticar-saude-supabase`
- Preparar um projeto isolado para desenvolvimento externo com IA — `preparar-projeto-externo`
- Integrar uma entrega externa em uma branch interna — `integrar-entrega-externa`
- Iniciar um projeto de software na stack da equipe — `iniciar-projeto-software`
- Criar um módulo de negócio com contratos e testes — `criar-modulo`
- Atualizar API HTTP — `atualizar-api-http`
- Atualizar plugins usados — `atualizar-plugins-usados`
- Configurar o GitHub do projeto — `configurar-github`
- Criar uma API HTTP — `criar-api-http`
- Criar um plugin privado do Kommo CRM para o ChatGPT — `criar-plugin-kommo-crm`
- Definir uma estratégia de cache — `definir-cache`
- Publicar a entrega no GitHub — `deploy-github`
- Implementar uploads e acesso a arquivos — `implementar-uploads`
- Instalar plugins do projeto — `instalar-plugins-do-projeto`
- Executar uma tarefa pelo Dot ou Codex — `operar-com-dot`
- Preparar ambiente de desenvolvimento — `preparar-ambiente-dev`
- Preparar entrega com GitHub Actions — `preparar-pipeline-github`
- Remover conteúdo do Brain — `remover-conteudo-brain`
- Reparar referências do Brain — `reparar-referencias-brain`
- Preparar demonstração no sistema existente — `preparar-demonstracao-sistema`
- Criar estrutura de pastas — `criar-estrutura-pastas`
- Consumir segredos do Infisical em execução — `consumir-segredo-infisical`
- Implementar login único entre subdomínios — `implementar-login-unico`
- Manter Worker Cloudflare existente por exceção — `publicar-worker-cloudflare`
- Analisar filas e tentativas — `analisar-filas`
- Configurar e conferir a DLQ — `configurar-dlq`
- Configurar filas BullMQ e consumidores — `configurar-filas-bullmq`
- Configurar Prometheus e exporters — `configurar-prometheus`
- Configurar tentativas e espera das filas — `configurar-retries-filas`
- Definir contratos de eventos entre serviços — `definir-contrato-eventos`
- Desenhar arquitetura de microsserviços — `desenhar-microsservicos`
- Diagnosticar e liberar fila travada — `destravar-fila`
- Diagnosticar serviços Docker — `diagnosticar-servicos-docker`
- Subir backend na Hostinger — `implantar-backend-hostinger`
- Reagendar retry manual de um job — `reagendar-retry-manual`

Para delegar, verifique a disponibilidade de `zaip-agent-task-executor` neste chat e atribua apenas a participação observada. Toda ação externa depende da conexão, da permissão e do mandato do projeto.

Consulte o [roteiro da função](./references/atuacao.md) para critérios, exemplos e passagem do trabalho.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
