---
name: publicar-worker-cloudflare
description: "Manutenção excepcional de um Worker Cloudflare já existente. Para backend novo ou migração use implantar-backend-hostinger."
---

# Manter Worker Cloudflare existente por exceção

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita. Use esta skill somente para um Worker existente com exceção aprovada para esse serviço e ambiente. Sem exceção, preserve o recurso, explique o desvio e proponha migração para implantar-backend-hostinger. Um pedido de diagnóstico segue conferir-rota-worker-cloudflare.

1. Identifique conta, script, ambiente, fonte Git ou Wrangler, versão ativa e bindings por nome. Confira DNS e padrões sobrepostos. Para só descobrir qual script responde, use conferir-rota-worker-cloudflare.
2. Use Custom Domain quando o Worker for a origem. Para interceptar um caminho de uma origem existente, valide a rota no host com proxy e seu padrão específico. Confira exceções, caminhos irmãos, exposição por workers.dev e risco de encaminhar ao próprio Worker.
3. Confira o plano de Workers separadamente da zona. Compare requisições, CPU, subrequisições e limites atuais de cada binding com a carga prevista e o uso acumulado. Free é requisito. Sem margem comprovada, apresente opções locais, sem habilitar cobrança.
4. Com a versão fixada do Wrangler, teste localmente e inspecione o build em dry run, sem recursos remotos. Use segredos do ambiente pelo canal privado. Só publique com autorização para a conta e ambiente conferidos. Alterar DNS ou rota compartilhada exige cobertura explícita.
5. Valide versão ativa, URL alvo, caminho vizinho, erros e consumo. Registre versão e rotas anteriores. Reverter código pode exigir restauração separada de rotas, bindings e dados.

[Rotas](https://developers.cloudflare.com/workers/configuration/routing/) · [Limites](https://developers.cloudflare.com/workers/platform/limits/)

**Use quando pedirem** “Atualize um Worker na Cloudflare Free”. Para um site estático use publicar-cloudflare-pages.
