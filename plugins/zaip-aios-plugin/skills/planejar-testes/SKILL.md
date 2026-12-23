---
name: planejar-testes
description: "Elabore uma estratégia de testes, fixtures fictícias e verificações de regressão para uma mudança ou jornada específica."
---

# Planejar testes e dados de teste

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/technology/development/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md), [Definição de produto](./references/zaip/produto.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Vincule cada risco de produto ao menor nível que consegue detectá-lo. Use teste de unidade para regras, integração para contratos e um caminho de ponta a ponta quando fronteiras forem parte do risco. Cubra sucesso, falha e, se pertinente, repetição, concorrência e dados antigos. Dê a cada fixture uma razão para existir.

Produza casos em termos de estado inicial, ação e resultado observável. Gere dados fictícios determinísticos com chaves e relações coerentes. Conte quais testes foram executados, quais só foram desenhados e quais dependências foram substituídas. Ao corrigir uma regressão, verifique se o teste falharia antes da correção e passa no comportamento solicitado.

Em uma migração modular, use os mesmos dados sintéticos antes e depois da mudança. Planeje a regra junto do código, os contratos com consumidores antigos e novos, a execução com simuladores e a jornada de frontend a backend em `tests/e2e`. Inclua ao menos uma falha que revele dependência oculta e a verificação do retorno ao comportamento anterior.

Classifique a criticidade pelo impacto da falha, probabilidade, alcance e dificuldade de reversão. Diferencie os cenários obrigatórios para aceitar a mudança daqueles que podem ser acompanhados depois. Para cada risco crítico, identifique o teste que o detecta, o limite de aceitação acordado, a evidência esperada e o que impede o avanço.

Em uma alteração de texto, verifique a apresentação e a ação vinculada. Em cobrança, inclua repetição do evento e [conciliação do consumo por funcionalidade](../validar-consumo-cobranca/SKILL.md). Para mudanças em modelos ou prompts, [avalie a qualidade da IA](../avaliar-qualidade-ia/SKILL.md) sobre casos de referência. Planejar testes não autoriza publicar, gastar créditos ou usar contas reais.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
