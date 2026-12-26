# Rotinas no Codex

Os arquivos em `.agents/routines/` descrevem o trabalho. O agendador do Codex controla as execuções. O setup disponibiliza 27 modelos inativos na pasta. A edição Codex CLI tem 15 modelos de análise e preparação, 10 de execução por objetivo e 2 de curadoria. As edições do portal têm 13 de análise e preparação, 4 de diagnóstico comercial local, 8 de execução por objetivo e 2 de curadoria. Nenhum cadastro, inclusive pausado, ocorre no setup ou onboarding.

Consulte `.agents/routines/README.md` para escolher um modelo por finalidade, horário e limites. Ignore o README ao listar, cadastrar ou atualizar rotinas.

Os prefixos `MIN_`, `HOUR_`, `DAY_` e `WEEK_` identificam a frequência sugerida. Os nomes dos arquivos de fábrica, o antigo `process-queue.md` quando for exemplo e o marcador `<!-- zaip:example -->` ficam fora de todos os lotes. Nunca agende um exemplo diretamente. Para aproveitá-lo, prepare uma cópia com nome e ID inéditos sem o marcador, substitua o título e as instruções do modelo, confirme a fonte e os limites e siga o pedido de cadastro. Para simples agendamento de uma rotina da equipe, siga o fluxo abaixo. A configuração de operação autônoma é opcional e independente.

## Modelos de curadoria da 6.1

| Arquivo | Sugestão de horário em America/Sao_Paulo | Limite |
|---|---|---|
| `DAY_review-meetings.md` | Diariamente às 18h | Verificar novidades e mudanças na pasta autorizada. Só gravar sínteses, propostas e rascunhos se o pedido incluir registro. |
| `WEEK_review-pending.md` | Segunda às 09h, com segundo dia opcional | Apresentar as pendências priorizadas ao responsável e aguardar resposta humana. |

Instalar ou atualizar o ZAIP-AIOS apenas copia os modelos ausentes e preserva os arquivos existentes. Não exija que a pessoa escolha uma rotina no onboarding. “Salve o modelo”, “configure o Drive” e “mostre as pendências” não autorizam recorrência. O horário é uma sugestão. Para ativar, a pessoa precisa solicitar o agendamento específico. Por exemplo, “Agende a revisão de pendências para segunda às 9h, horário de São Paulo, só para mim no Codex”. Confirme o que faltar. Use a definição própria, com ID novo, limites e destino definidos. Nunca cadastre o modelo original.

Na cópia de reuniões, consulte `guia drive` e `guia reunioes`. O gatilho começa em `manual` e mudar para `scheduled` não cria o agendamento do host. Na cópia de pendências, consulte `guia curadoria` e alinhe os dias da escala com o horário do Codex ou Dot. A rotina começa desligada. Uma pasta configurada, uma escala ou uma definição salva não comprovam que haja agendamento. A otimização do histórico permanece exclusivamente manual.

## Rotinas da equipe

Quando o usuário pedir gestão recorrente do negócio, consulte a skill `ativar-operacao-autonoma`. Ela oferece uma prévia por rotina. Nunca amplie um pedido pontual para ativar toda a empresa.

| Pedido | Ação esperada |
| --- | --- |
| “Quais rotinas tenho?” | Consultar definições e, se acessível, conferir o estado dos cadastros. |
| “Instale as rotinas deste projeto.” | Cadastrar as elegíveis ausentes como pausadas e preservar as existentes. |
| “Agende o resumo de vendas.” | Criar ou atualizar e ativar a rotina indicada. |
| “Agende todas as rotinas.” | Ativar cada definição elegível no horário e fuso próprios. |
| “Atualize os agendamentos.” | Sincronizar os cadastros existentes mantendo cada estado. Apontar os ausentes. |

## Preparar a definição

Leia os arquivos Markdown diretamente na pasta. Ignore índices, README e links externos ao projeto. Exemplos, rascunhos e modelos ficam de fora. Selecione por ID, arquivo ou título inequívoco e resolva empates antes de agir. Em lote, prossiga com os itens independentes.

Exemplo para `sales-summary.md`, a adaptar e aprovar antes de agendar:

> Resumo de vendas · ID `sales-summary`. Toda segunda às 9h em America/Sao_Paulo. Ler a exportação indicada pela equipe de vendas e resumir os pedidos da semana anterior no chat. Se faltar o arquivo, avisar e encerrar. Não enviar mensagens aos clientes.

## Conferir e agendar

1. Identifique a pasta física e consulte os cadastros no cliente. A identidade é o par projeto e ID. Sem ID declarado, use o nome estável do arquivo sem extensão. Reconcilie renomeações, IDs repetidos e vínculos anteriores. Preserve cadastros de outras pastas e de definições removidas. Se a consulta estiver incompleta, indique a pendência.
2. Confira conta autorizada, fonte, ação, destino, avisos, parada, frequência, fuso e mudanças sazonais. Só ative quando o ambiente admitir o horário e o acesso estiver confirmado. Na instalação pausada, informe verificações pendentes. Evite abrir mensagens ou executar a rotina para testar o cadastro.
3. Em lote, use o [planejador de cadastros](../scripts/planejar_rotinas.py) com `instalar`, `agendar` ou `atualizar`. Ele recebe JSON pela entrada padrão e devolve um plano. Exemplo de item observado no cliente:

```json
[{"id":"sales-summary","estado":"pausada","alterada":true}]
```

Os estados possíveis são `ausente`, `pausada` e `ativa`. Para `<!-- zaip:managed -->` use `conteudo` e deixe fora do lote geral. Só passe `conferida: true` após pedido específico, validação do hash, da meta e da política com `operation.py check`. Passe `arquivo` com o nome observado e `exemplo: true` para modelos identificados pelo conteúdo, mesmo renomeados. Inclua `pendencia` para explicar um impedimento, inclusive conflitos detectados no restante da pasta.

4. Use a ferramenta nativa para aplicar o plano. No prompt, inclua `Rotina ZAIP: sales-summary` com o ID real, a pasta e o caminho da definição. A cada rodada, leia `enabled` em `.agents/zaip-aios/setup.json` e releia a definição. Pare se o projeto estiver desativado, a definição faltar, virar rascunho ou ampliar o escopo. Preserve os limites acordados. Envio, cobrança e alteração externa exigem autorização específica.
5. Releia o cadastro antes e depois de gravar. Preserve campos fora do pedido. Se o resultado for incerto, consulte o agendador antes de repetir. Informe ID, estado confirmado e pendências por rotina. Mostre o próximo disparo apenas se fornecido pelo cliente. A primeira execução só se confirma pelo resultado observado.
