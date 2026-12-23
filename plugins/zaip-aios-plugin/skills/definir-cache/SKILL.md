---
name: definir-cache
description: "Projete chaves, validade e invalidação de cache a partir do custo de leitura, atualização dos dados e isolamento entre usuários."
---

# Definir uma estratégia de cache

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/technology/architecture/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Arquitetura de software](./references/zaip/arquitetura.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Identifique a fonte de verdade, os consumidores e a idade máxima aceitável. Defina chave com todos os elementos que mudam a resposta, incluindo conta, versão e filtros pertinentes. Escolha expiração e invalidação associadas a uma operação concreta de escrita. Evite guardar conteúdo privado em cache compartilhado sem isolamento.

Exercite leitura fria, leitura repetida, atualização e cache indisponível. Verifique o custo de reconstruir um item concorrido quando expira. Compare taxa de acerto, latência e frescor com a linha de base. Entregue a política e as condições em que retornar dado antigo é aceitável.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
