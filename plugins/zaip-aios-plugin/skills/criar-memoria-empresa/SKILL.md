---
name: criar-memoria-empresa
description: "Registre pela primeira vez um fato duradouro aprovado da empresa. Identifique a área responsável e crie uma fonte específica somente se faltar."
---

# Criar memória da empresa

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para encontrar informação, identifique a empresa e consulte as fontes existentes da área pertinente conforme o [mapa por assunto](./references/memoria.md). Arquivos genéricos antigos podem ser consultados quando pertinentes, mas não são obrigatórios. Em consulta, apenas leia.

Para descobrir o que guardar a partir de sites, documentos ou conversas, comece por [Investigar empresa](../investigar-empresa/SKILL.md) em leitura. No ZAIP Brain, aplique apenas os IDs liberados na [revisão de propostas](../revisar-propostas-de-memoria/SKILL.md). Um pedido direto para guardar um fato específico autoriza somente aquele registro.

Confira a fonte existente na área e, se houver, use [Atualizar memória](../atualizar-memoria-empresa/SKILL.md). Para uma fonte nova, confira novamente a ausência do arquivo e use criação exclusiva. Identifique empresa, escopo, fato, origem, referência e vigência. Preserve exceções, acesso e sigilo. Confirme o conteúdo gravado e registre o recibo pelo fluxo da área com referência ao arquivo. Separe histórico de análises e decisões do contexto vigente.

Para cada decisão aprovada que afete produto, módulo ou serviço, use `manter-catalogo-produtos`. Inclua a alteração da ficha na prévia de registro quando necessária. Após confirmar a fonte vigente, atualize somente os campos autorizados em `.agents/context/product/knowledge/product-catalog.md`. Se o registro já existir, confira se falta apenas a ficha, sem repetir a decisão.

Não crie índice geral, ficha genérica ou catálogo para cada entrega. Não duplique conversas, tentativas, planos pontuais ou conteúdos já acessíveis no original. Uma referência direta basta quando necessária. Preserve registros antigos e histórico; não apague nem migre automaticamente. Ao repetir pedido sem mudança, mantenha arquivos e datas. Informe onde foi registrado ou a fonte consultada.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.

Um sinal do painel ou uma anotação do navegador é local. Para gravar um insight, aprendizado ou pergunta no projeto, exija uma análise real já registrada e autorização para a gravação. Use `curadoria importar-derivado` com `analysis_id` conforme `guia analises`. A ficha fica em `.agents/memories/analyses/`, em `insights/`, `learnings/` ou `questions/`. Uma análise pode ter zero ou vários resultados. Preserve o relato original e evite listas paralelas em conversas, tarefas e atas.

Use registrar-conversa para uma síntese de chat e registrar-conhecimento para um fato com fonte verificável. Para mudanças, confira primeiro a revisão vigente. Não extraia derivados de uma conversa sem análise.
