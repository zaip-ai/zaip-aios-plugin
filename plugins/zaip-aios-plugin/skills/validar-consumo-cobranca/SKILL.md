---
name: validar-consumo-cobranca
description: "Valide consumo, franquias, créditos, limites, excedentes e estornos por funcionalidade. Separe faturamento próprio das vendas dos clientes aos compradores em testes fictícios, sem cobrança real."
---

# Validar consumo e cobrança por funcionalidade

Obtenha o contrato vigente de plano, produto, funcionalidade, unidade, período, fuso, regra de arredondamento e momento do débito. Confirme ordem de uso de franquia e créditos, expiração e tratamento de falha. Se faltar regra, marque o cálculo dependente como pendente. Para investigar fatura real use a conciliação do provedor autorizado.

1. Use duas contas sintéticas, relógio controlado, livro de lançamentos descartável e simulador local do provedor sem credenciais ou rede. Mantenha separados direito de uso, consumo medido, valor faturável e recebimento. Confira [permissões](../validar-permissoes-produto/SKILL.md) antes de consumir.
2. Calcule o esperado independentemente do código avaliado. Use unidades inteiras para créditos e moeda na precisão contratada. Teste abaixo, no limite e acima da franquia, renovação, saldo insuficiente e funcionalidade desabilitada. Exemplo fictício com duas unidades incluídas e excedente de 30 centavos por unidade. Três usos válidos custam 30 centavos.
3. Reenvie o mesmo evento com ID estável e simule concorrência, confirmação tardia, cancelamento, falha antes e depois do débito e estorno repetido. Confira um único efeito por operação. Preserve o original e o lançamento compensatório vinculados. Verifique se outro produto ou conta com o mesmo ID local permanece independente.
4. Reconcilie por conta, produto, funcionalidade e ciclo os eventos elegíveis, saldos inicial e final, débitos, devoluções, excedentes e totais da fatura simulada. Explique a primeira diferença.

## Separar faturamento próprio e vendas dos clientes

Identifique quem vende, quem paga e quem recebe em cada fluxo. Separe a fatura da plataforma para a conta contratante dos pedidos que essa conta vende aos compradores. Reconcilie os dois conjuntos por conta, origem, fluxo e operação. Um pedido pode gerar consumo conforme o contrato. Lance apenas a tarifa aplicável na fatura própria e vincule-a ao evento de origem. Para conferir os limites entre fontes, [audite as fronteiras de dados](../auditar-fronteiras-dados/SKILL.md).

Exemplo fictício sem devolução da tarifa no estorno da venda. Os dois fluxos usam o ID local 7. A repetição da tarifa não gera novo débito. O saldo das vendas termina em zero e a fatura própria permanece em 30 centavos.

| Fluxo | Operação | Evento | Centavos |
| --- | --- | --- | --- |
| Venda | 7 | Pagamento | 5000 |
| Plataforma | 7 | Tarifa | 30 |
| Plataforma | 7 | Tarifa | 30 |
| Venda | 7 | Estorno | -5000 |

Entregue matriz de eventos e valores previstos e observados. Bloqueie duplicidade, saldo indevido ou cruzamento de contas. Não faça cobrança, estorno, ajuste de saldo ou alteração de plano real.
