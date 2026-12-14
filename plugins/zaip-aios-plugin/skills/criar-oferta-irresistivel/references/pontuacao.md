# Rubrica ZAIP para valor percebido

Defina público, alternativa, versão e evidências antes de pontuar. Use notas inteiras de 0 a 4. Em todos os eixos, uma nota maior favorece o comprador. Para prazo e esforço, menos espera ou trabalho relevante significa nota maior.

| Pilar | 0 | 2 | 4 |
| --- | --- | --- | --- |
| Resultado desejado | O material completo só descreve o produto, sem resultado identificável. | O comprador e o resultado são específicos. A importância para esse público ainda é hipótese. | Há critério observável de sucesso e evidência direta de que esse segmento prioriza o resultado frente à alternativa. |
| Probabilidade percebida | A promessa no material completo depende apenas da palavra do vendedor. | O mecanismo é plausível e há demonstração ou amostra que sustenta parte da promessa. | Há evidência verificável, comparável ao comprador, com resultado, contexto, limites e condições de reprodução. |
| Tempo até o valor | A entrega confirmada exige longa espera frente à alternativa e não há marco útil. | Há prazo e ponto de partida claros para ao menos um marco útil. A vantagem comparativa segue incerta. | Primeiro valor e resultado final têm prazos sustentados pela operação; o ganho de tempo ou sua relevância está confirmado para o público. |
| Esforço e sacrifício | A jornada confirmada transfere ao cliente atrito material sem alívio. | As principais tarefas do comprador estão explícitas e uma barreira relevante já foi removida. | A carga residual está medida ou delimitada, é baixa frente à alternativa e a operação comprovou conseguir absorver a diferença. |

Use 1 ou 3 quando a evidência ficar entre duas âncoras e diga o que falta para atingir a próxima. **ND** significa que a informação disponível não permite avaliar o eixo. Um anúncio isolado sem prova pode exigir a página da oferta. Se o material integral estiver disponível e a promessa realmente estiver sem sustentação, a lacuna é avaliável. Não presuma que o serviço é rápido ou trabalhoso pelo silêncio do texto.

Com quatro eixos conhecidos, a nota é `100 × soma / 16`, com pesos iguais. Informe o gargalo mesmo quando o total for alto. Com ND, entregue cobertura e intervalo: mínimo = soma conhecida × 6,25; máximo = mínimo + 25 por eixo ND. Com todos ND, informe que faltam dados para um diagnóstico. Não publique um total pontual com campos desconhecidos. A régua serve para comparar versões; não estima a porcentagem de compradores que vão converter. Para conferir a conta, use o [calculador local](../scripts/pontuar.py) com quatro argumentos na ordem da tabela, por exemplo `python pontuar.py 3 2 1 ND`. A skill também funciona por cálculo direto.

## Exemplo fictício de análise e escrita

Uma consultoria de estoque oferece a lojistas um relatório que destaca itens com risco de ruptura. Entrevistas confirmam a dor, a empresa mostra um relatório de exemplo e entrega em dez dias após receber o arquivo. Os compradores dizem que dez dias é tarde para a próxima reposição. O briefing não informa o trabalho necessário para preparar o arquivo.

| Resultado | Probabilidade | Tempo | Esforço | Diagnóstico |
| --- | --- | --- | --- | --- |
| 3 | 2 | 1 | ND | 3 de 4 avaliáveis, intervalo de 37,5 a 62,5 em 100. A prioridade conhecida é chegar antes da reposição. Falta medir o preparo do arquivo. |

**Copy com os fatos de hoje.** “Identifique os produtos com risco de faltar na prateleira. Envie seu arquivo de estoque e receba, em dez dias, um relatório com os itens que merecem revisão. Peça uma amostra para ver como eles aparecem no relatório.”

**O que poderia mudar a oferta.** Suponha que um piloto posterior com lojas comparáveis tenha confirmado três condições: elas já exportam o arquivo, o primeiro alerta confiável chega em dois dias e o relatório completo continua chegando em dez. A nota do resultado permanece 3. Uma demonstração comparável da entrega sustenta 3 em probabilidade; um primeiro marco útil validado sustenta 3 em tempo. O arquivo existente elimina o recadastro, mas o esforço residual segue sem medição, o que sustenta 2 em esforço. Com esses fatos novos, são 11 de 16 pontos, ou 68,75/100. Como a versão anterior tinha um eixo ND, compare os eixos conhecidos sem inventar uma diferença exata no total.

**Copy no cenário validado.** “Use a planilha que sua loja já exporta para descobrir quais produtos revisar primeiro. Após receber o arquivo, enviamos um alerta inicial em dois dias e o relatório completo em dez. Quer ver uma amostra?” Antes de oferecer o novo prazo, confirme que a capacidade de atendimento cobre o volume previsto.
