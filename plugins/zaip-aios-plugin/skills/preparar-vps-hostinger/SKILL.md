---
name: preparar-vps-hostinger
description: "Identifique uma VPS contratada ou planeje uma nova com capacidade, acesso de recuperação e limites de custo."
---

# Preparar ou revisar uma VPS Hostinger

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

1. No inventário e no hPanel autorizado confirme conta, ID, região, função, ambiente, sistema, IPs e situação. Diferencie nó existente, reserva e compra nova. Não duplique máquina nem reinstale sistema. Se a compra for solicitada, compare SKU, vigência, renovação, backups e custo total com o teto autorizado. Sem autorização financeira, pare na proposta.
2. Confira CPU, RAM, disco, inodes, I/O e margem para picos e rollback. Identifique vizinhos, volumes e portas já ocupadas. Verifique cópia recuperável, idade e ensaio de restauração, janela e responsável. Snapshot da VPS sozinho não demonstra consistência do banco.
3. Confira acesso administrativo por chave, console de recuperação, firewall do provedor e do host, horário, atualizações e rotas IPv4/IPv6. Preserve uma sessão de recuperação e teste nova conexão autorizada antes de qualquer restrição. Não exponha Redis, PostgreSQL ou Docker.
4. Entregue prontidão, bloqueios e próximos passos. Para uma ou duas máquinas use instalar-stack-1-vps ou instalar-stack-2-vps. Para serviço adicional use implantar-backend-hostinger. Reinício, resize e troca de IP precisam de autorização de impacto.

[Painel da VPS](https://www.hostinger.com/support/5726606-how-to-use-the-vps-dashboard-in-hostinger/)

**Use quando pedirem** “Confira a VPS Hostinger antes da instalação”. Para avaliar uma stack já instalada use checkup-infra.
