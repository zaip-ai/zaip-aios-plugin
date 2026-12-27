---
name: reagendar-retry-manual
description: "Prepare ou execute uma tentativa individual imediata ou futura com reconciliação, idempotência e confirmação."
---

# Reagendar retry manual de um job

1. Leia projeto, ambiente, conta, fila, ID original e estado atual no motor e no ledger. Confira autorização para o efeito, limite manual, causa corrigida e provedor. Confirme que não houve sucesso nem outra tentativa ativa, automática ou agendada. Efeito incerto, especialmente cobrança ou envio, exige conciliação. Em dúvida pare.
2. Para “daqui a” ou horário local confirme fuso, data e UTC. Confira validade e horário de verão. Para simulação use o [avaliador local](./scripts/avaliar_retry.py) com dados sintéticos. Ele não toca a fila nem concede autorização.
3. Na escrita autorizada use a operação suportada pela versão e pelo controlador do projeto. Releia estado e reserve a mesma chave de operação de forma atômica. Um failed elegível pode ter retry imediato. Para data futura use agendamento durável deduplicado. Em delayed altere apenas a espera existente se permitido. Não resete contadores nem crie outro job de negócio. Na DLQ siga o contrato de retorno.
4. Registre operador, motivo, revisão, horário, IDs e chave de efeito original. Após timeout confira a reserva antes de repetir. Sem mecanismo seguro entregue prévia. Verifique o próximo horário, o consumo e o efeito separadamente. Agendado não significa concluído. Cancele só a tentativa pendente autorizada.

[Retry](https://docs.bullmq.io/guide/jobs/retrying-job) · [Jobs atrasados](https://docs.bullmq.io/guide/jobs/delayed)

Execute python -B scripts/avaliar_retry.py na pasta da skill com este exemplo de JSON por stdin. Troque agora por data ISO com fuso para simular horário futuro. A saída é apenas uma prévia.

```json
{"estado":"failed","efeito":"ausente","corrigido":true,"reservado":false,"autorizado":true,"mesmo_escopo":true,"idempotente":true,"restantes":1,"quando":"agora"}
```

**Use quando pedirem** “Agende outro retry manual do job amanhã às 10h”. Para mudar o padrão automático use configurar-retries-filas.
