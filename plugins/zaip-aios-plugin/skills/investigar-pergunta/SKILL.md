---
name: investigar-pergunta
description: "Responda uma pergunta registrada na análise com evidência, mantendo abertas lacunas relevantes."
---

# Investigar pergunta de uma análise

Para kind questions, parta de open. Delimite a dúvida e verifique fontes independentes. Passe a investigating enquanto existirem lacunas. Use answered só com resposta verificável e fonte. Arquive como archived com motivo quando a questão perder relevância.
Use python -B .agents/tools/zaip.py curadoria revisar-resultado com JSON por stdin. Leia primeiro com kind, id e analysis_id verificado. Confira a revisão da origem e as evidências. Em consulta apenas relate o achado.
Para gravar, inclua expected com a revisão lida, state, by, reason com a resposta ou justificativa, evidence como lista de fontes e authorized true após autorização. Reabra a investigação antes de trocar uma conclusão. Releia o histórico. Não crie decisão, regra ou tarefa.

**Use quando pedirem** “Responda a pergunta da análise com evidências”. Para abrir uma pergunta nova, use realizar-analise.
