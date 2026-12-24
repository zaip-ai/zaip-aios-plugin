# Garantias da fila

Use `python -B .agents/tools/zaip.py task_queue` com os comandos abaixo.

- Localize a fonte com `mapa --area NOME`. Antes do registro, identifique a jornada e confirme escopo autorizado, ID, critérios, dependências e revisão da spec, se houver. Só marque a spec aprovada com aprovação explícita.
- Consulte `regras --nivel Lite` para ajuste delimitado, `Default` para trabalho usual ou `Critical` para alto risco. Declare cada `--sinal`. Para a tarefa existente use `regras ID`. Veja as garantias integrais em `regras --completo`.
- Em `decidir`, use `--somente-task` ou identifique a mudança de regra aprovada. Assuma uma tarefa pronta por vez com o executor real. Retome pelo mesmo ID.
- Comprove cada critério na revisão e no ambiente autorizados. Critical exige revisão independente. O padrão é local. Nunca publique para obter prova. Registre resultado, referências e lacunas. Se falhar, bloqueie com motivo e próximo passo.
- Se a gravação ficar parcial, corrija e use `reconciliar ID`. Só anuncie conclusão após conferir `recibo ID`. Exemplos em `.agents/zaip-aios/guide/queue.md`.
