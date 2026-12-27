---
name: separar-comandos-consultas
description: "Aplique o contrato CQRS do ZAIP entre comandos e consultas e defina a consistência esperada."
---

# Separar comandos e consultas com CQRS

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/architecture/`, `.agents/context/technology/knowledge/development/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Arquitetura de software](./references/zaip/arquitetura.md), [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Selecione o fluxo real que recebe um comando ou uma consulta. Nomeie o comando, a regra que ele protege, a decisão de persistência e a consulta que o consumidor precisa fazer. Se uma separação lógica no mesmo processo resolve, documente-a antes de introduzir filas ou bancos distintos.

Para projeções assíncronas, defina identificador e ordem de eventos por entidade, repetição, reconstrução e leitura logo após escrever. Teste projeção atrasada, evento duplicado e versão que chega fora de ordem. Entregue o contrato entre escrita e leitura e como identificar atraso aceitável ou perda.

No perfil ZAIP, a fronteira lógica é invariante, inclusive com armazenamento compartilhado. Consultas não modificam dados, não publicam eventos e não importam portas de escrita. Separe infraestrutura física somente quando o caso justificar.

Aplique essa separação no módulo dono dos dados. Confira imports diretos, aliases e reexportações. Uma consulta de saldo acessa a porta de leitura sem disparar movimentações. Um comando de débito verifica conta, autorização e repetição. Teste que consultar duas vezes mantém o estado e não publica eventos, inclusive em erro.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
