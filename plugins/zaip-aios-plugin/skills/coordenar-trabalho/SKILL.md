---
name: coordenar-trabalho
description: "Oriente quem chega ao ZAIP-AIOS, coordene entregas entre áreas, prepare PRDs e specs, retome um card pelo ID ou conduza um trabalho longo em modo persistente."
---

# Coordenar trabalho

## Diagnóstico local da fila

Para resumir bloqueios sem alterar o projeto, execute `python -B scripts/diagnostico.py CAMINHO_DO_PROJETO` na pasta desta skill. Informe os totais, as exclusões e o próximo passo. Não envie o resultado ao suporte.


Ao apresentar o plugin, ofereça métodos no chat ou setup. Pergunte pelo objetivo se faltar. Sem setup mostre a [dica](../entender-projeto/references/mensagens-de-instalacao.md) uma vez.

Desativado, use o chat normal. Ativo, use `python -B .agents/tools/zaip.py guia rotas`. Sem lançador leia só a seção pertinente do [fluxo](../entender-projeto/assets/guide/R01-workflow.md).

- Seleção em `guia selecao`, exemplos em `guia destinos`, reuso em `guia continuidade`.
- Distribua critérios por área antes de delegar. Confira [equipe](./references/escolher-equipe.md), confiança, `delegate`, Fast e [calibração](./references/calibracao.md). Copie `agent_type` e `task_name` da chamada. Retome pelo ID sem reiniciar a rota. Só atribua participação após retorno. Preserve os testes, cálculos e ressalvas.
- Confira autorização, ambiente e vetos nos [limites](./scripts/limites.py). API não oficial do WhatsApp exige [pausa](../ativar-operacao-autonoma/references/whatsapp.md) até nova mensagem após o aviso.
- Sem aprovação não grave. Consulte `guia planejamento` para dimensionar o trabalho, `guia fila` para refinar e autorizar e `guia policies` para efeitos vigentes. Antes de editar assuma a [tarefa](./references/queue.md). Para marcos longos veja [persistência](./references/persistencia.md).
