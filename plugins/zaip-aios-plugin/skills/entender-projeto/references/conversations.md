# Consultar e recuperar a memória

Para reuniões, use `guia reunioes` e guarde em `memories/meetings` apenas a síntese e as relações. Uma sugestão de decisão fica em `decisions/<área>` e a tarefa proposta fica em Work como Rascunho. Para revisar os compromissos, use `guia curadoria`. O comando de marco histórico desta página não produz efeito vigente. Para isso, siga `guia policies`. Para resumir acervo antigo, consulte `guia historico` apenas por solicitação manual.

Peça **“O que ficou pendente nesta conversa?”**. Para outro chat, informe o ID. Confira o resumo, depois a tarefa ou a fonte da área se precisar de detalhes. Uma instrução antiga é histórico. A regra vigente está no contexto do projeto.

```sh
python -B .agents/tools/zaip.py conversation status --id CHAT --rapido
```

Substitua `CHAT` pelo ID. Use essa prévia só em uma retomada solicitada. Para verificar o índice e os recibos, retire `--rapido`. Não confirme uma entrega pela prévia. Sem `--id`, o comando usa `CODEX_THREAD_ID`. No primeiro turno com registro permitido, `python -B .agents/tools/conversation.py --iniciar` cria um resumo por chat, com data UTC. Repetir o comando preserva o registro. Sem pasta, em leitura, com o fluxo pausado ou a pedido de quem usa, siga sem gravar.

## Registrar fora da fila

A fila já registra seus eventos. Confira uma entrega com `python .agents/tools/task_queue.py recibo ID`. Para outros resultados duráveis, estes exemplos mostram como guardar apenas a síntese e a referência, sem credenciais nem dados sensíveis.

```sh
python -B .agents/tools/conversation.py registrar --area marketing --tipo analise --resumo "A queda ocorreu no formulário." --fonte "Relatório da campanha"
python -B .agents/tools/zaip.py guia analises
python -B .agents/tools/conversation.py registrar --area sales --tipo retomada --resumo "Aguardar o arquivo de vendas."
python -B .agents/tools/conversation.py registrar --area sales --tipo entrega --resumo "Relatório conferido" --arquivo sales-report.md --encerrar-retomada
```

Uma síntese de conversa, uma ata ou a conclusão de uma tarefa não gera destaques. Para investigar uma questão, siga `guia analises`. O registro de cada destaque exige o campo `analysis_id` de uma análise existente.

Omita `--arquivo` em entregas no chat. Confira revisão e recibo. A retomada fica só no resumo. Repetir a operação recupera um recibo ausente sem duplicar o marco. Para distinguir resultados com texto igual, use `--marco ID`.

## Conferir o efeito de uma decisão

Um registro `conversation registrar --tipo decisao` fora da fila guarda um marco histórico em `.agents/memories/historical/milestones/`. Uma proposta tem ficha em `.agents/decisions/<área>/`. Consulte `python -B .agents/tools/zaip.py guia policies`. Confira a prévia, a revisão e o efeito confirmado em `knowledge/` ou `rules/`. Um marco histórico de conversa não cria uma regra. Para autorizar uma tarefa, use a fila.

## Conferir integridade

- `python -B .agents/tools/conversation.py --contar` aceita `--data AAAA-MM-DD`. Em `.agents/memories/`, procure os marcos de `conversations/`, `deliveries/` e `analyses/` por data UTC do registro. A fila mantém as autorizações em `.agents/work/approvals/`.
- `python -B .agents/tools/conversation.py --auditar` verifica os resumos em leitura. Saída 0 indica conformidade e 2 aponta itens a revisar. Versione o Markdown de até 4.096 bytes UTF-8 com `.indices/<nome-sem-extensão>/`. O cabeçalho identifica a revisão e o índice ativo, `0.json` ou `1.json`.
- Para converter um legado reconhecido, use `python -B .agents/tools/conversation.py --compactar --id ID --revisao SHA256` com o hash da auditoria. O original fica em `original.utf8` no índice. Concilie formatos desconhecidos manualmente.
- Para substituir a síntese inteira, preserve os fatos válidos e forneça JSON pela entrada padrão com `--id ID --revisao SHA256` de `status`. A síntese admite até 1.700 bytes com rótulos. Consulte `python -B .agents/tools/conversation.py --help`.

## Consulta seletiva

Para informações da empresa, comece pela fonte vigente com `python -B .agents/tools/zaip.py contexto --area vendas --find preço`. A busca inclui subáreas e não consulta memórias. Para pesquisar apenas a pasta indicada use `python -B .agents/tools/context_index.py --area sales --find price --limit 1`. A busca rápida para ao alcançar o número de resultados ou 40 arquivos novos ou alterados lidos. Entradas válidas do índice da área dispensam releitura. Ajuste o segundo limite com `--max-files`. Confira `coverage`, avisos e vigência. Uma busca parcial pode omitir resultados e contradições.

Use `--include-subareas` para pesquisar as subáreas. Somente com `--include-code` em projeto Git a consulta inclui código, dependências e referências, inclusive arquivos novos ainda sem commit. Com autorização de escrita, `--refresh` atualiza o índice descartável do recorte. Para verificar conflitos e duplicatas no recorte inteiro, use `--audit` sem `--max-files`. Confira os avisos de arquivos grandes ou incompletos.

Para comparar o contexto atual de Produto, use `python -B .agents/tools/zaip.py otimizar contexto --area product`. Inclua `--incluir-decisoes` apenas quando houver pedido de cruzamento com o histórico. A busca de decisões seleciona por pasta ou cabeçalho. Registros sem área identificada ficam fora desse recorte. A seleção compacta do Brain usa cursores por byte. Reinicie na página 1 se a versão ou a revisão da fonte mudar.

Para fatos com vigência, use uma linha `Fact: product.price | BRL 247 | ata aprovada | 2026-12-12`. O quinto campo opcional é a data final inclusiva. Ao substituir uma regra, encerre a anterior com data aprovada e preserve a fonte. Conflitos exigem conciliação. A busca por termos e datas não interpreta toda a prosa. Confira o contexto antes de consolidar.

`possible_conflict` aponta linhas de prosa em português na mesma área com valores, prazos ou permissões possivelmente divergentes. Compare fonte, escopo e vigência antes de decidir. O índice usa regras locais, pode omitir paráfrases e não altera registros.
