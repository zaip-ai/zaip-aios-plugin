---
name: destravar-fila
description: "Recupere consumo interrompido após distinguir pausa, limitação, dependência, perda de lock e indisponibilidade."
---

# Diagnosticar e liberar fila travada

1. Execute o diagnóstico de analisar-filas. Confirme que há trabalho elegível, consumidor esperado e autorização de operação nesse ambiente. Não reative uma pausa intencional, reserva, janela fechada ou consumidor em modo paralelo.
2. Diferencie pausa global de pausa local. Para delayed confira relógio e prazo. Em waiting-children identifique dependência. Confira rate limit, concorrência, heartbeat, CPU, renovação do lock, Redis e rede. Stalled é sinal de recuperação e possível repetição, não permissão para apagar locks.
3. Com causa confirmada e correção autorizada, registre contagem inicial e plano de retorno. Corrija a dependência ou o worker pelo controlador dono. Retome somente a pausa confirmada no escopo certo. Nunca apague chaves Redis, force conclusão, limpe fila ou reinicie a stack inteira.
4. Verifique um job elegível, ledger e efeito único. Observe idade e vazão em duas janelas. Em duplicidade ou piora, interrompa e siga o plano de contenção autorizado. Se precisar repetir um job, use reagendar-retry-manual à parte.

[Stalled](https://docs.bullmq.io/guide/jobs/stalled)

**Use quando pedirem** “Libere a fila travada sem duplicar jobs”. Para só investigar a fila use analisar-filas.
