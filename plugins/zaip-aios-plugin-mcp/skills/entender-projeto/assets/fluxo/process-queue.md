# Exemplo inativo — consumir a fila

Frequência sugerida: a cada hora em dias úteis, das 9h às 17h. Fuso sugerido: America/Sao_Paulo. A configurar pela equipe. O arquivo descreve a rotina. Crie ou ative o agendamento no Codex somente mediante pedido explícito.

Antes da rodada, confira `enabled` em `.agents/zaip-aios/setup.json`. Com false, encerre a rodada. Use o checkout local preparado, com o plugin habilitado, escrita autorizada e a mesma pasta física usada pelos outros executores. Consulte o mapa e o Kanban pela ferramenta em `.agents/tools/task_queue.py`. Siga `coordenar-trabalho` e os critérios da task e da spec. Faça uma única rodada. Mantenha a entrada interativa aberta durante as edições. Pare se o ambiente só oferecer execução em outra cópia do checkout ou não mantiver a sessão aberta.

Avise em caso de bloqueio, conflito de fonte, tentativa que exige retomada ou conclusão com evidência. Fila vazia ou ocupada encerra a rodada sem aviso. Pare após o primeiro card, ao atingir o limite de autorização ou quando o usuário desativar o agendamento. O resultado fica no record da própria task.

