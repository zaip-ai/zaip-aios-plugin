---
name: refatorar-projeto
description: "Refatore código existente, reorganize pastas ou migre uma landing page por etapas, preservando contratos, consumidores e comportamento."
---

# Refatorar ou migrar código existente

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/architecture/`, `.agents/context/technology/knowledge/development/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Arquitetura de software](./references/zaip/arquitetura.md), [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Inventarie os pontos de entrada e consumidores, arquivos estáticos, rotas, formulários, parâmetros de campanha e eventos relevantes. Capture um comportamento observável antes de alterar. Marque o que será preservado, adaptado ou retirado com base no pedido. No caso de uma LP, anote também redirecionamentos, metadados e destino após o envio.

Migre por fatias que possam ser exercitadas pelo caminho normal. Reavalie a jornada nas duas versões, inclusive em erro, e compare o resultado com a linha de base. Evite apagar a origem enquanto ela ainda tiver consumidores. Se faltar evidência de equivalência, preserve a implementação anterior e indique o teste pendente.

## Migrar sem interromper os consumidores

1. Antes de mudar a árvore, confira o perfil adotado, manifesto, lockfile e topologia. Distinga simplificação interna, mudança de stack e separação de módulo. Uma refatoração de código não autoriza trocar tecnologias ou reunir repositórios.
2. [Mapeie dependências](../mapear-dependencias-codigo/SKILL.md). Para cada fatia registre origem → destino, contrato público, consumidores, responsável pelo dado, teste e reversão. Inclua aliases, exports, imports dinâmicos, arquivos estáticos, build, CI e implantação. Preserve alterações concorrentes.
3. Cubra o comportamento atual com testes de caracterização de sucesso, erro, autorização e efeitos colaterais. Para um contrato em uso, mantenha uma ponte e teste o consumidor anterior e o novo. Migre um de cada vez. Evite gravações duplicadas.
4. Por exemplo, extraia de `src/controllers/frete.ts` o cálculo de preço para `modules/frete/domain`. Preserve a assinatura e a resposta da rota. Compare arredondamento e falha do serviço de tarifas. Se divergirem, reconecte a implementação anterior e confira os dados. Só remova o caminho antigo com evidência de migração de todos os consumidores.

Para separar uma capacidade inteira, siga [modularizar funcionalidade](../modularizar-funcionalidade/SKILL.md). Confira as fronteiras `apps → modules → packages`, as exceções de legado, os tipos, o build e os testes após cada etapa. Preserve Core e serviços estratégicos isolados. Informe diferenças e o plano de retorno mesmo quando os testes passarem.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.

## Acervo 6.2

Para migrar o acervo e os visualizadores do ZAIP-AIOS, selecione migrar-estrutura-zaip-aios. Use este roteiro para refatoração do código do projeto.
