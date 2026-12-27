---
name: registrar-reuniao
description: "Registre uma reunião ou ligação já resumida em Memories com URL de origem, propostas pendentes e tarefas em rascunho."
---

# Registrar uma reunião

Confirme a síntese, fonte autorizada, URL permanente, revisão, dia, participantes essenciais, temas, áreas e entidades. Para localizar transcrição use `processar-reunioes`. Sem fonte ou permissão de escrita, em consulta ou “sem registro”, fique no chat e indique lacunas.

1. No projeto preparado use `python -B .agents/tools/zaip.py guia ata`. Confira `curadoria origem` se ainda não consultada na mesma revisão. Reutilize a ata processada. Mudou a revisão, confira vínculos e compromissos anteriores.
2. Respeite `vetoes`. Em “só ata” omita decisões, tarefas e análise. Para compromissos autorizados, confira agrupamentos com `curadoria planejar`. Em empate confirme ID, área e escopo antes de usar `existing`. Proposta exige confirmação humana do efeito. Tarefa fica em rascunho.
3. Envie JSON curado por stdin a `curadoria reuniao`. Preserve dúvidas no texto. Exclua credenciais, anexos e falas integrais. Após interrupção confira a ficha e repita os mesmos dados para recuperar vínculos.
4. Sem veto de análise, use `realizar-analise` com ID e revisão da ata para pedido direto mesmo de baixa importância ou motivo concreto em fluxo autorizado. Informe `signals` e confira `triage`. Justifique importância baixa, moderada ou alta por risco, consequência, alcance, reversibilidade ou recorrência comprovada. Avalie evidência à parte. Se só a síntese estiver autorizada, sugira a investigação.
5. Devolva IDs, divergências e pendências. Insights, perguntas e aprendizados estruturados exigem análise separada. Não atualize Contexto nem libere execução pela ata.
