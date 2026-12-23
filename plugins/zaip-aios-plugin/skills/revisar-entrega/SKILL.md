---
name: revisar-entrega
description: "Faça code review do código local ou revise uma entrega comparando o pedido com um diff, duas versões ou um artefato. Localize riscos e informe a cobertura verificada."
---

# Revisar uma entrega

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/technology/development/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md), [Definição de produto](./references/zaip/produto.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Recupere o pedido e os critérios de aceite. Leia o diff com o contexto ao redor das mudanças ou compare a versão anterior e a entregue. Se só houver uma versão, avalie o material disponível contra o pedido e indique a limitação ao atribuir regressões. A revisão é de leitura por padrão. Uma correção exige que a pessoa também a peça.

Siga o caminho de uso afetado, incluindo uma entrada válida, uma falha provável e o efeito nos consumidores da mudança. Para cada achado, informe o arquivo e a linha, seção ou célula, a condição em que aparece, o efeito para a pessoa e o trecho ou teste que sustenta a conclusão. Priorize por impacto e possibilidade de ocorrência. Só mencione preferências de estilo quando forem um requisito da entrega.

Informe separadamente os testes **lidos**, os **executados** com seu resultado e os cenários **sem cobertura observada**. Se o escopo permitir executar uma verificação local, registre o cenário e o que de fato ocorreu. A presença de uma asserção ou o relato de outra pessoa não comprova a execução nesta revisão.

Apresente primeiro os achados que precisam de decisão. Se a revisão não revelar problema concreto, informe o alcance da inspeção e a lacuna relevante que restar. Use o idioma e o formato solicitados.

Em código modular, compare o diff com o perfil local e os contratos públicos. Confira importações privadas, ciclos, consultas com escrita, acesso a dados de outro módulo e mudanças nos caminhos de build e CI. Exija evidência de compatibilidade do consumidor e reversão do legado afetado. Para avaliar a árvore inteira, use [auditar arquitetura](../auditar-arquitetura-projeto/SKILL.md). Para material de terceiros, siga a [revisão isolada](../revisar-entrega-externa/SKILL.md).

Em revisão de código (code review), identifique a revisão de referência e a candidata. Forme um parecer próprio a partir do diff e dos critérios antes de confrontá-lo com o relato do autor. Se a mesma pessoa ou o mesmo agente implementou e revisou, declare a autorrevisão. Só atribua revisão independente a quem examinou essa versão e devolveu evidências.

Se uma interface mudou, [valide a compatibilidade dos contratos entre módulos](../validar-contratos-modulos/SKILL.md) com os consumidores ainda ativos. Para distinguir defeito anterior de regressão, [compare as versões no mesmo cenário](../testar-regressao/SKILL.md). Registre qual comportamento mudou e o caso mínimo para repetir a verificação após a correção.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
