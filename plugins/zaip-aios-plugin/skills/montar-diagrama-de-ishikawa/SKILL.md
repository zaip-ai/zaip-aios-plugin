---
name: montar-diagrama-de-ishikawa
description: "Monte ou revise um Diagrama de Ishikawa (espinha de peixe, diagrama de causa e efeito) para investigar um problema complexo ou recorrente. Organize causas e subcausas por ramo, confronte hipóteses com evidências e proponha como verificar a eficácia da correção."
---

# Investigar um problema com o Diagrama de Ishikawa

## Definir o efeito na cabeça do peixe

Identifique um desvio observável. Descreva o que aconteceu, onde, em que período e qual era o comportamento esperado. Para taxas, preserve numerador e denominador. Se o relato trouxer vários problemas, escolha com a pessoa qual investigar primeiro. Se ela disser “o time está desatento”, pergunte qual ocorrência levou a essa interpretação. Comece a desenhar com o que já se sabe e peça a informação que mais ajudaria a distinguir explicações.

## Desenhar as espinhas

Escolha ramos que ajudem quem conhece o trabalho a lembrar de causas possíveis. Em produção, considere os 6M: método, máquina, material, mão de obra, medição e meio ambiente. Em serviços ou software, pode fazer mais sentido usar etapas do fluxo, ferramentas, informação recebida, capacidade da equipe e medição. Use apenas categorias pertinentes. Para cada hipótese, pergunte “por qual mecanismo isso produziria o efeito?” e “em que condições isso aconteceria?”. Desdobre causas em subcausas verificáveis. Quando dois fatores precisarem ocorrer juntos, explicite a combinação.

Entregue o desenho em texto monoespaçado, com os ramos ligados ao eixo e o efeito à direita. Use rótulos curtos e explique os detalhes abaixo. Exemplo fictício de expedição, com duas hipóteses em aberto:

```text
Método: fila só é revista ao fim do turno
                                  \
                                   +----> Pedidos saem após o corte da coleta
                                  /
Dados: endereço incompleto exige revisão
```

Um rótulo como “falha humana” ainda não orienta um teste. Procure condições observáveis como instruções ambíguas, retrabalho ou carga por turno. Identifique explicações da equipe como relatos até haver evidência. Se os atrasos apareceram após trocar o sistema de registro, investigue também se mudou o horário registrado, a definição ou o denominador.

## Decidir o que investigar e o que corrigir

1. Para as hipóteses mais relevantes, monte uma tabela com ramo e hipótese, evidência favorável e contrária, fonte, estado e próximo teste. Se só existir o relato inicial, deixe a causa em aberto. Evite transformar concordância da equipe, frequência de menções ou sequência no tempo em prova causal.
2. Escolha o teste que mais separa explicações concorrentes, considerando impacto, tempo e esforço. Compare ocorrências com e sem o efeito sob condições semelhantes. Explicite o que a hipótese prevê, qual dado distinguiria os casos e qual achado a enfraqueceria. Se faltarem registros, proponha como coletá-los em uma janela definida. Um fator pode contribuir para parte dos casos.
3. Quando os dados contradisserem a hipótese preferida, atualize o mesmo diagrama e registre o alcance da contradição. Se houver suporte para um mecanismo, proponha uma correção dirigida a ele e um piloto reversível. Separe uma contenção urgente da mudança que pretende prevenir a recorrência.
4. Para verificar a correção, combine indicador, linha de base, janela de acompanhamento, critério de melhora e sinal de efeito adverso. Indique como comparar períodos ou grupos com composição semelhante. Responsável, prazo e meta sugeridos permanecem como propostas até a equipe confirmá-los. Só registre a melhora depois de observar o resultado.

Se o pedido for apenas montar o diagrama, encerre com o desenho e a principal incerteza. Se houver pedido para resolver o problema, entregue também a próxima decisão: qual hipótese testar agora, qual ação seu resultado liberaria e como saber se funcionou.

[Referência do método · American Society for Quality](https://asq.org/quality-resources/fishbone)

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
