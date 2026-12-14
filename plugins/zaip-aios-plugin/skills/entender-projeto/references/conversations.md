# Consultar e recuperar a memória

Peça **“O que ficou pendente nesta conversa?”**. Para outro chat, informe o ID. Confira o resumo, depois a tarefa ou a fonte da área se precisar de detalhes. Uma instrução antiga é histórico. A regra vigente está no contexto do projeto.

```sh
python -B .agents/tools/conversation.py status --id CHAT
```

Substitua `CHAT` pelo ID. Sem `--id`, o comando usa `CODEX_THREAD_ID`. No primeiro turno com registro permitido, `python -B .agents/tools/conversation.py --iniciar` cria um resumo por chat, com data UTC. Repetir o comando preserva o registro. Sem pasta, em leitura, com o fluxo pausado ou a pedido de quem usa, siga sem gravar.

## Registrar fora da fila

A fila já registra seus eventos. Confira uma entrega com `python .agents/tools/task_queue.py recibo ID`. Para outros resultados duráveis, estes exemplos mostram como guardar apenas a síntese e a referência, sem credenciais nem dados sensíveis.

```sh
python -B .agents/tools/conversation.py registrar --area marketing --tipo analise --resumo "A queda ocorreu no formulário." --fonte "Relatório da campanha"
python -B .agents/tools/conversation.py registrar --area sales --tipo decisao --resumo "Priorizar empresas com mais de 50 pessoas." --aprovado-por "Direção"
python -B .agents/tools/conversation.py registrar --area sales --tipo retomada --resumo "Aguardar o arquivo de vendas."
python -B .agents/tools/conversation.py registrar --area sales --tipo entrega --resumo "Relatório conferido" --arquivo sales-report.md --encerrar-retomada
```

Omita `--arquivo` em entregas no chat. Confira revisão e recibo. A retomada fica só no resumo. Repetir a operação recupera um recibo ausente sem duplicar o marco. Para distinguir resultados com texto igual, use `--marco ID`.

## Atualizar uma regra aprovada

Leia a fonte da área. Para uma decisão fora da fila, acrescente `--contexto README.md --anterior "trecho único" --fonte "origem confirmada" --vigencia "data ou condição" --revisao-contexto SHA256`. O caminho é relativo à área. O resumo substitui o trecho com fonte e vigência. Se a revisão mudar, releia antes de tentar novamente. Se `status` indicar interrupção, retome a mesma operação. Para uma decisão de tarefa, use a fila.

## Conferir integridade

- `python -B .agents/tools/conversation.py --contar` aceita `--data AAAA-MM-DD`. Em `.agents/memories/`, procure `conversations/`, `decisions/`, `deliveries/` e `analyses/` por ano, mês e dia UTC do primeiro registro.
- `python -B .agents/tools/conversation.py --auditar` verifica os resumos em leitura. Saída 0 indica conformidade e 2 aponta itens a revisar. Versione o Markdown de até 4.096 bytes UTF-8 com `.indices/<nome-sem-extensão>/`. O cabeçalho identifica a revisão e o índice ativo, `0.json` ou `1.json`.
- Para converter um legado reconhecido, use `python -B .agents/tools/conversation.py --compactar --id ID --revisao SHA256` com o hash da auditoria. O original fica em `original.utf8` no índice. Concilie formatos desconhecidos manualmente.
- Para substituir a síntese inteira, preserve os fatos válidos e forneça JSON pela entrada padrão com `--id ID --revisao SHA256` de `status`. A síntese admite até 1.700 bytes com rótulos. Consulte `python -B .agents/tools/conversation.py --help`.

## Consulta seletiva

Use `python -B .agents/tools/context_index.py --area sales --find price`. Em escrita autorizada, `--refresh` atualiza o índice local descartável. `--audit` sinaliza duplicatas, conflitos e fontes a revisar. Com `--area development` em Git, consulte arquivos, dependências e referências. Abra somente as fontes relevantes.

Para fatos com vigência, use uma linha `Fact: product.price | BRL 247 | ata aprovada | 2026-12-12`. O quinto campo opcional é a data final inclusiva. Ao substituir uma regra, encerre a anterior com data aprovada e preserve a fonte. Conflitos exigem conciliação. A busca por termos e datas não interpreta toda a prosa. Confira o contexto antes de consolidar.

`possible_conflict` aponta linhas de prosa em português na mesma área com valores, prazos ou permissões possivelmente divergentes. Compare fonte, escopo e vigência antes de decidir. O índice usa regras locais, pode omitir paráfrases e não altera registros.
