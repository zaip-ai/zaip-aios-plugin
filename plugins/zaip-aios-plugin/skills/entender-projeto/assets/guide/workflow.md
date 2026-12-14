# Do pedido ao aceite

| Situação | O que fazer |
| --- | --- |
| Pergunta pontual | Consulte só a fonte pertinente e responda no chat. |
| Análise, decisão ou entrega que será retomada | Registre o resultado e a referência da fonte. Respeite pedidos de somente leitura ou de não registrar. |
| Mudança com execução e teste | Assuma uma tarefa antes de editar. Um ajuste simples pode ser uma tarefa avulsa. |
| Problema que pede alinhamento | Use um PRD para definir público, problema, evidência e resultado esperado. |
| Entrega com escopo e critérios a combinar | Use uma especificação (spec) para delimitar requisitos, dependências e aceite. |

Um PRD pode orientar várias specs e uma spec pode reunir várias tarefas. Documentos de planejamento começam em rascunho. A aprovação de um documento e a autorização para executar cada tarefa têm alcances distintos. Consulte [quem decide](decisions.md).

## Exemplo de atendimento

Clientes pagaram e continuam sem acesso. O PRD descreve o problema e como medir sua frequência. A spec define como revisar a mensagem de confirmação. Uma tarefa ajusta o texto. Outra, dependente da primeira, verifica se o link abre a página correta para um destinatário de teste.

## Onde procurar

Use `python .agents/tools/task_queue.py mapa` na raiz. Em projetos novos, `.agents/context/` guarda fontes vigentes e `.agents/memories/` reúne histórico e trabalho em andamento. As tarefas ficam em `tasks/<ID>.json`. Para PRDs e specs, use `task_queue.py caminho prds ID` ou `task_queue.py caminho specs ID` para resolver o arquivo por data.

Para retomar, consulte o ID da tarefa ou o resumo do chat. Abra o índice de guias e escolha **Fila** ou **Memória** conforme o caso.

Versione a interface fixa e as fontes compartilháveis em `.agents/`. Guarde tudo que o ZAIP-AIOS exclui do Git em `.local/`. Antes de gravar ou publicar, confira o destino e as regras do Git. Não exponha segredos nem dados privados. Só `.local/dashboard/` é cache do painel. Preserve `.local/zaip-aios/`, inclusive controles, trabalho em andamento e histórico operacional.
