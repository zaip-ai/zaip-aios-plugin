# Atribuição conservadora por pedido

Execute `python -B scripts/atribuir.py` na pasta da skill. Forneça uma lista JSON na entrada padrão. Use uma empresa, moeda e janela por execução. Cada linha indica um sinal elegível de um pedido já liquidado, com valores consolidados por pedido em centavos. Use o mesmo total e o mesmo estorno acumulado em todas as linhas desse pedido. Separe fontes no ID caso haja colisões.

```json
[
  {"pedido":"P1","criador":"A","sinal":"link","total":12000,"estorno":2000},
  {"pedido":"P1","criador":"A","sinal":"cupom","total":12000,"estorno":2000}
]
```

O exemplo resulta em uma compra de 10000 centavos após estorno. Inclua uma linha com `criador` igual a `null` e `sinal` igual a `ausente` para cada pedido sem sinal. Use IDs pseudônimos. Descarte sinais inelegíveis antes da execução. O programa agrupa múltiplos criadores em disputa e separa estornos totais das compras válidas. Confira a soma das categorias com o financeiro. O programa não resolve prioridade contratual, incremento, número de clientes nem disputas com outros canais.
