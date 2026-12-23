---
name: investigar-problema
description: "Investigue a causa de erro, defeito, interrupção ou regressão quando algo parou de funcionar. Reproduza o sintoma e distinga as hipóteses com evidência antes de decidir sobre um chamado."
---

# Investigar um problema

Em investigações difíceis ou tarefas longas, siga o [guia de esforço máximo e modo persistente sob demanda](../coordenar-trabalho/references/persistencia.md). Registre a reprodução inicial e confronte hipóteses com testes discriminantes. Pare quando a causa explicar o sintoma e o controle confirmar a diferença, ou ao esgotar o limite.

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/technology/development/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Descreva o sintoma com o resultado esperado, o observado e as condições em que ocorreu. Identifique a última etapa comprovada e a primeira sem evidência. Para cada hipótese plausível, diga qual observação a favorece e qual a enfraquece. Priorize o experimento de menor impacto que separe duas hipóteses, usando dados fictícios quando bastarem. Não repita uma operação real se a repetição puder duplicar registros ou enviar mensagens.

**Exemplo de formulário.** Uma pessoa viu “Recebemos seu pedido”, mas a equipe não encontrou a solicitação. A mensagem comprova o que a tela exibiu. Verifique onde o código decide exibi-la. Depois procure o registro persistido com o identificador da tentativa. Se o registro existir, examine o recibo ou a consulta no destino que comprovaria a entrega. Uma resposta HTTP de aceite pode apenas confirmar o recebimento na fila. Sem acesso ao destino, deixe a entrega em aberto. Registre horários e identificadores mínimos, preservando os dados pessoais.

Relate sintoma, hipótese, experimento e resultado observado. Se só pôde ler o código, indique a explicação provável e como testá-la. Se a pessoa pediu correção, faça a mudança no escopo e repita a verificação pelo caminho afetado. Só declare reparado o comportamento exercitado com resultado observado. Respeite o idioma e o formato pedidos.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
