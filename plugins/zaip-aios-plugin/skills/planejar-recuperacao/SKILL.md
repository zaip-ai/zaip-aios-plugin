---
name: planejar-recuperacao
description: "Crie ou revise um plano de recuperação de aplicação, banco e arquivos com objetivo de perda de dados e prazo de retorno."
---

# Planejar backup e recuperação

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/operations/`, `.agents/context/technology/knowledge/architecture/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Operações e passagem de trabalho](./references/zaip/operacoes.md), [Arquitetura de software](./references/zaip/arquitetura.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Identifique o serviço crítico, dependências e quem pode restaurar. Registre a perda de dados aceitável e o tempo de retorno se a equipe os tiver definido. Relacione cada componente à sua cópia, versão, credencial de recuperação e ordem de restauração, sem registrar segredos. A existência de arquivo de backup só comprova que ele existe.

Descreva uma restauração em destino isolado e os critérios que atestam integridade e funcionalidade. Verifique uma jornada de negócio além da contagem de arquivos. Inclua o ponto de decisão antes de trocar tráfego ou promover a cópia. Entregue último teste conhecido, resultado e lacunas que impedem afirmar recuperação.

Use o [ensaio de restauração](../ensaiar-restauracao-da-stack/SKILL.md) para vincular objetivo, arquivo e serviços verificados. Registre as dependências da estação, a recuperação do cofre e o tempo de reposição de host separadamente do tempo gasto para iniciar os clones.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
