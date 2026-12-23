---
name: consultar-documentacao-tecnica
description: "Responda a uma dúvida de implementação com a especificação, manual ou documentação oficial compatível com a versão usada, inclusive para APIs da OpenAI."
---

# Consultar documentação técnica

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/operations/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Operações e passagem de trabalho](./references/zaip/operacoes.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Formule a pergunta em termos de operação, versão do SDK, runtime e resultado esperado. Localize primeiro o manifesto, as definições instaladas e o trecho do manual fornecido. Se precisar de informação atual e houver acesso, consulte a documentação primária do produto, transmitindo apenas termos públicos da pesquisa.

Compare a assinatura e o comportamento do exemplo com o código do projeto. Quando houver divergência, identifique as versões de cada lado e a menor verificação local que as distingue. Entregue o trecho aplicável, a referência e quais afirmações foram verificadas na prática. Evite atribuir à conta uma capacidade que só aparece no manual.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
