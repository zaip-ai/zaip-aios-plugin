# Garantias da fila

- Para aprovar por `decidir`, declare `--somente-task` ou identifique a mudança de regra no card ou em `--mudanca-regra`. Antes da resposta final, confira o registro do resultado durável deste turno pelo ID da conversa e da entrega.

- A fila grava as decisões e as entregas aceitas no Markdown da conversa e verifica a gravação antes de confirmar a transição. Uma decisão de alcance local ao card preserva o contexto. Uma mudança de regra da área exige fonte, revisão esperada, trecho anterior, texto vigente e aprovação. Adiamentos e recusas permanecem no histórico.
- Em caso de gravação parcial, o card conserva o estado anterior e o Kanban indica a pendência. Corrija a causa e execute `fila reconciliar ID` para retomar o mesmo registro. Só anuncie conclusão após o recibo da fila. Para resultados produzidos inteiramente no chat, siga o guia de conversas.

- Cada task tem um ID estável, um record e critérios observáveis. Uma task avulsa dispensa spec. Um PRD pode referenciar várias specs, e várias tasks podem referenciar a mesma spec.
- Um PRD descreve problema e resultado esperado. Uma spec registra escopo, requisitos, dependências, critérios de aceite e o PRD, quando houver. Só a aprovação explícita permite escrever a linha `Estado: Aprovada`. A inclusão de cada task na fila exige escopo autorizado.
- O Kanban deriva dos records. Uma rodada assume no máximo uma task pronta, com dependências concluídas. Ciclos e IDs desconhecidos impedem a execução. Uma tentativa aberta requer inspeção e retomada explícita pelo mesmo ID.
- Pronto vincula ID, área, escopo, critérios, dependências, ID e revisão da spec. A tomada por ID e a rodada automática conferem a mesma autorização. O backlog pode ser preparado durante a execução.
- A abertura cria um Markdown por ID de chat. Decisão aprovada, entrega ou pendência de retomada atualizam o mesmo arquivo. O resumo tem até 4 KiB UTF-8. Atualize pela revisão lida. O índice do chat preserva os IDs e recibos de todas as tasks e entregas.
- Enquanto o executor detém a trava do checkout, outro executor não assume a fila. Conclua com resultado, referências e evidência observada para cada critério. Bloqueie com o motivo e o próximo passo quando a verificação falhar.


- Uma decisão de negócio vigente identifica a fonte da aprovação. Uma alteração registra o que passou a valer e a vigência conhecida. A conversa pode referenciar o documento vigente.
- Uma auditoria registrada identifica o objeto examinado, a evidência de cada achado, os limites da verificação e as recomendações. Um relatório já entregue em arquivo próprio aparece por referência na conversa.

- No fechamento, a fila exige evidências por critério e verifica a existência dos arquivos locais referenciados. O executor confere o conteúdo e registra a observação específica. Uma URL ou um ID externo exige verificação no sistema de origem quando fizer parte do aceite.
- O comando `fila recibo ID` cruza estado Concluído, ID do card, evento Entrega e entregável no Markdown da conversa. Use `--tipo Decisão` para conferir a última decisão enquanto for o recibo vigente.
