# Conferência de caixa em centavos

Na pasta da skill, com Python 3.10 ou mais recente, rode o [utilitário local](../scripts/caixa.py) com a [base fictícia](../assets/exemplo.json). O programa só lê o arquivo indicado e imprime JSON.

```sh
python -B scripts/caixa.py assets/exemplo.json
```

## Preparar uma base

Use uma empresa e uma moeda por arquivo. Trabalhe com números inteiros em centavos, positivos para receitas ou entradas e negativos para despesas ou saídas. Informe o saldo livre na abertura de `inicio`, a reserva mínima e o fim do horizonte. Use `null` para saldo ou reserva desconhecidos. Em `lacunas`, liste cada grupo ausente ou sem conciliação. Use uma lista vazia apenas após conferir as fontes. O programa não comprova cobertura nem detecta fatos omitidos.

- Em `competencia`, inclua eventos de resultado reconhecidos até o fechamento de `corte`. Em `caixa`, inclua liquidações até o corte e apenas previsões depois dele, até `fim`. Reclassifique e retire previsões vencidas antes de avançar o corte.
- Cada evento tem ID único dentro da lista, data e valor. Use o mesmo `vinculo` para relacionar reconhecimento, parcelas e estornos, sem repetir a venda. O programa soma por mês com movimento e por vínculo no período. A diferença é competência menos caixa. Não é um cálculo de títulos em aberto.
- Cada cenário substitui data ou valor de eventos futuros da base, por ID. Para simular uma entrada adicional, use um evento futuro de valor zero na base e declare a hipótese no cenário. Um adiamento após o horizonte aparece em `apos_horizonte`.

## Conferir a saída

No exemplo, janeiro apresenta R$ 3.000 de lucro e saída líquida de R$ 7.000. A insuficiência simulada ao fim de janeiro é R$ 2.000. Após a primeira parcela e o estorno, o saldo no corte de fevereiro é R$ 2.500. A reserva de R$ 1.000 está coberta no cenário base até maio. O atraso da segunda parcela esgota o saldo em 20 de março. O pior saldo chega a menos R$ 2.500 em 25 de março, exigindo R$ 3.500 para preservar a reserva.

O cálculo considera o fechamento do corte e de cada dia com movimento futuro. Confira a ordem intradiária à parte. Os meses aproximados usam dias corridos divididos por 30,4375. Prazo `null` indica que o limite não foi atingido até o fim do horizonte. Com pendências, nenhum cenário é produzido. Sem Python, confira manualmente as mesmas contas.
