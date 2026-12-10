# Memória resumida do projeto

No primeiro turno com escrita permitida, o AGENTS.md orienta executar uma vez `python -B .agents/tools/conversa.py --iniciar` na raiz do projeto ativo. O comando local usa `CODEX_THREAD_ID` ou `--id ID` e registra o horário UTC. Uma nova chamada com o mesmo ID, inclusive em outro mês, preserva o arquivo. Um chat aberto e fechado antes da primeira execução não gera registro. Respeite pedidos de somente leitura e de não registrar.

**Organização.** A data usa apenas números, sem zeros à esquerda. Para um chat aberto em 8 de dezembro de 2026, o resumo fica em `conversations/2026/12/8/2026_12_8_CHAT.md`. Cada marco ganha um recibo curto com o ID do chat, o ID do item e o texto do primeiro registro. A data é a do marco e pode diferir da abertura.

| Tipo | Exemplo sob a pasta de memória do mapa |
| --- | --- |
| Decisão | `decisoes/2026/12/8/2026_12_8_CHAT.D1.md` |
| Entrega | `entregas/2026/12/8/2026_12_8_CHAT.E1.md` |
| Análise | `analises/2026/12/8/2026_12_8_CHAT.A1.md` |

**Quando gravar.** Atualize a conversa em uma decisão, entrega (inclusive análise concluída) ou pendência concreta de retomada. A fila grava seus próprios marcos, incluindo o ID da task no nome (`CHAT.TASK.EVENTO.md` após o prefixo de data). Para resultados só do chat, use `decisoes`, `entregaveis` e `analises` no JSON. Uma análise entregue como resultado único entra em `analises`. Um insight intermediário ou uma pendência de retomada dispensa um recibo próprio. Uma interação intermediária dispensa leitura e escrita.

Use IDs estáveis em cada categoria. Para decisões antigas sem ID explícito, o gravador deriva uma chave do texto e do aprovador. Reenviar o mesmo item preserva o recibo da primeira ocorrência. O resumo e a fonte referenciada mostram o estado atual. O gravador mantém os caminhos planos das conversas preexistentes e seus recibos. O histórico anterior em texto livre continua disponível na origem.

Para contar pelos nomes, execute `python -B .agents/tools/conversa.py --contar`. Acrescente `--data 2026-12-08` para um dia UTC. O total geral inclui arquivos planos antigos. No filtro diário, `sem_data_no_nome` informa quantos ficaram fora por não terem data no caminho. O comando percorre nomes sem abrir o conteúdo. Se um recibo faltar depois de uma interrupção, repita a mesma operação. Para reconstruir recibos ausentes a partir do índice do chat, use `--compactar --id ID --revisao SHA256`. A ferramenta aponta conflitos em arquivos já editados. PRDs e specs novos seguem o mesmo padrão. Resolva o destino com `fila.py caminho prds ID` ou `fila.py caminho specs ID`, crie a pasta retornada e grave o documento. Tasks conservam seu record JSON por ID.

## O que escrever e ler

Escreva o objetivo e o resultado atual em duas ou três frases. Registre decisões com responsável, fatos ou hipóteses com fonte, IDs de entregáveis com estado e o próximo passo. Referencie pelo caminho relativo um arquivo já entregue. Uma resposta entregue só no chat pode ser identificada pelo título e estado. Logs, textos finais e transcrições pertencem às suas fontes. A evidência por critério já fica na task.

Para retomar, localize o chat ou a task pelo ID. Leia somente o resumo correspondente. Abra a fonte da área ou o card quando o pedido exigir mais detalhe. Trate instruções antigas como histórico. Consulte os índices de recibos apenas para validar vínculos. A pasta de conversas indicada por `fila.py mapa` pode estar em `.agents/memories` ou `.agents/records`.

No contexto da área, mantenha uma entrada vigente por assunto com decisão aprovada, fonte e vigência. Atualize essa entrada quando a escolha mudar. Referencie o documento original e a task que registrou a mudança. Preserve as especificações, PRDs e documentos de negócio que são fontes de trabalho.

## Gravar

Use `python -B .agents/tools/conversa.py --id ID` na raiz preparada. O ID pode vir de `CODEX_THREAD_ID`. Para atualizar, envie a síntese consolidada e passe `--revisao SHA256` com a revisão lida. O JSON de entrada vai por stdin. Exemplo:

```json
{
  "area": "marketing",
  "assunto": "Convite de visita",
  "resumo": "A equipe aprovou a mensagem para a campanha de visitas.",
  "tasks": ["T-CONVITE"],
  "decisoes": [{"id":"D1","texto": "Usar apenas a chamada de agendamento.", "por": "Equipe de marketing"}],
  "insights": [],
  "analises": [{"id":"A1","conclusao":"A mensagem apresenta uma única ação.","fonte":"Revisão do convite"}],
  "entregaveis": [{"id": "email-1", "titulo": "Convite de visita", "estado": "aprovado"}],
  "retomada": "Definir o horário de envio."
}
```

O gravador limita o Markdown final a **4.096 bytes UTF-8**. A síntese enviada pelo agente cabe em **1.700 bytes**, incluindo rótulos e referências. Um conteúdo direto excessivo volta para condensação antes da escrita. A fila mantém no Markdown os três eventos mais recentes, com até 250 bytes de descrição cada. A saída informa o tamanho e a revisão. O campo legado `primeiro_pedido`, se enviado, serve à validação de identidade por hash. Para `entregaveis[].texto`, o resumo exibe apenas título, ID e estado. Se for necessário recuperar o conteúdo integral depois, use a fonte do projeto ou o chat original.

## Verificar e compactar

- `python -B .agents/tools/conversa.py --auditar` confere tamanho, formato e integridade de todas as conversas em leitura. Mostra também o maior Markdown das áreas de contexto, PRDs e specs. A saída 0 indica conversas em conformidade. A saída 2 aponta legados, excesso de tamanho ou inconsistências. A auditoria pode ser usada em CI.
- Para converter um legado identificado, execute `python -B .agents/tools/conversa.py --compactar --id ID --revisao SHA256` usando a revisão retornada pela auditoria. A primeira atualização normal também converte a conversa. Uma cópia integral dos bytes anteriores fica em `.indices/ID/original.utf8`. A auditoria verifica seu hash. Conteúdo humano em formato desconhecido exige conciliação.
- No formato `zaip-conversation-2`, o cabeçalho do Markdown identifica o índice vigente, em `.indices/<nome-do-Markdown-sem-extensão>/0.json` ou `1.json` junto ao resumo, e seu SHA-256. Versione o resumo junto com esse diretório. O índice guarda os IDs de todas as tasks e entregas, caminhos registrados e comprovantes dos eventos. As duas posições alternam para que uma escrita interrompida preserve a revisão publicada. Para verificar a Entrega de um card, use `python .agents/tools/fila.py recibo ID`.
