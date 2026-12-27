---
name: registrar-reuniao
description: "Registre uma reunião ou ligação já resumida em Memories com URL de origem, propostas pendentes e tarefas em rascunho."
---

# Registrar uma reunião

No projeto preparado, consulte `python -B .agents/tools/zaip.py guia reunioes` na raiz. Use o mesmo lançador para os comandos abaixo. Respeite o escopo do pedido, os vetos e a privacidade. Sem autorização de escrita, apresente a prévia no chat.

Confirme fonte autorizada, URL permanente, revisão, dia, participantes essenciais, assuntos, áreas e entidades. Sem fonte disponível, mantenha o resumo no chat e indique o dado que falta. Para buscar uma transcrição, use `processar-reunioes`.

Consulte `curadoria origem`. Se já processada, reutilize o ID e a revisão para retomar uma análise ou investigar uma questão nova sem repetir a ata. Para mudanças, confira os compromissos anteriores. Use `curadoria planejar` para identificar agrupamentos existentes. Em ações e decisões duplicadas, referencie `existing` somente após conferir o ID e o objetivo.

Prepare o objeto de `curadoria reuniao` conforme o guia e envie pela entrada padrão quando autorizado. Use apenas síntese, metadados necessários e referências. Retire anexos, credenciais e falas integrais. Se uma operação for interrompida, releia a ficha e repita os mesmos dados para recuperar as ligações.

Respeite os vetos em `vetoes`. Em “só ata”, omita propostas, tarefas e análise. Em “sem análise”, dispense a investigação. Em consulta ou “sem registro”, não grave nada. Preserve dúvidas no texto da ata. Insights, perguntas e aprendizados estruturados exigem uma análise separada.

Com pedido direto, aplique `realizar-analise` mesmo com importância baixa. Em fluxo autorizado, faça o mesmo sem nova ordem quando houver motivo concreto. Informe os indícios em `signals` e confira `triage`. Explique a importância baixa, moderada ou alta pela consequência, alcance, reversibilidade, risco ou recorrência comprovada. Confirme a qualidade da evidência separadamente. Use `guia analises` para vincular a análise à revisão vigente.

Devolva IDs, divergências e pendências de revisão. A pessoa confirma o efeito da decisão e refina a tarefa em etapas próprias. Não grave fatos ou políticas em Context nem libere execução por causa da ata.
