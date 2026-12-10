# Do pedido ao aceite

Uma pergunta pontual começa pela leitura do contexto vigente. Para uma entrega executável, crie e assuma uma tarefa com ID estável antes da primeira edição. Se já houver um ID, consulte seu estado. Assuma o card pronto ou inspecione a tentativa interrompida antes de retomá-la. Um texto, uma análise ou uma decisão durável entregue no chat pode ficar na memória da conversa.

| Documento | Quando usar | O que registrar |
| --- | --- | --- |
| Conversa | Uma análise, decisão ou entrega textual precisa ser retomada. | Um registro por chat com resumo, decisões, referências e retomada. Vincule pelo ID a tarefa que vier a ser aberta. |
| PRD | A equipe precisa definir o problema e o resultado que pretende alcançar. | Quem é afetado, o problema observado, a fonte e como reconhecer o resultado esperado. Um PRD pode orientar várias specs. |
| Spec | A entrega precisa de acordo sobre escopo, requisitos, dependências ou aceite. | O que será entregue, limites, critérios observáveis e vínculo com o PRD quando houver. Uma spec pode orientar várias tasks. |
| Task | Há uma parte executável para assumir, testar e encerrar. | ID, área, escopo, critérios, dependências e spec quando houver. Uma alteração simples pode seguir como task avulsa. |

Em um projeto novo, PRDs ficam em `.agents/memories/prds/<ID>.md`, specs em `.agents/memories/specs/<ID>.md` e tasks em `.agents/memories/tasks/<ID>.json`. Consulte `python .agents/tools/fila.py mapa` na raiz para localizar as fontes do projeto, inclusive as legadas. Use a ferramenta da fila para criar e atualizar a task.

## Exemplo de uma entrega de atendimento

1. **Definir o resultado.** Se a empresa quer reduzir dúvidas após o pagamento, um PRD pode descrever em qual etapa os clientes perdem o acesso e como a equipe medirá a melhora. Registre como hipótese o que ainda precisa ser verificado.
2. **Especificar a entrega.** Uma spec pode delimitar a revisão do e-mail de confirmação. Um critério observável seria um destinatário de teste conseguir abrir a página de acesso pelo link do e-mail. Para redigir ou revisar o documento como trabalho persistente, abra e assuma uma task de redação. Mantenha a spec em `Estado: Rascunho` até a aprovação. Registre a fonte da aprovação e a linha `Estado: Aprovada`.
3. **Organizar a execução.** Crie uma task para revisar o texto e outra para verificar o link na mensagem aprovada. Ligue as duas à spec e registre que a verificação depende do aceite da primeira. Cada card só passa a **Pronto** quando a execução daquele escopo estiver autorizada.
4. **Executar e verificar.** Assuma o card antes de editar. Registre na mesma task a referência da entrega, a verificação de cada critério e o próximo passo. Conclua com evidência ou bloqueie com motivo. Em uma retomada, inspecione a tentativa anterior pelo mesmo ID. A task dependente fica elegível após o aceite do pré-requisito.

Para consultar os comandos de tomada, bloqueio e retomada, abra `fila.md` neste diretório. Para identificar quem pode aprovar uma decisão, consulte o [guia de decisões](decisoes.md).
