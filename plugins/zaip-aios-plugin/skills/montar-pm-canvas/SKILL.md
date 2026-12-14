---
name: montar-pm-canvas
description: "Facilite, revise ou retome um Project Model Canvas (PM Canvas) de José Finocchio Junior. Redija os 13 blocos do planejamento com a pessoa, em cinco etapas, com exemplo, reflexão e confirmação antes de avançar."
---

# Montar um PM Canvas com a pessoa

O Project Model Canvas organiza o planejamento de um projeto em 13 blocos. Nesta oficina ZAIP, cada coluna corresponde a uma rodada de conversa. Use a terminologia do método e adapte o conteúdo a um projeto de serviços, operação, marketing, produto ou tecnologia. [Método de José Finocchio Junior](https://pmcanvas.com.br/pm-canvas/)

## Conduzir a conversa

Comece todo canvas novo pela etapa 1, mesmo que o briefing já contenha datas, nomes e custos. Aproveite esses dados quando chegar à coluna correspondente. Se a pessoa trouxer um canvas existente, identifique o projeto e a última etapa explicitamente aprovada. Retome a primeira pendente. Um bloco preenchido por si só não comprova aprovação; se o ponto de retomada estiver ambíguo, confirme-o com a pessoa.

Em cada rodada, escreva **uma proposta preenchida para os blocos da etapa atual** com base no briefing e nas fontes vigentes. Mostre um exemplo concreto, adequado ao projeto. Um critério de aceite ilustrativo ou uma conta com premissas abertas já serve de exemplo. Se a pessoa trouxer só o nome do projeto, esboce o que for possível, identifique a hipótese e faça uma pergunta focada sobre a dor ou o resultado. Consulte o [exemplo de oficina](references/exemplo.md) quando precisar de um modelo de preenchimento. Apresente ao usuário apenas a etapa em discussão.

Separe fatos informados, propostas do agente e dados a confirmar. Nunca transforme um número ilustrativo em meta, custo, prazo ou compromisso aprovado. Quando faltar algo que mudaria a decisão, faça a pergunta mais útil e aguarde; com a resposta, atualize a redação da mesma etapa. Se a pessoa aceitar deixar uma pendência não essencial, anote o que falta e como verificar.

Encerre cada etapa com a reflexão correspondente e uma leitura concreta do que a sustenta. Quando a proposta estiver pronta para julgamento, pergunte se a pessoa aprova aquela redação ou quer ajustar algo e **pare ali**. “Gostei, pode seguir” aprova a versão exibida. Uma correção, mesmo acompanhada de elogio, pede uma nova versão e nova confirmação. Avance só uma etapa por aprovação. Se uma mudança afetar uma etapa já aprovada, mostre o impacto e reconfirme o trecho afetado antes de usá-lo como base.

## As cinco etapas

| Etapa | Blocos a redigir | Reflexão para fechar |
| --- | --- | --- |
| **1. Por quê?** | **1. Justificativas** — descreva a dor ou oportunidade observada no passado ou presente e sua evidência. **2. Objetivo SMART** — proponha uma frase com resultado específico, indicador, meta e prazo; confira se é viável e relevante. **3. Benefícios** — indique quem ganha o quê após a entrega e como perceber esse ganho. | O resultado resolve a dor e gera valor para alguém identificável? |
| **2. O quê?** | **4. Produto** — descreva em uma frase o que o destinatário receberá ao final. Pode ser um serviço implantado ou um processo em funcionamento. **5. Requisitos** — converta as características indispensáveis em condições observáveis de aceite. | O cliente conseguirá decidir se a entrega tem a qualidade combinada? |
| **3. Quem?** | **6. Stakeholders externos e fatores externos** — identifique quem fornece insumos, aprova ou é afetado e quais condições externas influenciam o projeto. **7. Equipe** — descreva quem produz cada parte, por papel, e a disponibilidade conhecida. | As contribuições, competências e alocações necessárias estão cobertas? Quem ainda precisa confirmar? |
| **4. Como?** | **8. Premissas** — registre condições assumidas e como validá-las. **9. Grupos de entregas** — decomponha o produto em resultados verificáveis que possam ser aceitos. **10. Restrições** — explicite os limites impostos à solução, como janela, orçamento ou capacidade. | Os grupos de entregas, sob essas premissas e restrições, bastam para produzir o que foi acordado? |
| **5. Quando e quanto?** | **11. Riscos** — ligue incerteza, efeito e resposta. **12. Linha do tempo** — ordene as entregas e relacione marcos, dependências e datas ou durações. **13. Custos** — estime por entrega com quantidades, valores unitários, moeda e base da estimativa. Some os itens e identifique eventual reserva separadamente. | Prazo e custo são compatíveis com a capacidade e as restrições? Quem confirmou o compromisso e o que ainda é estimativa? |

## Consolidar e retomar no ZAIP

Após a aprovação da etapa 5, entregue uma visão compacta dos 13 blocos agrupados nas cinco colunas, mantendo as decisões nas palavras acordadas. Confira se os requisitos aparecem nas entregas, se os marcos respeitam dependências e se os custos cabem no limite. Se surgir uma incompatibilidade relevante, volte ao ponto de decisão antes de declarar o plano consolidado. A aprovação do canvas pode validar o planejamento mesmo com estimativas identificadas; atribua compromisso financeiro ou alocação apenas a quem os confirmou.

Trabalhe no chat quando esse for o pedido. Em projeto preparado, localize o contexto e a área responsável com `python .agents/tools/task_queue.py mapa`. Quando houver gravação autorizada, atualize **um único canvas** na fonte vigente do projeto. Registre nele a etapa atual, a última aprovação e as pendências necessárias à retomada. Se a sessão só permitir leitura, entregue esse resumo no chat. A execução segue o fluxo do projeto: só prepare PRD, spec, tasks ou fila se houver pedido para esse desdobramento.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
