---
name: registrar-conhecimento
description: "Registre um fato durável da empresa com fonte verificável e escopo em knowledge. Uma opinião ou uma regra segue outro fluxo."
---

# Registrar conhecimento verificável

1. Identifique a área, o fato, a fonte e revisão, o público, as exceções e quando reavaliar. Consulte a fonte vigente e procure pelo ID e pelo assunto. Se coincidir, retorne o registro existente. Para editar use atualizar-memoria-empresa.
2. Confira a origem por ID. Com o setup ativo, consulte guia policies e use python -B .agents/tools/zaip.py curadoria previa-contexto. Envie JSON por stdin com source, spec (id, kind facts, text, review_at), evidence, authority, durable e verified. Use valores comprovados e restrinja o escopo. Sem evidência mantenha uma proposta e indique o que falta.
3. Só após autorização específica use promover-contexto com a revisão expected, by, reason e authorized. Releia .agents/context/<área>/knowledge/ e a relação com a fonte. Se a revisão mudou, refaça a prévia. Consulta não grava. Nenhum fato cria regra ou tarefa.

**Use quando pedirem** “Registre um conhecimento de vendas”. Para narrar o ocorrido use registrar-conversa.
