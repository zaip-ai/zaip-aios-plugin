---
name: migrar-banco
description: "Escreva e valide migrações de esquema ou dados com compatibilidade de versões, verificações de integridade e estratégia de recuperação."
---

# Preparar uma migração de banco de dados

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/technology/development/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Leia a última migração aplicada segundo a evidência disponível e os consumidores do esquema. Para mudança incompatível, separe expansão, preenchimento, troca de leitura e remoção posterior. Estime bloqueios e tamanho usando dados fornecidos. Defina como retomar um preenchimento interrompido sem processar linhas duas vezes.

Teste em uma base descartável representativa com linhas antigas, nulos e duplicatas. Compare contagens e invariantes antes e depois e confira a execução com versões de aplicação que coexistirão. Entregue a migração, a verificação e o plano de recuperação. Uma execução local só comprova o estado dessa base.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
