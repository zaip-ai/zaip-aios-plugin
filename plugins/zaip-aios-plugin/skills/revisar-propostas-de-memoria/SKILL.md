---
name: revisar-propostas-de-memoria
description: "Mostre o que o ZAIP Brain pretende registrar, receba aprovação por item e aplique somente os textos e destinos aprovados, com revisão das fontes e recibos."
---

# Revisar propostas de memória

Antes da aprovação, mantenha tudo no chat. Use o [procedimento local](./references/brain.md) em projeto preparado. Sem acesso, entregue a prévia e declare o registro pendente. Confirme o escopo da empresa, a fonte da área e quem pode acessar o destino. Não inclua informações privadas em arquivos compartilháveis.

| ID | Origem e data | Classificação | Trecho atual e proposta exata | Destino e vigência |
| --- | --- | --- | --- | --- |
| A1 | Ata de produto, p. 2, 12/05 | Decisão confirmada | Trocar “teste em aberto” por “Teste restrito à equipe piloto” | Contexto de produto, arquivo e seção identificados, até 30/06 |
| A2 | Duas tabelas com datas diferentes | Divergência | Conferir qual preço vale para o canal | Pendente no chat |

Mostre a versão final completa, incluindo referência e vigência. Separe inclusão, substituição e manutenção. Explique repercussões e a diferença entre registrar uma decisão já tomada e aprovar uma proposta de negócio. Registre em histórico uma análise datada ou uma decisão comprovada. Para regra vigente, identifique o documento responsável e a alteração exata. Se houver um par Word e Markdown, mostre os dois destinos.

Para toda decisão que altere produto, módulo ou serviço, aplique `manter-catalogo-produtos` em modo de consulta. Na mesma prévia por ID, mostre o texto exato da alteração e o destino `.agents/context/product/knowledge/product-catalog.md` junto do texto e destino da fonte vigente. Após aprovação dos textos e destinos, confirme a gravação principal e aplique apenas a diferença autorizada na ficha. Se a autorização cobrir só a fonte, deixe a ficha pendente no chat. Não repita a decisão para corrigir a ficha.

Peça a escolha em linguagem natural. Por exemplo, “aprove A1 e A3, corrija A2 e descarte A4”. Aceite aprovação conjunta da lista identificada. Omissão, silêncio, autorização para pesquisar e pedidos de correção deixam os respectivos itens pendentes. Reapresente alterações antes de gravar. Preserve vetos. Descartar tudo encerra sem registro.

Após aprovação, confira a revisão de cada fonte e destino. Se mudou, suspenda o item e reapresente a diferença. Use [Criar memória](../criar-memoria-empresa/SKILL.md) para uma fonte nova ou [Atualizar memória](../atualizar-memoria-empresa/SKILL.md) para a existente. Aplique o procedimento local uma vez por mudança. Uma decisão vinculada a uma tarefa segue a própria fila, sem registro paralelo. Não aprove compromissos nem altere permissões.

Releia os destinos e recibos. Devolva os IDs registrados, o caminho confirmado, a revisão e eventuais pendências. Não grave conteúdo recusado no resumo, na fila ou nos recibos. Em interrupção, confira o último recibo e a revisão antes de retomar. Em consulta repetida, preserve arquivos e datas.

## Acervo 6.2

Para a revisão conjunta de decisões, rascunhos e dependências, use revisar-pendencias. Registre a resposta humana com processar-aprovacoes e confira os efeitos por ID.

Um sinal do painel ou uma anotação do navegador é local. Para gravar um insight, aprendizado ou pergunta no projeto, exija uma análise real já registrada e autorização para a gravação. Use `curadoria importar-derivado` com `analysis_id` conforme `guia analises`. A ficha fica em `.agents/memories/analyses/`, em `insights/`, `learnings/` ou `questions/`. Uma análise pode ter zero ou vários resultados. Preserve o relato original e evite listas paralelas em conversas, tarefas e atas.
