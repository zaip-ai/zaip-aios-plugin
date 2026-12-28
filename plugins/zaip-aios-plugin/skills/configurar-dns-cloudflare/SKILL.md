---
name: configurar-dns-cloudflare
description: "Planeje e confira uma mudança pontual em registros DNS, proxy e associação de subdomínio ao serviço correto."
---

# Configurar DNS e subdomínios na Cloudflare

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

1. Confirme conta, zona autoritativa, host completo, destino, ambiente e dono da configuração. Consulte todas as páginas da busca pelo nome exato. Compare ID, tipo, conteúdo, TTL, proxy, delegações e registros concorrentes. Se Terraform mantém a zona, siga a fonte declarativa.
2. Mapeie serviço e host. Em Pages associe primeiro o domínio no projeto. Se o Worker for a origem, confira Custom Domain antes de criar registros. Para servidor próprio valide a rota e o certificado da origem. Preserve registros de e-mail, verificações e hosts vizinhos. Não substitua um CNAME em conflito sem decisão.
3. Confira se plano Free e cota da zona atendem. Trate custo incerto como pendência. Mostre só o diferencial e a reversão. Antes da escrita autorizada releia o alvo e interrompa se mudou. Reutilize a configuração equivalente. Nunca troque nameservers nem abra a origem como atalho.
4. Confira registro no provedor, resposta autoritativa e recursiva, A e AAAA quando presentes, TLS e destino HTTP esperado. Considere cache e endereços do proxy. Em falha identifique a camada antes de repetir. Preserve o estado anterior para reversão autorizada.

[Gerenciar registros](https://developers.cloudflare.com/dns/manage-dns-records/how-to/create-dns-records/)

**Use quando pedirem** “Configure o CNAME do subdomínio na Cloudflare”. Para uma topologia completa da stack use configurar-dominios-da-stack.
