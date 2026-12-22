---
name: avaliar-qualidade-ia
description: "Compare agentes, prompts e modelos de IA por qualidade, falhas críticas, custo e latência. Verifique o destino e a privacidade dos dados enviados ao provedor durante a avaliação."
---

# Avaliar qualidade, custo e latência de IA

Defina tarefa, público, versão de referência e candidata. Registre modelo, instruções versionadas, ferramentas permitidas, dados de recuperação, parâmetros e política de repetição. Fixe antes da execução os critérios de aprovação, limites de custo e latência e falhas impeditivas.

Antes de qualquer envio, confira a finalidade, a autorização e a rota efetiva até o provedor, inclusive intermediários, avaliadores e serviços alternativos. Identifique conta, ambiente, região aplicável, retenção e eventual uso para treinamento. Examine os campos de prompts, anexos, contexto recuperado, respostas de ferramentas e telemetria. Minimize os dados e exclua segredos. Se o destino ou o tratamento não estiver autorizado ou comprovado, suspenda o envio e use simulação local. Para rastrear dados entre sistemas, [audite as fronteiras de dados](../auditar-fronteiras-dados/SKILL.md).

Ensaie com um simulador que registra apenas o destino fictício e os nomes dos campos. Neste exemplo só o destino A e o campo pergunta são permitidos. Reavalie a cada tentativa, inclusive após falha do provedor principal.

| Destino | Campos | Retenção aprovada | Permitir no simulador |
| --- | --- | --- | --- |
| A | pergunta | Sim | Sim |
| B | pergunta | Sim | Não |
| A | pergunta, contato | Sim | Não |
| A | pergunta | Desconhecida | Não |

1. Prepare casos sintéticos com identificador, entrada, condição esperada, ações permitidas e proibidas e rubrica observável. Cubra caso comum, ambiguidade, informação ausente, falha de ferramenta, conteúdo externo com instruções e recusa de ação sem mandato. Reserve casos fora do ajuste do prompt.
2. Execute a mesma amostra nas duas versões com sessões limpas e ferramentas simuladas sem efeito externo. Fixe o número de repetições e alterne a ordem. Use respostas gravadas e anonimizadas quando disponíveis. Não envie dados privados ou faça chamadas pagas sem autorização e limite de gasto. Identifique simulações e medições reais separadamente.
3. Compare por caso a correção, fundamentação, formato e chamadas observadas. Use verificações determinísticas quando possível e revisão cega com rubrica para respostas abertas. Registre divergências de avaliadores e falhas de execução. Um avaliador automático sozinho não comprova segurança.
4. Informe acertos sobre tentativas, conclusão por jornada, variação entre repetições, latência mediana e p95, tokens e custo por sucesso incluindo tentativas falhas. Se não houver sucesso ou preço confirmado, indique a métrica indisponível. Destaque amostra pequena e pares ausentes.

Entregue diferenças por categoria, exemplos sanitizados e decisão justificada. Impeça recomendação de troca com ação proibida, exposição de dados ou limite crítico excedido, mesmo se a média melhorar. Preserve falhas como [testes de regressão](../testar-regressao/SKILL.md). Não altere o modelo ativo.
