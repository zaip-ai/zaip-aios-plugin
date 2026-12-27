---
name: implementar-uploads
description: "Desenhe ou implemente upload, download e descarte de arquivos com limites, autorização por objeto e consistência dos metadados."
---

# Implementar uploads e acesso a arquivos

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/development/`, `.agents/context/operations/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md), [Governança de processos](./references/zaip/governanca.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Defina tipos e tamanhos aceitos, dono do objeto, visibilidade e prazo de retenção conforme o produto. Valide no servidor. Escolha uma chave de armazenamento independente do nome enviado pela pessoa e mantenha metadados vinculados à conta. Se usar links temporários, delimite operação, objeto e duração.

Exercite arquivo válido, rejeitado por limite, envio interrompido e leitura por um ator sem permissão usando arquivos fictícios. Trate o intervalo entre armazenar o conteúdo e salvar o registro. Identifique objetos órfãos e trate a limpeza dentro do escopo antes de remover qualquer dado. Relate o que persistiu após cada cenário.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
