---
name: desenhar-microsservicos
description: "Avalie limites entre serviços independentes, dependências, contratos, disponibilidade e custo operacional."
---

# Desenhar arquitetura de microsserviços

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

1. Mapeie casos de uso, domínio responsável, dono de escrita, fonte de identidade, volume e requisito de consistência. Identifique módulos extraíveis e o custo de operar outro serviço. Justifique separação por autonomia de entrega, escala ou isolamento. Preserve componentes existentes quando um contrato interno basta.
2. Descreva serviço, API pública, dados próprios, eventos emitidos e consumidos, identidade técnica, SLO e versão suportada. Não escreva no banco de outro módulo. Reserve chamadas síncronas para respostas imediatas. Para propagação use definir-contrato-eventos.
3. Para cada falha documente timeout, orçamento comum de tentativas, idempotência, degradação e compensação. Evite ciclos e cascatas. Centralize a autoridade de identidade com unificar-usuarios-contas e mantenha a autorização no serviço dono.
4. Entregue diagrama, contratos, responsáveis e plano incremental. Teste consumidor antigo, fornecedor indisponível, duplicação, isolamento e reversão. Coordene múltiplas raízes via planejar-jornada-multirrepo.

**Use quando pedirem** “Desenhe a arquitetura de micro serviços dos produtos”. Para uma divisão interna use criar-modulo.
