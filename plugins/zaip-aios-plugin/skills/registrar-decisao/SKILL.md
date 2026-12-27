---
name: registrar-decisao
description: "Registre uma escolha pontual ou proposta por área. Mantenha aprovação, vigência, mudança de regras e execução separadas."
---

# Registrar decisão ou proposta

1. Em consulta ou sem autorização de registro, fique na leitura. Busque pelo ID e pela origem em `.agents/decisions/<área>/`. Se já tiver ID, leia a ficha e só os vínculos pertinentes. Confira quem decidiu, quando, a evidência e o alcance. Se já existir, compare a revisão e preserve o histórico. Se houver dúvida, mantenha pendente.
2. Para proposta autorizada no projeto preparado, execute python -B .agents/tools/zaip.py curadoria propor com JSON por stdin. Inclua key, title, text, area e author. Para substituir use supersedes com os IDs anteriores. Avalie consequência, alcance e reversibilidade. Na dúvida use moderate e explique em impact_reason. Vincule tarefas comprovadas via work_refs.
3. Use curadoria previa e confira revisão, vigência e efeito. Sem mudança de contexto mantenha só a ficha. Após confirmação humana competente, use curadoria decidir com a mesma revisão expected, by, reason e authorized. Registre recusas e preserve a versão anterior. Confira curadoria relacoes pelo key.
4. Uma decisão não aprova regra recorrente nem autoriza executar tarefa. Para regras siga [gerenciar regras](../gerenciar-regras/SKILL.md) e confira a prévia específica da área.

**Use quando pedirem** “Registre nossa decisão de arquitetura”. Para discutir alternativas, use apoiar-decisao.
