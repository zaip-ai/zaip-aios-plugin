# Uma rodada por objetivo

Ana coordena a campanha. Vendas valida elegibilidade, Manu cuida da experiência, Rafa das integrações, Clara da entrega e John de custos e margem. Dave decide mudanças estratégicas. Esses papéis não concedem acesso. Leia as [restrições](./controls.md) e o [procedimento de reserva](./runbook.md). Não agende automaticamente.

## O que dispara a revisão

- Use filtros determinísticos da integração para supressão, deduplicação e paradas. Um evento já disponível no provedor é um sinal a conferir na fonte. Não presuma webhook, entrega imediata ou infraestrutura nova.
- Na rotina nativa leia só o delta desde a última rodada, com pequena sobreposição por ID para atrasos. Comece pela menor frequência que atenda o prazo. Verifique compatibilidade, fuso, custo por chamada e cobertura no cliente. Não simule monitoramento contínuo.
- Na revisão estratégica compare contribuição e capacidade com o prazo. Use as faixas aprovadas de preço e margem. Só solicite ampliação financeira necessária. Bloqueie obrigações e exceções não delegadas. Preserve o trabalho independente que continuar autorizado.

## Preparação

Use uma definição por efeito, com ID próprio. Além dos campos do procedimento, preencha por exemplo `"campaign":"launch-june","campaign_budget":30000,"min_margin_bps":2000,"brand":"shop","voice":"guide-v1","identity":"shop-agent"`. São centavos e pontos-base, aqui 20% de margem mínima. Use o mesmo ID de campanha, meta, moeda, conta, margem e teto total em todas as suas regras. Especifique o objeto e a alteração em `scope`. Para `HOUR_run-ads` um exemplo de autorização limitada seria `"actions":{"pausar-anuncios-deficitarios":0},"containment_only":true`. Para marketing marque `requires_marketing` como verdadeiro. Sem aprovação, mantenha a regra desabilitada e sem efeitos. Os 15 modelos de análise não aceitam efeitos nem no modo Autonomous.

## Retomar, decidir e verificar

1. Rode `operation.py check` e `campaign.py show`, ambos com `--project RAIZ --id ID --pin HASH`. Confira o alvo vigente, a última revisão e os recibos. Sem meta válida, pare e sinalize. O [estado compacto](./continuity.md) usa um histórico local indexado por campanha. Use `history` para consultar uma versão anterior por ID. Nunca altere a política para compensar o atraso da meta. Antes de agir, concilie qualquer pendência no destino.
2. Escolha a melhor mudança por contribuição, urgência, risco e dependências. Use `campaign.py step` com os mesmos parâmetros e JSON por stdin. Exemplo fictício de contenção já autorizada

```json
{"revision":0,"event":"sensor-38","signal":"checkout indisponível","source":"probe-38","owner":"Ana","decision":"pausar conjunto com falha","next":"conferir pausa e recuperação","changed":true,"dependencies":[],"capacity_ok":true,"critical":true,"containment":true,"account":"shop","destination":"ad-set-43","brand":"shop","voice":"guide-v1","identity":"shop-agent","margin_bps":2400,"amount":0,"action":"pausar-anuncios-deficitarios","business_key":"pause-set-43-outage-38"}
```

3. Use a revisão lida e um ID de observação novo, sem dados pessoais. Envie `marketing` ou `experiment` com os [campos da triagem](./calculations.md) sempre que aplicável. Registre dependências, responsáveis e IDs de testes. Sem margem comprovada não invente valor. Marque `outside_mandate` em qualquer desvio. Se `escalation` for verdadeiro, encaminhe a exceção ao responsável pelo meio autorizado. Em incidente crítico só cabe contenção reversível expressamente prevista. Aguarde decisão para qualquer ampliação.
4. Só `verify-and-reserve` permite prosseguir. Valide os termos originais, execute `reserve` com `event` igual a `business_key` e os mesmos campos aprovados. Reconfira meta, disponibilidade e permissões imediatamente antes de uma única chamada pelo [executor protegido](./governance.md). Se mudou algo, interrompa e concilie. Nos demais resultados aguarde, preserve o controle, investigue ou escale conforme indicado. Não repita efeitos incertos.
5. Releia o objeto no destino e use `settle` com a prova. Registre o custo efetivo e o prazo de avaliação via `record` conforme continuity.md. Registre novo `step` sem ação com revisão atual, novo evento, sinal observado, decisão, responsável, fonte e próxima verificação. Sem evidência mantenha a reserva e informe a pendência. Use `status` igual a `closed` ao concluir, `stopped` para encerrar ou `paused` para suspender. Desative também o agendamento quando aplicável. Retomar uma pausa exige nova aprovação. Nunca crie ciclos de execução dentro da rodada.

## Análise local por stdin

- `campaign.py opportunities` recebe uma lista com `id`, `eligible`, contribuição incremental esperada antes do custo da ação (`contribution`), `cost`, `confidence_bps`, `saturation_bps`, `days` e `hours`. Ordena pelo ganho líquido ponderado por confiança e público ainda disponível, dividido por prazo e esforço. Rankeie apenas bases elegíveis. Documente premissas e fontes.
- `campaign.py audit` recebe `account`, `currency`, `statement` (líquido de estornos), `payments` com `provider`, `account`, `transaction`, `currency`, `paid`, `refunded` e `costs` com `ai`, `messages`, `production`, `ads`, `delivery` e `fees`. Use valores inteiros na mesma unidade mínima. Concilie IDs equivalentes entre provedores antes de importar. Pare se `reconciled` for falso. Separe atribuições sobrepostas e não declare incremento sem contrafactual. Complete com recibos, falhas, tempo, intervenções e qualidade.
