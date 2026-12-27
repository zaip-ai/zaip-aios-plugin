---
name: registrar-conversa
description: "Registre uma síntese autorizada de conversa com identidade real, origem, data e retomada em Memórias."
---

# Registrar conversa

1. Verifique o projeto, o ID do chat, o trecho autorizado e a data. Consulte só o registro correspondente. Se for apenas leitura, responda no chat. Preserve sigilo e texto histórico. Se a origem não puder ser confirmada, não grave.
2. Com o projeto preparado use python -B .agents/tools/zaip.py conversation --iniciar uma vez no chat real. Confira o arquivo e o ID retornados em .agents/memories/conversations/. Se a síntese já estiver registrada, retorne esse ID.
3. Use conversation com o mesmo ID e a revisão vigente para a atualização autorizada via JSON por stdin. Informe area, assunto, resumo, retomada e apenas os vínculos comprovados em tasks, decisoes e entregaveis. Confira o registro pelo ID. Não guarde a transcrição bruta ou campos paralelos de aprendizado, pergunta ou insight. Para investigar uma questão, siga realizar-analise.

**Use quando pedirem** “Crie uma memória de conversa”. Para uma reunião use registrar-reuniao. Para um fato durável use registrar-conhecimento.
