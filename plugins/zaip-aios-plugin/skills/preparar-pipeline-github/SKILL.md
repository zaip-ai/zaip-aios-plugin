---
name: preparar-pipeline-github
description: "Revise ou escreva a configuração local de uma entrega por GitHub e GitHub Actions incluindo testes, artefato, ambiente e recuperação."
---

# Preparar entrega com GitHub Actions

Por padrão, planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Consulte `.agents/context/technology/development/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Identifique origem, repositório pretendido, branch e gatilho a partir da configuração fornecida. Confira a identidade esperada por projeto sem copiar credenciais ou chaves. Distinga a identidade de leitura da credencial necessária à publicação. Projete permissões mínimas por trabalho e isole credenciais de publicação de contribuições não confiáveis.

Entregue o fluxo local com build, testes, artefato imutável e destino identificado. Mostre como a etapa de entrega consome os mesmos bytes que passaram pela validação. Considere execuções simultâneas e como recuperar a versão anterior. Diferencie arquivo revisado, teste local, execução remota e publicação. Uma solicitação de preparo deixa o fluxo em rascunho no projeto.

Para o backend na Hostinger, classifique o diff entre infraestrutura e aplicação, incluindo módulos e configurações compartilhadas. Mudança de infraestrutura executa validação e plano Terraform. Proteja o plano salvo, associe-o ao commit e ambiente e aplique o mesmo plano no job de entrega autorizado. Serialize aplicações por estado. Se o plano perder validade, gere e confira outro. Uma falha nessa etapa interrompe a entrega que depende dela.

No job de aplicação, valide o Compose e entregue o digest testado ao projeto e ambiente identificados. Serialize deploys do mesmo projeto. Para mudanças apenas na aplicação, esse job deve executar mesmo quando o job de Terraform for dispensado. Para pedidos de deploy já autorizados, use a conexão de execução disponível, acompanhe o run e a [checagem no destino](../checar-deploy-producao/SKILL.md). Em falha, preserve o diagnóstico e confira a compatibilidade de dados antes de restaurar o digest e a configuração anteriores. Registre run, commit, digest, destino e resultado observado.

Para GHCR, uma VPS e frontends em Pages, use o [workflow, receptor e roteiro de rollback](./references/release-vps.md). Os dois ambientes de GitHub têm chaves e configurações de destino independentes.

Quando o produto e a infraestrutura têm origens distintas, use o [contrato de integração](../integrar-aplicacao-infra-compartilhada/SKILL.md). Vincule o commit do produto à revisão efetiva da configuração e ao hash recebido. Confira a compatibilidade antes da promoção. Se o proxy ou o receptor forem compartilhados, serialize a alteração no próprio destino entre repositórios. Uma trava local de workflow cobre apenas seu repositório. Exercite rejeição em beta, drenagem do worker, troca de rota e recuperação sem republicar os demais produtos.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
