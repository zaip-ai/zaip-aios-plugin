---
name: atualizar-plano-testes-ab
description: "Revise plano de testes A/B existente, considerando o pedido e os efeitos sobre o material já aprovado."
---

# Atualizar plano de testes A/B

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/growth/`, `.agents/context/growth/knowledge/data/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Estratégia de growth e RevOps](./references/zaip/growth.md), [Análise de dados e indicadores](./references/zaip/dados.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

## Escolher o modo uma única vez

Confirme escopo e versão. Procure o objeto e seus outros nomes nas fontes do projeto. Preserve guias, dados e decisões. Se a leitura falhar, esclareça antes de criar.

Escolha pela existência comprovada, no mesmo chat. Preserve destino, vetos e evidências. Antes de gravar, concilie alterações concorrentes. Orientação é só leitura.

Se confirmar que o material ainda não existe, aplique `criar-plano-testes-ab` no mesmo chat. Ao gravar, use criação exclusiva para um destino novo. Se o estado mudar, preserve a mudança concorrente. Compare com a fonte vigente e preserve partes fora do escopo. Quando o material já atende ao pedido, reutilize-o sem regravar.

## Método e entrega

Fixe controle e variação, elegibilidade, unidade de randomização, evento de exposição, métrica principal e métricas de proteção. Defina janela, efeito de interesse e condição de término antes de observar o resultado. Se houver cálculo amostral, documente taxa de base, poder e premissas. Trate contaminação e desbalanceamento da divisão.

Entregue a ficha do experimento com instrumentação, qualidade dos dados, método de comparação e ação para vitória, dano ou inconclusão. Em revisão pós-início, preserve plano original e marque qualquer leitura exploratória em separado.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
