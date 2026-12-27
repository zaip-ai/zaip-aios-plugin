# Garantias da fila

Use `python -B .agents/tools/zaip.py`. Antes de registrar, confira AGENTS.md, `task_queue mapa --area NOME` e autorização. Inicie `conversation --iniciar` uma vez.

1. Confira `jornadas listar --buscar TERMO`, vínculo ou avulsa, escopo, aceite, dependências e revisão da spec. Aprovação da spec é explícita. Acordos de reunião geram rascunhos.
2. Em `task_queue`, consulte `regras --nivel Lite` para ajuste delimitado, Default para usual ou Critical para alto risco. Declare os sinais ao criar. Para existente use `regras ID`. Detalhes em `regras --completo`.
3. `refinar` exige revisão humana. Backlog não autoriza executar. Em `decidir` use `--somente-task` ou identifique a regra aprovada. Siga `guia fila`. Assuma um ID pronto por executor. Retome pelo ID.
4. Comprove cada critério na revisão e ambiente autorizados. Critical exige revisão independente. Padrão local, sem publicar para obter prova. Registre resultados, fontes e lacunas. Bloqueie falhas com motivo e próximo passo. Corrija gravação parcial e use `reconciliar ID`. Só conclua após conferir `recibo ID`.
