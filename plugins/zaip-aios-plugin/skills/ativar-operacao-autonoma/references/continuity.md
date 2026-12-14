# Continuidade de campanha entre chats

Use o mesmo projeto físico e a mesma empresa, conta, moeda, campanha e meta. Cada rotina requer ID e aprovação próprios. As oito funções abaixo compartilham `campaign.py COMANDO --project RAIZ --id ROTINA --pin HASH`, sem carregar outras skills na retomada. Use JSON curto via stdin. Os exemplos são fictícios.

## Alçadas internas

`Advisory` e `Assisted` permitem consultas e confirmação de leitura. Nos modos com escrita, conceda à rotina somente as funções necessárias em `operations`. Use `manage` para decidir sem efeito ou mudar estado, `record` para registrar, `evaluate` para avaliar e `rebuild` para recompor índices. Ações externas continuam restritas por `actions`. O responsável deve coincidir com `owner` da regra. Use definições distintas para `close` de John, `validate` e `learn` de Gabi e `tomorrow` de Dave. O acesso à pasta e às aprovações deve ser protegido pelo proprietário do projeto.

## Leitura mínima em cada rodada

- **consultar-estado-operacional** e **retomar-operacao-autonoma** usam `show`. Ele já verifica política, definição, revisão e meta. Confira na origem a atualidade e a abrangência dos dados. Leia a próxima ação, mudanças desde o último aceite, alertas, pendências, último fechamento e capacidade. Um alerta exige revisão. Se faltar a fonte, não execute a ação dependente. Em `stop` ou efeito incerto consulte o detalhe, concilie ou escale. Sem novidades, encerre. Não copie contexto, catálogo ou logs para o chat.
- Depois de tratar as mudanças, use `ack` com `revision` e `version` observadas. Uma revisão concorrente exige releitura. Não confirme sem processar as alterações. Se houver mais de quatro, use `history` com `after` igual ao último cursor e avance até esgotar. Aplique o [fluxo de execução](./campaign.md) para qualquer efeito. Nenhuma função agenda, autoriza ou envia.
- **registrar-acao-operacional** usa `record` apenas em mudança relevante. Informe `revision` corrente em toda escrita, `event` único, `subject` estável e IDs curtos em inglês. O instante, a versão da meta, o escopo e a rotina vêm do verificador. Exemplo

```json
{"revision":4,"kind":"action","event":"trial-start","subject":"trial-1","owner":"Ana","experiment":"ab-01","decision":"round-4","action":"compare","internal":true,"reason":"CTR baixo","proof":"report-4","actual_cost":0,"expected":"aumentar CTR","due":"2026-12-16T09:00:00-03:00","next":"avaliar duas capas"}
```

Use `internal` só para trabalho interno. Para efeitos externos vincule `receipt` ao hash confirmado da reserva e `action` à mesma skill. Mantenha `actual_cost` ausente até comprovar. Não some o custo operacional outra vez no fechamento. Registre falha, reversão e bloqueio como `failure`, `reversal` e `block` com ID próprio, `pending` para a pendência relacionada e `critical` quando aplicável. Incidentes críticos exigem tratamento imediato. Não sobrescreva uma ação em avaliação.
- **avaliar-resultado-acao** usa `evaluate` com novo evento, mesmo `subject`, responsável, motivo, prova, próximo passo, `result` e `mature:true` somente com janela encerrada e evidência suficiente. Use `record` com ID separado para `observation`, `hypothesis` (inclua prazo e expectativa) ou `attribution`. **consolidar-aprendizado-operacional** usa `learn` no ID avaliado com nova prova, resultado e `validated_by:"Gabi"` após validação real. Uma associação não comprova causalidade.

## Fechar e planejar sem dupla contagem

Configure `close_time` local (por exemplo `08:00`), fuso IANA com base disponível no Python ou deslocamento fixo explícito como `UTC-03:00` quando adequado, `money_unit` igual à moeda e `minor_units` por unidade (100 para BRL). Não improvise fuso. Use meta com início à meia-noite local, fim exclusivo e métrica `sales`, `recognized`, `received` ou `contribution`. Para iniciar o acompanhamento mais tarde use `tracking_start` YYYY-MM-DD. Sem série completa não extrapole. O corte financeiro é local e os tetos de gasto permanecem em UTC.

- **consolidar-resultados-diarios** usa `close` para o dia anterior. John concilia IDs únicos com `audit`, confere o extrato e a competência de reconhecimento. Gabi valida o recorte e a completude. Fotografia diária de uma conta e campanha, valores em unidades mínimas exceto contagem de vendas e capacidade restante em unidades

```json
{"revision":5,"event":"day-14-v1","day":"2026-12-14","cutoff":"2026-12-15T00:00:00-03:00","source":"payments","proof":"close-14-v1","owner":"John","account":"shop","currency":"BRL","sales":3,"recognized":30000,"received":25000,"refunds":1000,"statement":24000,"fees":500,"ads":3000,"ai":100,"messages":100,"other":200,"capacity":8,"validated_by":"Gabi","complete":true}
```

Para mostrar a origem da receita no painel, inclua no fechamento os campos opcionais `"by_channel":{"Instagram":18000,"YouTube":12000}` e `"by_product":{"Curso":20000,"Mentoria":10000}`. Cada divisão descreve os mesmos 30000 centavos reconhecidos no exemplo. Use nomes curtos e estáveis, sem dados pessoais. Atribua cada venda uma só vez por divisão. Cada soma pode ser parcial. O painel agrupa a diferença como origem não informada. Sem dados, omita a divisão. Não deduza o canal pelo meio de pagamento. Gabi deve conferir as atribuições antes de validar.

Para um fechamento definitivo, Gabi confere as fontes e usa `validate` com `revision` atual, `proof` da verificação e `proposal` contendo exatamente o JSON de fechamento de John. Só então John executa `close` com a mesma proposta. Alterações exigem nova validação. Qualquer retificação invalida o plano anterior. Após o fim da meta, com política vigente, mantenha consulta, validação, fechamento do período, avaliações e auditoria. O próximo ciclo de execução exige meta válida.

Use `recognized` antes de estornos, `statement` para recebimentos líquidos de estornos antes de taxas. Sem fonte, omita valores desconhecidos e marque `complete:false`. Não invente zeros. Para correção use outro evento, prova nova e `replaces` com a prova anterior. Só a última versão definitiva por dia entra em `summary`. Leia diário, semana ISO, mês, acumulado, margem, saldo, ritmo, projeção linear e desvio. Reponha dias ausentes antes de extrapolar. Projeção não garante receita.
- **planejar-proximo-dia** usa `tomorrow` com `owner:"Dave"`, `assignee`, `due`, `proof` do último fechamento, `revision`, `subject`, `event`, `reason` e `next`. Escolha prioridade de conciliação, recuperação, manutenção ou revisão conforme saldo, capacidade e prazo. Cada área recupera o plano em `show`. Revise prioridades em mudança de meta ou retificação. Sem alçada, só proponha.

## Histórico e recuperação

**auditar-continuidade-operacional** usa `integrity` para comparar o estado com o diário e contar reservas em aberto. `rebuild` recompõe índices atuais a partir do histórico íntegro. Preserve juntos o banco local `.local/zaip-aios/operations/history.sqlite3` com a operação ociosa, os recibos e as fontes oficiais. Uma cópia sem o banco não recupera o histórico. Não publique esses arquivos. SQLite é biblioteca local do Python. A partição lógica é por escopo e mês de registro, com índices por sequência, evento e assunto.

Use `history` com `{"subject":"trial-1","fields":["event","kind","result","proof"],"limit":3}`. Filtros opcionais incluem `period` (YYYY-MM), `routine`, `version`, `event` e `kind`. Use `goal` em fields para uma meta histórica, `open:true` para itens pendentes ou `pending_receipts:true` para reservas. Avance com `after` pela sequência ou último hash. Até 30 itens. `context_budget` limita a soma dos retornos operacionais de campanha por rotina, em janelas de `round_minutes` a partir da primeira consulta (15 minutos por padrão). Use uma janela compatível com a frequência e um orçamento suficiente para uma rodada completa. O padrão é 1.800, mínimo 320, com cobrança conservadora de um por byte UTF-8. `--remaining` só reduz o limite. Ao esgotar, pare e não confirme a leitura. A conciliação de uma reserva prévia continua disponível. As instruções do host, erros, simulações avulsas e chamadas de conectores têm custos separados.

Guarde junto ao banco o marco independente `.agents/policies/operations-checkpoint.json`. Se faltar um dos arquivos ou as revisões divergirem, interrompa a operação e restaure uma cópia coerente com rotinas paradas. Confira `integrity` e concilie pendências no provedor. Não remova o marco para criar uma base nova. Se toda a pasta for perdida, a recuperação dependerá da cópia externa.

No Windows sem tzdata, `America/Sao_Paulo` usa UTC−03:00 fixo, explicitado na prévia. Para períodos com horário de verão ou outras mudanças, use uma base IANA atualizada. Outros fusos indisponíveis exigem confirmação do deslocamento correto.
