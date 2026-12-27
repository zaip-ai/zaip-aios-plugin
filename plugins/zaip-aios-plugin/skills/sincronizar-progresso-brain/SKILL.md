---
name: sincronizar-progresso-brain
description: "Reconcilie memórias, marcos, decisões e contexto entre o Brain coordenador e o repositório executor sem duplicar trabalho."
---

# Registrar progresso no Brain e no projeto executor

1. Confira autorização de leitura e gravação separada em cada raiz. Em consulta, compare e reporte lacunas sem escrever. Use uma chave estável com projeto central, jornada, cartão central, projeto executor, tarefa local, tipo, evento e revisão da fonte. Exemplo fictício — Brain/J1/C2 | Portal/T8 | entrega/E7/R3. Confira identidade da empresa e limites de compartilhamento.
2. Primeiro confirme o fato no executor. Use a fila local e confira task_queue recibo ID para entrega concluída. Para progresso parcial use a memória da conversa ou o marco real, nunca um recibo inventado. Registre com registrar-conversa a síntese permitida e a referência central. Confira a releitura pelo ID.
3. No Brain, consulte o cartão e a memória central por chave. Via registrar-conversa registre a chave, revisão, estado observado, prova autorizada, bloqueio e próximo passo. Use apenas IDs locais nos vínculos estruturados. No resumo cite referências externas mínimas. Vincule a volta pela mesma chave no executor. Releia ambos os registros. Um relato sem prova fica a conferir.
4. Se necessário, use registrar-decisao em cada escopo autorizado distinguindo proposta de aprovação. Para fatos duráveis confirmados use registrar-conhecimento com referência à fonte e revisão. Regra exige gerenciar-regras e confirmação humana própria. Preserve uma origem responsável. Não replique automaticamente dados privados, regras, autoridade ou decisões entre projetos.
5. Mesma chave e conteúdo confirmado nas duas raízes dispensam escrita. Falha parcial deixa pendente apenas o lado ausente. Antes da retomada releia IDs e revisões. Em divergência ou evento atrasado preserve o histórico e suspenda atualização conflitante. Feche a coordenação só após testar os critérios centrais. Informe os dois estados e o que falta.

**Use quando pedirem** “Salve o progresso no Brain e no repositório executor”. Para iniciar uma execução em outro chat use coordenar-chats-projetos.
