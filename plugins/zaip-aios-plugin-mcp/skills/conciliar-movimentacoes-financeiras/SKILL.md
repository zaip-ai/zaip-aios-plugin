---
name: conciliar-movimentacoes-financeiras
description: "Compare contas a receber ou pagar com extratos e repasses. Explique taxas, diferenças, liquidações parciais e movimentos sem vínculo."
---

# Conciliar movimentações financeiras

Fixe conta, período, moeda, saldo inicial e final. Leia os lançamentos do extrato, títulos internos e o demonstrativo de taxas e repasses. Use IDs de transação ou lote como chave. Valor e data iguais isoladamente não identificam uma correspondência.

Para um repasse agregado, some os recebimentos brutos identificados, desconte as taxas documentadas e considere estornos e ajustes com seus sinais. Compare o líquido calculado com o depósito. Em liquidação parcial, deixe o restante em aberto. Isole transferências entre contas próprias para evitar receita em dobro.

Entregue por moeda o total conciliado, o residual com sinal e as exceções com IDs e fontes. Confira a variação do saldo contra o extrato completo. Se houver dois títulos possíveis, marque o movimento como ambíguo e peça o comprovante. Encaminhe divergências a Ivo, sem lançar ajuste para forçar fechamento.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
