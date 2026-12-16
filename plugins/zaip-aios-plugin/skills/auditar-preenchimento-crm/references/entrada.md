# Conferência local de campos

Execute `python -B scripts/auditar.py` na pasta da skill e forneça uma lista JSON pela entrada padrão. Use uma empresa por execução, sem nomes. Exemplo fictício de uma obrigação vencida de preenchimento do motivo de perda em uma passagem pela etapa.

```json
[{"passagem":"O1-2","etapa":"perda","responsavel":"V1","campo":"motivo","aplicavel":true,"vencido":true,"preenchido":false,"valido":false,"pontual":false,"evidencia":"erro_sincronizacao"}]
```

Use um ID único para cada passagem de uma oportunidade por uma etapa. Informe o responsável histórico ou `desconhecido`. Repetições do mesmo campo na mesma passagem exigem conciliação prévia. Use booleanos para as cinco verificações. Para obrigações avaliáveis, marque `pontual` como `null` se a data de registro for desconhecida. Um campo vencido ainda vazio é impontual. Exclua lacunas de acesso antes da execução e divulgue a cobertura.

Por falha informe em `evidencia` um dos códigos abaixo, somente após investigar a fonte. Para casos sem falha use `inconclusiva`.

- `erro_sincronizacao` exige valor de origem e erro confirmado no destino.
- `campo_indisponivel` exige evidência de configuração ou permissão impeditiva.
- `omissao_confirmada` exige histórico manual, acesso e responsabilidade comprovados.
- `inconclusiva` cobre as demais situações, inclusive sinais conflitantes.

O utilitário agrega os sinais já verificados e devolve numerador e denominador de cada indicador. Denominador zero significa medida indisponível. As causas descrevem campos com falha, sem atribuir culpa ao dono da oportunidade.
