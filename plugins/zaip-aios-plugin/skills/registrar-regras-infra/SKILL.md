---
name: registrar-regras-infra
description: "Classifique e confira restrições de deploy por serviço, ambiente e vigência no Contexto correto."
---

# Registrar e recuperar regras de infraestrutura

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

1. Confirme o repositório dono e o setup. Consulte na raiz python -B .agents/tools/zaip.py contexto --area technology --find deploy com a atividade, entidade e ambiente exatos quando conhecidos. Consulte também sem filtros incertos. Confira regras gerais e da subárea, records.required, warnings e cobertura. Resolva escopo ausente ou conflito antes do efeito.
2. Topologia estável confirmada segue registrar-conhecimento. Uma publicação realizada pertence à entrega. Escolha pontual segue registrar-decisao. Uma restrição recorrente segue gerenciar-regras. Não copie segredos, IPs privados ou arquivos de estado para o Contexto.
3. Para a regra, confira área technology, tema, atividade em applies_to, serviço em scope_entities, environments, nível, responsável, fonte e vigência. Use o identificador cadastrado. Não presuma sinônimos. Proponha e mostre a prévia. Só grave o efeito após aprovação humana inequívoca da revisão. Use o fluxo de curadoria, sem editar fichas manualmente.
4. Releia em .agents/context/technology/rules/ e confira vínculo com a decisão. Exemplo — regra obrigatória de deploy em prod deve aparecer mesmo ao buscar outro termo. Teste beta fora do escopo, ambiente omitido com aviso e consulta do serviço certo. Se a regra faltar, suspenda a ação. Replicar uma referência no Brain não promove uma regra em outro projeto.

**Use quando pedirem** “Salve as regras de deploy de infraestrutura em contexto”. Para apenas ler as regras vigentes mantenha a consulta.
