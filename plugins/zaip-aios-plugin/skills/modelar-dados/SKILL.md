---
name: modelar-dados
description: "Transforme regras de negócio em um modelo de dados com chaves, relacionamentos, restrições e consultas representativas."
---

# Modelar entidades e relações

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/development/`, `.agents/context/technology/knowledge/architecture/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md), [Arquitetura de software](./references/zaip/arquitetura.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Declare o que cada linha representa, quem é dono do registro e por quanto tempo sua identidade precisa persistir. Diferencie estado atual de evento histórico. Derive cardinalidade, obrigatoriedade e unicidade a partir de exemplos reais do domínio. Verifique o significado de ausência, exclusão e reativação.

Entregue o modelo com chaves e índices justificados pelas consultas. Percorra um exemplo de criação, alteração, duplicidade e consulta entre contas. Quando já existe esquema, indique o impacto sobre dados antigos e consumidores. Uma entidade proposta deve responder a uma regra ou consulta necessária.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
