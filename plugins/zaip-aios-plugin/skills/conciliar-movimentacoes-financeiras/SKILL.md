---
name: conciliar-movimentacoes-financeiras
description: "Compare contas a receber ou pagar com extratos e repasses. Explique taxas, diferenças, liquidações parciais e movimentos sem vínculo."
---

# Conciliar movimentações financeiras

Fixe conta, período, moeda, saldo inicial e final. Leia os lançamentos do extrato, títulos internos e o demonstrativo de taxas e repasses. Use IDs de transação ou lote como chave. Valor e data iguais isoladamente não identificam uma correspondência.

Para um repasse agregado, some os recebimentos brutos identificados, desconte as taxas documentadas e considere estornos e ajustes com seus sinais. Compare o líquido calculado com o depósito. Em liquidação parcial, deixe o restante em aberto. Isole transferências entre contas próprias para evitar receita em dobro.

Mantenha uma linha por vínculo entre título, parcela, transação, lote e movimento bancário, com valor alocado e datas de vencimento, baixa e crédito. Confira que a soma alocada não excede o documento em nenhuma ponta. Separe o montante liquidado pelo cliente do montante já disponível no banco. Na antecipação, retire a parcela do calendário futuro e evidencie o custo uma única vez.

Preserve o evento original e cada estorno, inclusive parcial ou em outro mês. Se a fonte trouxer o histórico de estados, conte cada evento financeiro uma vez usando provedor, conta e ID do evento. Exemplo com duas parcelas recebidas de R$ 500, taxa de R$ 30 e estorno de R$ 100 no mesmo lote resulta em depósito de R$ 870. Um crédito de R$ 860 deixa residual de menos R$ 10 pelo critério observado menos esperado.

Entregue por moeda o total conciliado, o residual com sinal e as exceções com IDs e fontes. Confira a variação do saldo contra o extrato completo. Se houver dois títulos possíveis, marque o movimento como ambíguo e peça o comprovante. Encaminhe divergências a Ivo, sem lançar ajuste para forçar fechamento.

Para investigar a origem comercial do saldo, siga o [cruzamento de vendas](../cruzar-vendas-competencia-e-caixa/SKILL.md). Use apenas dados autorizados em leitura e restrinja a entrega ao diagnóstico interno.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
