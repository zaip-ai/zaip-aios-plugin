# Quem pode aprovar

A pessoa responsável pela empresa define os limites de cada cargo. O arquivo `.agents/policies/ceo-mandate.md` começa sem delegações. Uma decisão reservada, uma assinatura pessoal ou uma mudança de alçada precisa de aprovação humana. A urgência permite aplicar apenas a contenção já autorizada.

Na operação Executive, execute dentro do mandato, comunique decisões relevantes e solicite somente a ampliação financeira necessária. Meta e permissões só mudam por iniciativa do titular. Bloqueie ações não delegadas. Use a skill de auditoria da operação para o painel, as pausas e a revisão das provas. Uma reserva local nunca autoriza escrita externa.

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
