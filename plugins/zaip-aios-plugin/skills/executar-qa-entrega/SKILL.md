---
name: executar-qa-entrega
description: "Exerça QA funcional e de regressão pelo caminho de uso alterado e registre resultados com evidência."
---

# Executar testes de qualidade da entrega

Em investigações difíceis ou tarefas longas, siga o [guia de esforço máximo e modo persistente sob demanda](../coordenar-trabalho/references/persistencia.md). Marque os casos já executados e repita os que falharam após a correção, incluindo uma regressão próxima. Encerre com o estado de cada critério e a versão conferida.

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/technology/development/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Definição de produto](./references/zaip/produto.md), [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Derive casos diretamente dos critérios e identifique ambiente, versão e entradas sintéticas. Inclua sucesso, falha provável, recuperação e regressão nos consumidores relevantes. Defina o que é esperado antes de executar e isole efeitos externos quando cabível.

Entregue uma matriz de caso, esperado, observado, status e evidência. Para defeitos, descreva passos mínimos e impacto. Diferencie bloqueado, não exercitado e aprovado naquele cenário. Uma revisão pelo mesmo chat não atesta independência de QA.

## Validar a jornada até o efeito de negócio

Escolha uma ação crítica alterada e descreva o estado final esperado em cada sistema. Em ambiente de teste autorizado, acompanhe o mesmo identificador do clique até a confirmação, a gravação no destino e a atribuição da origem. Em formulário integrado ao CRM, teste envio único, duplo clique e nova tentativa após falha. Compare número de leads, origem e confirmação exibida. Registre por cenário o esperado, o observado e a etapa inacessível. Use dados de teste e identifique o ponto exato onde termina a evidência.

Em uma refatoração, repita a mesma jornada na referência e no candidato. Compare resposta, permissões, estado persistido e efeitos emitidos. Se o módulo precisa ser extraível, [teste o isolamento](../validar-isolamento-modulo/SKILL.md) e depois execute a integração com o produto. Registre falhas do simulador separadamente de falhas nos serviços reais.

Para cada critério objetivo, vincule a asserção ao comando ou à execução de CI, à revisão exata e ao resultado observado. Confira se a automação realmente selecionou os testes afetados. Registre quantos passaram, falharam ou foram ignorados e retenha apenas evidências sem segredos ou dados pessoais. Separe as observações manuais dos resultados automatizados.

Se uma verificação obrigatória falhar, ficar bloqueada ou não rodar, deixe o aceite pendente. Se uma repetição passar após falha, registre ambas as tentativas e investigue a instabilidade. Para [testar regressão](../testar-regressao/SKILL.md), identifique o primeiro resultado divergente nas duas versões.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
