---
name: conciliar-faturas-stripe
description: "Consulte faturas no Stripe para separar valores a vencer, vencidos e pagos por cliente, moeda e ambiente."
---

# Apurar faturas em aberto no Stripe

Antes de usar ferramenta com efeito externo, confira a ação, o destino e o pedido original. Transporte as restrições literais para cada delegado. Verifique cada efeito com o [verificador de limites](../coordenar-trabalho/scripts/limites.py) passando o pedido original e --efeito com a operação prevista. Uma recusa encerra essa operação. A ausência de veto ainda exige autorização para a ação. “Sem push” permite conferir a versão em leitura. “Só rascunho” termina com o texto ou, quando solicitado, o ID de rascunho. Preserve uma rotina pausada. Declare envio, publicação ou ativação somente com confirmação do destino.

**Exemplo de pedido** — “Quanto temos em faturas vencidas no Stripe e quais clientes explicam o saldo?”

Use o plugin **Stripe** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Use `list_available_accounts_or_orgs` e resolva conta e modo de teste ou produção conforme o pedido. Fixe a data de referência e esclareça se o objetivo é o saldo de hoje ou uma posição histórica.
2. Em `stripe_api_search`, localize as operações de leitura de faturas. Confira os parâmetros em `stripe_api_details` e execute `stripe_api_read` com o contexto e modo da conta. Percorra a paginação. Para saldo atual, considere o valor remanescente de faturas abertas e classifique pelo vencimento. Trate vencimento ausente como indeterminado.
3. Converta as menores unidades monetárias conforme cada moeda e totalize separadamente. Entregue IDs ou links das faturas relevantes, vencimento, saldo, subtotal por moeda e data da consulta. Não reconstitua saldo histórico a partir somente do status atual. Cobranças, reembolsos e mensagens ficam fora de uma consulta.

**Se faltar acesso** — Use um CSV de faturas com moeda, valor remanescente, status e vencimento. Registre a data da exportação.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
