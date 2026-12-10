# Executar trabalho no checkout preparado

Use o Python do ambiente na raiz autorizada. As chamadas abaixo abreviam `python .agents/tools/fila.py` como `fila`. Comece com `fila mapa`, leia as regras locais e o contexto da área. Para responder a uma consulta, termine em leitura. O comando `fila kanban` lê os records. Quando precisar de histórico, abra os IDs pertinentes ou filtre a área e as datas das tentativas.

Para saber o que fazer em seguida, peça “Mostre as tarefas prontas e suas dependências”. Para iniciar a execução, peça “Assuma uma tarefa pronta da fila e confira os critérios de aceite”. No primeiro caso o agente consulta o Kanban. No segundo, a tomada exclusiva precisa ocorrer antes da edição. Se faltar acesso à fonte ou ao armazenamento que garante essa tomada, informe a pendência.

## Consultar o Kanban

Para pedidos como “em que etapa estão as tarefas, specs e PRDs?”, execute `fila kanban --markdown` e mostre o quadro. As nove colunas acompanham o Builder: **Definição, Planejamento, Pronto para Executar, Execução, Verificação, Concluído, Bloqueado, Cancelado e Falhado**. Para consultar os IDs e detalhes em JSON, use `fila kanban --colunas`. O filtro `--tipo prd|spec|task|avulsa` seleciona os itens. O comando anterior `fila kanban` continua devolvendo a lista de tasks para os consumidores existentes.

- **PRD.** Inicie o documento com `Estado: Rascunho` em Definição. Após a aprovação, registre a fonte e `Estado: Aprovado`. O quadro agrega specs e tasks e mostra as quantidades concluídas e totais.
- **Spec.** Inicie em Planejamento. Use uma linha `PRD: ID` para vincular o documento ao pai. A aprovação usa `Estado: Aprovada`. A execução e a verificação acompanham as tasks vinculadas. Uma spec pode existir de forma independente.
- **Aceite de documentos.** Após terminar os filhos, o documento aprovado entra em Verificação. Registre o aceite da entrega, a fonte e `Estado: Entregue` para concluir. Um documento marcado como entregue com filhos pendentes aparece em Verificação com aviso. Para explicitar exceções, use `Estado: Bloqueado`, `Cancelado` ou `Falhado` e descreva o motivo. Um legado sem estado mostra um aviso na etapa inicial.
- **Task.** A fila registra autorização, tomada e aceite. Durante a sessão proprietária, envie `{"estado":"Verificação","resultado":"Testando o critério X"}` para indicar a revisão em andamento. Para voltar à execução, envie `{"estado":"Em execução","resultado":"Ajustando X"}`. Conclua com as evidências exigidas. Falha ou cancelamento durante a execução exige `estado`, `resultado` e `proximo`. Fora da execução, `fila cancelar ID --motivo "decisão registrada"` encerra um rascunho, card pronto ou bloqueado. O quadro sinaliza dependências e aprovações vencidas. Abrir o quadro apenas consulta os registros.

Para contagens sem listar cards, use `fila resumo`. A skill **Resumir tarefas** atende pedidos por status, evento ou período. Exemplo: `fila resumo --evento conclusao --periodo semana` informa o total concluído na semana corrente.

## Preparar o trabalho

Use IDs descritivos e estáveis em nomes de arquivo. Resolva caminhos novos e legados com `fila.py caminho prds ID` ou `fila.py caminho specs ID`. Crie o diretório indicado antes de escrever. Um PRD em `prds/2026/12/8/2026_12_8_<ID>.md` registra o problema e resultado esperado. Uma spec em `specs/2026/12/8/2026_12_8_<ID>.md` registra PRD opcional, escopo, requisitos, dependências e critérios de aceite observáveis. Reaproveite o mesmo documento nas revisões. Comece com a linha `Estado: Rascunho`. Registre a decisão e sua fonte e substitua pela linha exata `Estado: Aprovada` somente após aprovação. Para o trabalho persistente de preparar uma spec ou PRD, abra e assuma uma task avulsa de redação antes da edição. O aceite da redação não autoriza implementar a spec.

Modelo de spec a configurar no caminho resolvido:

```markdown
# S-1 — [entrega]
Estado: Rascunho
PRD: [ID]
Escopo e exclusões: [entregáveis e limites autorizados]
Requisitos: [condições específicas desta entrega]
Dependências: [IDs, insumos e decisões necessárias]
Critérios de aceite: [para cada resultado, observação ou teste que o confirma]
Aprovação: [fonte da decisão quando houver]
```

1. Use `fila criar T-1 --area marketing --escopo "Preparar a peça aprovada" --criterio "Contém a chamada definida no briefing" --spec S-1`. Repita `--criterio` para cobrir os critérios da parte executável da spec. Para a task seguinte, adicione `--depende T-1`. Crie os pré-requisitos primeiro. Omita `--spec` numa tarefa avulsa. A criação é exclusiva e produz um rascunho.
2. Leia a spec e a task junto com as fontes e restrições locais. Aplique `fila pronto T-1 --fundamento "pedido do usuário neste chat para preparar a peça"` somente quando houver autorização para executar aquele escopo. Use o ID nos próximos chats. Nenhum agendamento é criado aqui.
3. Para executar um card específico no chat, use `fila assumir T-1 --executor "identificação do executor"`. Esse comando assume somente o ID pedido, após conferir Pronto, aprovação e dependências. Para a rotina automática, use a rodada abaixo.
4. Com o terminal interativo aberto (no Codex, sessão com stdin persistente), inicie `fila rodada --executor "identificação do executor"`. Aguarde a resposta contendo o ID e a tentativa antes de editar. Um aviso de fila vazia ou ocupada encerra a rodada. Use o método da área para executar o card assumido. Evite incluir dados pessoais desnecessários no nome do executor.

Pronto vincula o ID, a área, o escopo, os critérios, os IDs de dependências e a identidade e versão aprovada da spec ao card. Se faltar o registro de aprovação exigido pela fila, reconfirme a autorização antes de marcar o card como Pronto. Se a spec mudar na espera, a rodada informa a pendência. Após reconfirmar escopo e critérios, reaplique Pronto. Em uma retomada com mudança de escopo aprovada, use `--escopo-reaprovado` para os campos alterados. Quando apenas o conteúdo da mesma spec mudou, use `--spec-reaprovada` e descreva a inspeção. Nas duas formas de reaprovação humana, inclua a referência à mensagem ou decisão em `--autorizacao-humana`. Se os critérios precisarem mudar, reconcilie o record com os executores parados e preserve as tentativas.

## Verificar e fechar

A fila registra cada decisão e entrega aceita no Markdown indicado por `registro_memoria.arquivo`. O registro usa o ID do chat em `CODEX_THREAD_ID` ou `--conversa ID`. Sem ID no ambiente, informe o ID estável do chat em cada operação. Assim todos os cards desse chat atualizam o mesmo Markdown. Informe o pedido original com `--primeiro-pedido` quando disponível. O Markdown preserva o histórico ao receber outros eventos. Um card concluído inclui o resultado e as referências informadas. As evidências detalhadas ficam na task.

Use `--somente-task` ao aprovar uma decisão restrita ao card. Quando uma decisão alterar uma regra vigente, prepare um JSON UTF-8 com a alteração aprovada. Use em `fila criar` para vincular o texto ao escopo submetido ao mandato ou informe na própria decisão, por exemplo `fila decidir T-1 --por humano --fundamento "Aprovação da diretoria" --resultado aprovar --mudanca-regra alteracao.json`. O campo `arquivo` é relativo à área do card. Use a revisão SHA-256 dos bytes do Markdown consultado, disponível no PowerShell com `(Get-FileHash playbook.md).Hash.ToLowerInvariant()`. O trecho anterior precisa ser único. Para inserir uma regra nova, use um título existente como trecho anterior e inclua o título seguido da regra no texto vigente.

```json
{"arquivo":"playbook.md","revisao":"<sha256 do arquivo>","anterior":"Qualificar a partir de 10 unidades.","vigente":"Qualificar a partir de 20 unidades."}
```

O aceite persiste depois da releitura da memória e, quando aplicável, da fonte atualizada. Se uma edição humana mudar a revisão antes da decisão, releia o documento e confira o texto aprovado antes de reenviar. Se o Kanban indicar `pendencia_memoria`, corrija a causa informada e use `fila reconciliar T-1`. O mesmo evento será retomado, inclusive após interrupção. Se houver edição concorrente da fonte enquanto o registro estiver pendente, confira a regra e informe a revisão relida com `reconciliar T-1 --revisao-contexto SHA256`. Esse comando preserva as outras alterações e exige que o trecho aprovado possa ser identificado. Consultas ao mapa e ao Kanban permanecem em leitura.

Mantenha o mesmo processo aberto ao editar e testar. Envie uma linha JSON à **entrada desse processo**. Para uma mudança que outra tentativa precisaria conhecer, por exemplo:

```json
{"estado":"Parcial","resultado":"Peça redigida, revisão de conteúdo pendente","referencias":["caminho/da/peca.md"]}
```

Teste a entrega contra os critérios da tarefa e, quando houver spec vinculada, confira a versão aprovada. Dê uma evidência verificável para cada critério literal da task, com comando, fonte, trecho ou artefato e resultado observado. Revise o escopo autorizado antes de qualquer efeito externo. Exemplo de fechamento:

```json
{"estado":"Concluído","resultado":"Peça conferida com o briefing","referencias":["caminho/da/peca.md"],"evidencias":{"Contém a chamada definida no briefing":"Comparação do parágrafo final com o briefing v2: ambas as frases são ‘Agende sua visita’."},"proximo":"Revisar o layout na task seguinte."}
```

Em falha de teste ou acesso, envie `{"estado":"Bloqueado","resultado":"motivo observado","proximo":"ação necessária"}`. Confira a resposta persistida. Se a ferramenta devolver erro de validação, corrija na mesma sessão. Use caminhos relativos à raiz em `referencias`. Para arquivos sem extensão use `arquivo:LICENSE`. URLs HTTP(S) e referências externas identificadas por `id:valor` são preservadas como referências. A fila verifica os arquivos locais e exige observações por critério. Após o aceite, rode `fila recibo T-1` e confira o ID e o tipo Entrega. O executor responde pelo teste e pela veracidade do resultado.

## Interrupção e armazenamento

Todos os executores precisam usar o mesmo diretório físico **em disco local**, com travas do sistema operacional e substituição atômica de arquivos. Worktrees distintos, clones, diretórios sincronizados e volumes de rede não oferecem esta garantia. Configure a automação do Codex para o checkout local compartilhado somente se o host o permitir. Se faltar essa condição ou stdin persistente, pare antes de assumir ou editar.

O arquivo técnico `.agents/tools/fila.lock` é compartilhado por quem tem acesso de escrita ao projeto. O processo mantém uma trava exclusiva do SO durante toda a tentativa. O conteúdo de negócio fica em `tasks/<ID>.json`. A fila serializa a execução dos cards desse projeto. A trava curta em `.agents/tools/backlog.lock` protege as mudanças de planejamento e a tomada inicial. Outros chats podem criar e aprovar cards durante o trabalho. Em disputa breve pela trava curta, repita a operação após reler a fila. A visão Kanban é calculada na leitura. Um dashboard externo precisa de um leitor comprovadamente compatível.

Se já houver Kanban, localize o artefato e seu leitor. Confira se mostram o mesmo ID, dependências e estado após uma mudança na task de teste. Reuse a visão que passar nessa conferência. Se o formato dos records locais for desconhecido, preserve-os e indique o caminho que precisa de adaptação.

Se o processo cair, o SO libera a trava. A task continua em execução com a tentativa registrada. Antes de retomar, confirme que as edições anteriores cessaram, leia o record e a spec, confira os arquivos, diferenças e testes. Inicie `fila retomar T-1 --executor "novo executor" --inspecao "o que já existe, o que foi verificado e o que falta"` e aguarde o ID. Uma sessão ainda ativa impede a tomada mesmo pelo mesmo ID. Não apague a trava para desbloquear. Se o arquivo técnico desaparecer, pare todos os executores antes de reaplicar o setup. Recupere os records de um backup do projeto se necessário. Um arquivo temporário de gravação órfão não é uma task.

Crie `assurance/`, `changes/` ou `executions/` apenas para um objeto independente. Registre o resultado de cada rotina no mesmo ID da task. O agendamento real pertence ao Codex e depende de pedido explícito.

