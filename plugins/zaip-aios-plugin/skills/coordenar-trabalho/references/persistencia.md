# Trabalhos longos no Codex

## Escolher o esforço

Mantenha a [calibração habitual](./calibracao.md) em tarefas leves, normais ou críticas. Para uma investigação difícil com hipóteses concorrentes, use `max` quando necessário e oferecido. Para trabalho prolongado com testes sucessivos, use `persistent` sob demanda quando a pessoa pedir esse modo ou ele já estiver selecionado para a tarefa no cliente. O pedido vale para o objetivo atual. Respeite o perfil Uniform, o esforço fixo e as preferências explícitas.

## Antes de iniciar

- Fixe o resultado observável, como verificá-lo, a fonte de evidência, o escopo e os limites de tempo, custo e tentativas aplicáveis. Reaproveite o que a pessoa já informou. Se faltar um limite de tempo, use o limite conhecido da sessão ou combine a duração antes da execução prolongada. Enquanto isso, prossiga com a análise comum autorizada.
- No chat principal, confira a seleção efetiva no Codex. Se a ativação depender da interface, informe como selecionar o modo nas configurações. Se a capacidade estiver indisponível, faça uma rodada normal, registre o progresso e indique o que falta. Só atribua uso de persistência ao que o ambiente confirmar.
- Em uma delegação já autorizada, consulte o modelo e os esforços aceitos na ferramenta do cliente. Apenas para níveis observados, passe `--disponivel` ao [calibrador](../../entender-projeto/scripts/calibrar_esforco.py). Use `--esforco-extra max` em investigação complexa ou siga o exemplo fictício abaixo para persistência. Use `chamada` para preservar o papel e o nome da tarefa, além das opções de modelo e esforço aceitas pelo cliente. Inclua objetivo, aceite, prazo restante, escopo e restrições na mensagem. Se houver `restricao`, siga a calibração retornada e explique o limite relevante. Se o cliente rejeitar o nível, confira se a chamada começou antes de tentar o modo habitual.

```sh
python -B scripts/calibrar_esforco.py --projeto RAIZ --papel zaip-agent-integrator --esforco-extra persistent --disponivel persistent --objetivo "Reconciliar a amostra local" --aceite "Explicar a diferença por registro" --limite-minutos 30
```

O comando parte de `skills/entender-projeto`. A saída é um plano. O coordenador controla o tempo e confirma a chamada no cliente.

## Acompanhar e encerrar

Para correções locais autorizadas, use `recovery.py` conforme [Fila](./queue.md).

1. Registre o instante inicial e o prazo absoluto pelo relógio do ambiente. Reutilize o prazo original em retomadas. Registre a medida inicial e o primeiro teste. Em projeto com task, siga a [fila](./queue.md) e use o ID existente. Com restrição de leitura ou sem pasta, mantenha o registro no chat.
2. Antes de cada tentativa e depois de uma espera, confira o tempo, os limites restantes, o aceite e o estado real da execução. Limite a espera e o subprocesso ao tempo disponível. Em operações sujeitas a repetição, releia o destino antes de reenviar. Uma análise longa mantém as mesmas autorizações.
3. Em cada ciclo, registre hipótese, ação, resultado, evidência, limite restante e próximo teste. Mude uma variável por vez. Na retomada, confira o último resultado e qualquer efeito parcial. Depois de duas tentativas equivalentes sem progresso, mude a abordagem. Se faltar uma alternativa viável, informe o impedimento.
4. Encerre ao comprovar o aceite, atingir um limite, receber ordem de parada ou depender de acesso ou decisão externa. Interrompa as tentativas em andamento sob seu controle. Informe o resultado verificado, pendências e ponto de retomada. Confirme a conclusão com nova leitura da fonte. Agendar uma rotina ou iniciar outro objetivo exige pedido próprio.
