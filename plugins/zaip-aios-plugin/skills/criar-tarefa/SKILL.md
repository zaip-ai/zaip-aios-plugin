---
name: criar-tarefa
description: "Crie um cartão com escopo, critérios de aceite e dependências sem aprovar ou executar."
---

# Criar tarefa em rascunho

Confira a raiz preparada, a empresa e o objetivo. Use python -B .agents/tools/zaip.py jornadas listar --buscar TERMO e consulte o ID no índice antes de gravar. Reutilize o mesmo objetivo confirmado. Se houver conflito de ID ou de revisão, preserve a fonte e esclareça. Sem autorização, apresente apenas a proposta.

Confira task_queue mapa e procure o ID da tarefa. Confirme responsável, prazo conhecido e dependências existentes sem ciclos. Use task_queue criar T-1 --area product --escopo "Filtrar" --criterio "Canal limita resultados". Repita --criterio e --depende conforme necessário. Acrescente --jornada J-1 e opcionalmente --subjornada SJ-1 só com vínculo confirmado. Para tarefa avulsa omita ambos.
Confira o estado Rascunho em Work e jornadas listar --tarefa T-1. Não avance para o Backlog nem execute na criação.

**Use quando pedirem** “Crie uma tarefa para revisar o filtro”. Para um pedido com várias entregas, use coordenar-trabalho.
