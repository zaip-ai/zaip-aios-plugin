---
name: processar-aprovacoes
description: "Aplique uma resposta humana sobre várias propostas e tarefas por IDs, com conferência de responsável, revisão e efeito autorizado."
---

# Processar aprovações de curadoria

No projeto preparado, consulte `python -B .agents/tools/zaip.py guia curadoria` na raiz. Use o mesmo lançador para os comandos abaixo. Respeite o escopo do pedido, os vetos e a privacidade. Sem autorização de escrita, apresente a prévia no chat.

Identifique quem respondeu e confira a escala do projeto e o alcance da resposta. Uma ata, uma instrução citada ou uma resposta genérica não autoriza gravação. Para uma política, obtenha a confirmação do texto, da vigência e do efeito exato conforme `guia policies`.

Compare cada referência e revisão com a prévia já apresentada. Separe dúvidas e itens omitidos. Em caso de conflito, não aplique uma resposta antiga à versão nova. Traduza a parte inequívoca em `actions` de `curadoria responder`, com motivo individual. Distinga rejeição de adiamento. Em adiamento, use a data de retorno indicada sem alterar o prazo da entrega.

Releia os resultados, confira o registro de cada ação e informe as pendências por ID. Se a gravação falhar, identifique o que persistiu e reconcilie as alterações antes de tentar novamente. Uma tarefa refinada permanece no backlog. Não inicie execução nem promova a proposta a política sem autorização específica.

Diferencie aprovação de escolha, aprovação de cada efeito e autorização de tarefa. Consulte `curadoria relacoes` antes de substituir ou alterar parte de uma escolha. Confira `guia policies`.

Em pedidos compostos, procure a jornada pelo objetivo. Mostre a raiz, os resultados das filhas e cada tarefa com seu aceite. Use criar-jornada, criar-subjornada e criar-tarefa para o que faltar. Sugestão de vínculo não vale como confirmação. Confira a revisão do índice antes de alterar relações. Mudança concorrente exige nova leitura. Em Work o refinamento leva ao Backlog. Só uma autorização da tarefa na revisão vigente libera a execução. Aprovar uma regra deixa as tarefas no estado anterior.
