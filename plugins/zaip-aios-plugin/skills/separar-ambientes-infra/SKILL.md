---
name: separar-ambientes-infra
description: "Revise isolamento e promoção em ambientes distintos sem presumir que beta e homologação são equivalentes."
---

# Separar beta, homologação e produção

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

1. Identifique os nomes canônicos por projeto. Monte uma linha por ambiente com conta, autoridade de deploy, revisão, domínio, callbacks, banco, Redis, ledger, filas, cofre, storage, runners, alertas e efeitos externos. Identifique compartilhamentos intencionais e isolamento efetivo. Não deduza destino pela branch.
2. Leia regras de infraestrutura por área, atividade e ambiente antes da mudança. Em dúvida consulte também sem filtro de ambiente e confira avisos. Nunca use uma credencial de produção como fallback. Diferencie ambiente parado de falha e reserva de réplica ativa.
3. Preserve clientes OAuth, cookies, segredos, redes e prefixos separados. Use dados sintéticos e destinos de teste sem envio ou cobrança real. Teste negativamente que beta não acessa produção e vice-versa. Uma única VPS ainda exige isolamento.
4. Promova o mesmo artefato verificado com configuração própria por destino. Reconfira aprovação, migrações compatíveis, janela, backup e rollback por ambiente. A homologação não libera produção. Registre o resultado na raiz responsável.

**Use quando pedirem** “Separe homologação de produção na Hostinger”. Para decidir e salvar a regra use registrar-regras-infra.
