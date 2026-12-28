---
name: configurar-supabase-por-ambiente
description: "Conecte o backend e o frontend de uma VPS a Supabase Auth e banco separados em beta e produção e teste o isolamento entre contas."
---

# Configurar Supabase por ambiente

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Escolha duas referências Supabase existentes. Podem ser projetos independentes ou branches que ofereçam Auth e banco próprios. Use o domínio da [configuração de borda](../configurar-dominios-da-stack/SKILL.md), o project ref de cada ambiente e nomes de chaves no cofre. Forneça apenas as referências no arquivo de configuração. Consulte o [exemplo](assets/config.example.json).

Execute `python scripts/render.py infra.config.json` para conferir origens e referências. Acrescente uma pasta vazia ao comando para gerar os arquivos desta etapa. O gerador completo chama a mesma função `render(config)`. Os templates trazem o ajuste pontual de redirects Auth, um cliente PKCE, a migração SQL com RLS e o mapa de chaves da aplicação.

Siga o [roteiro de configuração e aceite](assets/OPERACAO.md). Valide em beta a recuperação no mesmo navegador, a origem do callback, uma sessão de cada conta, a recusa de escrita pelo leitor e a recusa de credenciais do outro ambiente. Depois repita na produção com identidades próprias. O plano local não provisiona banco, não envia email de recuperação e não atribui membros reais às contas.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
