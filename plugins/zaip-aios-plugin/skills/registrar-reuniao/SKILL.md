---
name: registrar-reuniao
description: "Registre uma reunião ou ligação já resumida em Memories com URL de origem, propostas pendentes e tarefas em rascunho."
---

# Registrar uma reunião

No projeto preparado, consulte `python -B .agents/tools/zaip.py guia reunioes` na raiz. Use o mesmo lançador para os comandos abaixo. Respeite o escopo do pedido, os vetos e a privacidade. Sem autorização de escrita, apresente a prévia no chat.

Confirme fonte autorizada, URL permanente, revisão, dia, participantes essenciais, assuntos, áreas e entidades. Sem fonte disponível, mantenha o resumo no chat e indique o dado que falta. Para buscar uma transcrição, use `processar-reunioes`.

Consulte `curadoria origem`. Se já processada, informe o ID e encerre sem repetir a gravação. Para mudanças, confira os compromissos anteriores. Use `curadoria planejar` para identificar agrupamentos existentes. Em ações e decisões duplicadas, referencie `existing` somente após conferir o ID e o objetivo.

Prepare o objeto de `curadoria reuniao` conforme o guia e envie pela entrada padrão quando autorizado. Use apenas síntese, metadados necessários e referências. Retire anexos, credenciais e falas integrais. Se uma operação for interrompida, releia a ficha e repita os mesmos dados para recuperar as ligações.

Devolva IDs, divergências e pendências de revisão. A pessoa confirma o efeito da decisão e refina a tarefa em etapas próprias. Não grave fatos ou políticas em Context nem libere execução por causa da ata.
