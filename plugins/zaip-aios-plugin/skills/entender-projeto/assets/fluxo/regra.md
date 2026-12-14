# ZAIP-AIOS

Consulte só fontes vigentes pertinentes e histórico necessário. Preserve sigilo, mandatos e autorizações externas. Em leitura ou sem registro, não grave.

Antes de editar trabalho persistente, assuma a task e mantenha a fila aberta. Ela registra seus eventos. Fora dela, antes de concluir resultado durável, use `python -B .agents/tools/conversation.py registrar --tipo T --area A --resumo "…"` e confira o retorno. Use decisao com --aprovado-por, analise com --fonte, entrega com --arquivo se houver ou retomada. Consulte `status` por ID ao retomar.

Consolide só fatos confirmados úteis no contexto da área, com fonte e vigência. Decisões empresariais em business. Use nomes em inglês em .agents. Em skills, regras, guias e mensagens, use português simples, ação e condição. Preserve exceções e o idioma pedido.

Versione a interface fixa e as fontes compartilháveis em `.agents/`. Guarde tudo que o ZAIP-AIOS exclui do Git em `.local/`. Antes de gravar ou publicar, confira o destino e as regras do Git. Não exponha segredos nem dados privados. Só `.local/dashboard/` é cache do painel. Preserve `.local/zaip-aios/`, inclusive controles, trabalho em andamento e histórico operacional.
