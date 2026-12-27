---
name: gerenciar-regras
description: "Proponha, consolide, substitua ou revogue uma política temática por área após confirmação humana do efeito."
---

# Gerenciar regras empresariais

Para infraestrutura use registrar-regras-infra para o recorte e os testes. Preserve os limites da fonte aprovada. Nunca transfira aprovação de um ambiente para outro.

No projeto preparado, consulte `python -B .agents/tools/zaip.py guia policies` na raiz. Use o mesmo lançador para os comandos abaixo. Respeite o escopo do pedido, os vetos e a privacidade. Sem autorização de escrita, apresente a prévia no chat.

Confirme se o pedido trata de conduta futura ou obrigação comprovada. Use `guia consulta`, confira o tema, procure políticas sobrepostas e restrições obrigatórias. Se for um fato estável, sugira `facts`. Se for pontual, vincule a decisão à entrega. Impacto mede a consequência do erro. Para conhecimento confirmado sem decisão use `curadoria previa-contexto` e, após autorização, `promover-contexto`. A autoridade de execução dos agentes continua no mandato, fora das políticas temáticas.

Em `previa` e `decidir` inclua `instruction=true` na raiz para uma regra. Prepare a proposta com `curadoria propor` se a gravação foi solicitada. Use `curadoria previa` com texto exato, área dona, nível, atividades, exceções e vigência. Exponha a diferença em relação ao texto anterior e os efeitos esperados. Em conflito não resolvido, preserve a versão atual.

Somente após decisão humana identificada aplique a revisão aprovada com `curadoria decidir`. Uma pauta, uma tarefa e uma aprovação histórica não concedem essa autorização. Refaça a prévia se houver alteração. Para uma gravação interrompida, use `curadoria reconciliar` na revisão autorizada. Confira histórico, vigência e fontes e teste uma consulta aplicável e outra fora do escopo.

Para revisar a regra vigente use `regras ver` e `regras propor`, preservando a versão em execução. Confira revisão concorrente, autoridade e vigência antes de `regras aprovar`. Use `regras verificar` para aproveitar uma exceção já autorizada no mesmo escopo. Consulte `guia policies`.

O atalho gerenciar-politicas continua válido. Para aplicar uma regra consulte a vigência, o escopo e a alçada. Uma exceção pontual não altera a regra. Antes de aprovar ou executar qualquer efeito, confira a autorização específica.
