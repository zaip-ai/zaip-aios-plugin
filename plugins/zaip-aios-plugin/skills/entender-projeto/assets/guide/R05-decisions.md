# Quem pode aprovar

A pessoa responsável pela empresa define os limites de cada cargo. O arquivo `.agents/policies/ceo-mandate.md` começa sem delegações. Uma decisão reservada, uma assinatura pessoal ou uma mudança de alçada precisa de aprovação humana. A urgência permite aplicar apenas a contenção já autorizada.

Na operação Executive, execute dentro do mandato, comunique decisões relevantes e solicite somente a ampliação financeira necessária. Meta e permissões só mudam por iniciativa do titular. Bloqueie ações não delegadas. Use a skill de auditoria da operação para o painel, as pausas e a revisão das provas. Uma reserva local nunca autoriza escrita externa.

## Registrar uma decisão aprovada

Para regras empresariais da 6.1, siga [o ciclo de propostas, efeitos e vigência](R06-curation.md#aprovar-e-atualizar-decisões). A ficha histórica descrita a seguir preserva autoria e delegação. A aprovação de tarefa ou de uma anotação por agente não promove uma regra ao contexto.

Na 6.1, consulte `guia policies`. Uma proposta de reunião entra em `memories/decisions/ID.json`. Apresente a prévia e registre a resposta humana no mesmo arquivo. Somente um efeito aprovado e vigente em `context/<área>/policies` ou `facts` orienta a execução. Uma decisão aprovada sem efeito permanece histórica. Nunca derive aprovação da presença de uma data, de um recibo ou da autoridade para executar uma tarefa.

### Recibos e decisões legadas

A ficha curta continua disponível para recuperar decisões anteriores e documentar marcos históricos. Registre quem tomou a decisão, mesmo quando outro agente redige o texto.

- **Pessoa** — use o nome confirmado do usuário em `--aprovado-por`. Se ele decidiu, use o nome de exibição da conta ChatGPT quando fornecido pelo aplicativo ou o nome que ele confirmou na conversa. Se não estiver disponível, solicite o nome. Não use login da máquina, e-mail, autor do Git, cargo genérico ou nome fixo. Se outra pessoa decidiu, identifique essa pessoa pela fonte.
- **Agente de IA** — informe o nome do agente do organograma em `--aprovado-por`, acrescente `--tipo-aprovador agente --delegacao "referência da autorização"` e confira a alçada, os limites, o prazo e a situação real. Uma recomendação do agente aceita pelo usuário é decisão humana. Uma decisão reservada exige pessoa. Se faltar mandato, mantenha a proposta no chat.
- A ficha registra autoria declarada e a referência da delegação. Não autentica a conta nem concede permissão. Na fila, preserve a validação de mandato por cargo, regra e escopo. Ao decidir ou reaprovar por uma pessoa, informe `--nome-decisor "Nome da pessoa"` junto dos campos da autorização. Em decisão delegada da fila, o cargo determina o nome da diretoria.
- No Brain ou na síntese, informe `por` com o nome no item da ficha. Para IA use também `tipo_aprovador` igual a `agente`, `delegacao` e `situacao`. Na prévia, esses campos vinculam o decisor à proposta mesmo se outra pessoa autorizar a gravação. Não confunda aprovação do conteúdo com autorização para gravar.

Para alterar uma fonte vigente via `conversation registrar --contexto` com aprovação de IA, use primeiro os mesmos argumentos com `--prever-alcada`. Essa leitura devolve os campos exatos da regra, sem escrever. O responsável humano deve ter aprovado em `.agents/policies/ceo-mandate.md` uma regra única com esses campos e com `aprovacao_humana`, `limites` e `ate` (AAAA-MM-DD). Confira os limites na fonte. Não crie a regra por conta própria. Se a autorização faltar ou estiver vencida, preserve a proposta. Ao gravar, o comando confere a correspondência e devolve o hash da regra. O recibo histórico continua declaratório. A verificação local depende da integridade do arquivo de políticas e não autentica a pessoa. Uma regra da fila não autoriza mudar a fonte da área.

Use uma decisão por assunto. Abra esta seção quando houver aprovação ou pedido de histórico. Uma dúvida, hipótese, simulação ou recomendação fica no chat. Aprovar um cartão, executar uma tarefa e implantar uma versão são acontecimentos diferentes. Só atribua aprovação a quem confirmou a escolha, dentro da alçada. Sem confirmação, mantenha a proposta em prévia.

1. Comece pela **escolha** em uma frase com verbo, objeto e condição. Escreva o **escopo** com público, ambiente e exceções que mudam a aplicação.
2. Resuma o **cenário** que levou à escolha e o **motivo** que a justificou. Prefira um fato e o critério decisivo. Registre uma alternativa descartada apenas se explicar o limite.
3. Inclua **vigência**, **rever se** e **substitui** quando definidos. Use datas absolutas, unidades e o ID anterior. A data de registro não determina a vigência. Não suponha prazo, justificativa ou vínculo.
4. Identifique **aprovação e fonte** com uma referência curta verificável. Evite transcrições, dados privados e repetições. Preserve limites e ressalvas ao condensar. Se faltar um dado decisivo, confira a fonte indicada ou solicite só o que falta.

Exemplo fictício para um contexto que já usa identificadores DEC. Confira a convenção e o último ID do projeto antes de numerar. Para fontes antigas, preserve a referência e o histórico no Git. O exemplo ilustra o registro anterior. Para mudar uma política na 6.1, use a prévia de curadoria.

```md
- DEC-042 · Limitar a turma piloto a 12 vagas
  - Alcance — Oficinas presenciais de maio de 2027. Turmas online ficam fora.
  - Cenário — O laboratório possui 12 bancadas.
  - Motivo — Cada participante precisa de uma bancada durante a prática.
  - Rever se — A capacidade do laboratório mudar.
  - Aprovação — Joana Lima em 2027-04-20, ata 8, item 2.
```

Para um marco de memória aprovado, use a ficha curta do registrador. Copie o caminho de `recibo` retornado. Só use um ID explícito se estiver livre ou for uma repetição idêntica. Para retificar um recibo de marco, use novo ID e `--substitui ID`. Essa operação mantém o histórico e não revoga uma política. Nunca altere o recibo antigo.

```sh
python -B .agents/tools/zaip.py conversation registrar --tipo decisao --area operations --marco DEC-042 --resumo "Limitar a turma piloto a 12 vagas" --escopo "Oficinas presenciais, exceto online" --cenario "O laboratório possui 12 bancadas" --motivo "Cada participante precisa de uma bancada" --vigencia "maio de 2027" --rever-se "A capacidade do laboratório mudar" --aprovado-por "Joana Lima" --fonte "Ata 8 de 2027-04-20, item 2"
python -B .agents/tools/zaip.py conversation registrar --tipo decisao --area product --marco DEC-043 --resumo "Testar o cadastro simplificado" --escopo "Protótipo interno" --cenario "O formulário é longo" --motivo "Medir abandono" --tipo-aprovador agente --aprovado-por "Manu" --delegacao "Mandato de produto, item 4" --fonte "Revisão do protótipo de 2027-04-21"
python -B .agents/tools/zaip.py conversation decisao --recibo CAMINHO
python -B .agents/tools/zaip.py conversation decisao --recibo CAMINHO --completa
python -B .agents/tools/zaip.py conversation decisao --recibo CAMINHO --humana
```

A leitura curta conserva a escolha, alcance, razão, vigência e condições registradas. Abra a completa para cenário, fonte, chat e autoria declarada. Para leitura ou apresentação à equipe, use `--humana`. As três saídas consultam apenas o recibo indicado, sem gerar outra cópia. Um recibo comprova o registro histórico. Para agir hoje, confira a regra vigente da área, as exceções e a autorização. Se precisar validar a integridade da conversa, use `conversation status --id CHAT` separadamente.

O conjunto da ficha é limitado a 600 bytes UTF-8, incluindo rótulos. Não use o separador `·` dentro dos campos. `--cenario` explica o problema. `--contexto` é reservado para mudar uma fonte autorizada com revisão, trecho anterior e vigência. Resuma a regra vigente nessa fonte sem copiar a conversa.

Na prévia do Brain ou na síntese consolidada, use `escopo`, `fonte` e `ficha` ao lado de `texto`. Exemplo de ficha interna `{"cenario":"Há 12 bancadas","motivo":"Cada pessoa precisa de uma bancada","rever_se":"A capacidade mudar"}`. A alteração de qualquer campo após a prévia exige nova conferência. Os comandos antigos sem ficha continuam válidos para compatibilidade. Não regrave registros legados nem invente campos ausentes.

Para reescrever uma decisão antiga, use `refatorar-decisoes-antigas`. A consulta `python -B .agents/tools/zaip.py conversation decisao --recibo CAMINHO --fontes` confere o marco no índice ativo, identifica a conversa e inclui a síntese disponível. Confira a fala original no chat acessível para resolver lacunas. Altere apenas a fonte editorial autorizada, preservando marcos, autores e datas.

## Encaminhar pelo resultado

| Responsável | Áreas de decisão local | Exemplo |
| --- | --- | --- |
| John · CFO | finance, governance, legal, compliance, accounting | Avaliar um estorno dentro do limite aprovado. |
| Ana · CGO | growth, marketing, sales, channels, data, crm, tracking | Distribuir verba entre campanhas. |
| Clara · COO | operations, administration, people, customer-success, support, implementation | Reordenar entregas dentro dos prazos contratados. |
| Manu · CPO | product, design, branding, experience, retention | Priorizar uma melhoria da experiência do cliente. |
| Rafa · CTO | development, architecture, technology, infrastructure, data-engineering, security, integrations | Planejar a recuperação de um serviço na janela autorizada. |

Dave (CEO) recebe assuntos de `business` e `media`, conflitos entre áreas, exceções e mudanças estratégicas. Ele só decide dentro do mandato executivo. Encaminhe ao responsável humano se faltar delegação ou se o limite global for excedido.

**Exemplo.** Para “paguei e continuo sem acesso”, Vera confere a cobrança e o acesso. Se um estorno for indicado, John verifica conta, valor e vigência. A execução exige autorização e acesso à conta. Consultar outra equipe para obter evidência mantém a responsabilidade na área de origem.

## Conferir a autorização de um card

1. Registre alternativas, recomendação, evidência, impacto, prazo e responsável. Classifique a situação como `local`, `conflito`, `excecao`, `estrategia` ou `reservada`.
2. Consulte o cargo e a assinatura do modelo. Para encaminhar um parecer, use o segundo comando com a situação real. Ele devolve a tarefa a rascunho até a decisão.

```sh
python .agents/tools/task_queue.py alcada T-1 --situacao local
python .agents/tools/task_queue.py encaminhar T-1 --situacao conflito --parecer "Alternativas, impacto e recomendação"
```

3. Para delegações aprovadas pela empresa, mantenha uma regra com `id` único no bloco JSON do mandato. Copie `por`, `situacao` e `modelo_sha256` da consulta. Inclua `aprovacao_humana` com referência verificável, `limites` com conta, ação, orçamento, prazo e parada, e `ate` com o último dia UTC no formato AAAA-MM-DD.
4. Confira saldo, permissões e demais limites reais. A fila verifica cargo, escopo, critérios, dependências, regra, validade e revisão da spec. A identidade declarada no comando depende do controle de acesso ao projeto. Se algo não puder ser verificado, encaminhe a decisão.

Exemplo de aprovação delegada para uma tarefa de Growth com regra vigente:

```sh
python .agents/tools/task_queue.py pronto T-1 --por CGO --situacao local --regra REGRA --fundamento "Evidência e limites conferidos"
```

Para registrar o desfecho, use `decidir ID --resultado aprovar|adiar|recusar` com os campos de autorização. Ao aprovar, indique `--somente-task` ou a mudança de regra no card ou em `--mudanca-regra`. Ao adiar, registre o dado ou prazo pendente. Ao recusar, informe a razão. A fila revalida a delegação na tomada, retomada e conclusão.
