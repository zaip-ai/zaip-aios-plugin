---
name: auditar-orquestracao-agentes
description: "Audite se o ZAIP-AIOS chamou os subagentes certos nesta conversa. Compare nomes, papéis, modo, chamadas, retornos e revisão com a rota esperada."
---

# Auditar a orquestração dos agentes

Trabalhe em leitura no período e na conversa indicados. Para conferir apenas arquivos, use o [check-up da instalação](../validar-instalacao-zaip-aios/SKILL.md). Para planejar ou distribuir uma tarefa, use [coordenar trabalho](../coordenar-trabalho/SKILL.md). A auditoria não deve iniciar chamadas para preencher lacunas do passado.

1. Reconstrua a decisão no momento do pedido. Confira versão, pasta, modo, tipo de tarefa, destinatário explícito, vetos, delegação permitida e capacidade do cliente. Prefira o plano original. Na falta dele, aplique a [regra de escolha da equipe](../coordenar-trabalho/references/escolher-equipe.md) e identifique a reconstrução. Uma configuração atual divergente não prova o modo anterior.
2. Em Direct, aceite resolução local quando prevista. Em Executive, confira o especialista na tarefa simples e a passagem pela diretoria na complexa. Em Hierarchical, confira ida e volta pela diretoria. Respeite consultas, pedidos explícitos, subagentes, host sem delegação e vetos. Dave no chat principal não exige nova conversa. Para várias áreas, preserve a sequência dentro de cada cadeia.
3. Compare os 42 papéis do [organograma](../entender-projeto/assets/organograma.json) com a lista exposta pelo cliente. Confira papel técnico, apelido e nome de tarefa quando disponível. Diferencie perfil instalado, papel anunciado, chamada observada e trabalho devolvido. Compare IDs de chamada, conversa filha e retorno. Detecte substituição genérica, abreviação inventada, retorno ausente, duplicidade ou entrega fora do escopo.
4. Confira a mensagem delegada, restrições, aceite, evidência devolvida e validação pelo responsável. Em execução sequencial, aceite o repasse pelo chat ao mesmo diretor. Só atribua revisão independente com outro revisor e evidência sobre a mesma revisão. Verifique repetição de trabalho, contexto excessivo e reutilização. Informe tokens apenas com medição e base comparável.
5. Entregue uma linha por etapa com esperado, observado, referência sanitizada, divergência, impacto e correção. Marque sem evidência como inconclusivo. Não reproduza mensagens privadas. Para corrigir uma instalação, siga o mandato da pessoa.

## Comparação local opcional

Use o [comparador](./scripts/conferir.py) com Python 3.10+ na pasta desta skill. Passe `python -B scripts/conferir.py plano.json observado.json`. O plano é a saída JSON do planejador da edição correspondente, com `rotas` e `chamadas_planejadas`. Confira primeiro se o plano reflete o pedido. Use somente o planejador confiável da distribuição. A segunda entrada resume evidências autorizadas do cliente, em ordem cronológica. Exemplo fictício de execução simples com inventário parcial.

~~~json
{"orchestration":"Executive","completo":true,"disponiveis":["zaip-agent-task-executor"],"eventos":[
  {"tipo":"chamada","id":"s1","agent_type":"zaip-agent-task-executor","task_name":"leo_engenheiro_de_plataforma_zaip_agent"},
  {"tipo":"retorno","id":"s1","evidencia":"teste-1"}
]}
~~~

Use o mesmo ID técnico pseudônimo para a conversa filha e seus retornos. Informe `nickname` na chamada quando observado. Se o cliente não oferece nome de tarefa, use `suporta_task_name: false` na raiz da observação. Para outra rodada na mesma conversa use `retomada` com o mesmo ID e depois novo retorno. Para registrar a validação do diretor depois de receber os resultados use `{"tipo":"validacao","id":"d1","evidencia":"parecer-1"}`. Cada validação encerra uma chamada pendente. Se o diretor já retornou, registre a retomada antes de validar. Indique `completo` somente com a janela inteira e `inventario_completo` se a relação de papéis observada for exaustiva. Omita dados indisponíveis.

A saída compara apenas a estrutura registrada. Código 0 indica pares coerentes no recorte, 1 aponta divergência e 2 indica entrada inválida ou cobertura incompleta. A lista parcial do exemplo deixa a disponibilidade dos demais papéis pendente. A autenticidade das fontes, a qualidade do conteúdo e a independência da revisão exigem conferência separada.
