---
name: auditar-preenchimento-crm
description: "Verifique se os vendedores preenchem o CRM corretamente por etapa e prazo. Separe falhas de registro, formulário e integração e proponha melhorias."
---

# Auditar o preenchimento do CRM

Trabalhe em leitura e limite a entrega a diagnóstico e plano interno. Delimite empresa, funil, período, data de corte, permissões e cobertura do histórico. Confira regras vigentes por etapa com o time ou no Brain. Sem regra aprovada, mostre lacunas descritivas e proponha um critério para validação antes de avaliar pessoas.

1. Monte a base de oportunidades que passaram pela etapa, incluindo perdas e reaberturas. Use o responsável e a versão da regra na data da obrigação. Para cada entrada liste campos obrigatórios, condição de aplicação, valores aceitos, origem manual ou automática e prazo. Gere as obrigações mesmo quando o campo estiver vazio. Se faltar uma coluna na exportação, informe limitação de cobertura.
2. Verifique preenchimento útil, valor válido, consistência entre datas e etapas, cumprimento do prazo e duplicatas. Motivo da perda só se aplica à perda. Verifique próximo passo nas oportunidades abertas e vínculo ao pedido nas ganhas segundo a regra vigente. Desconte campos opcionais, inaplicáveis e ainda no prazo. Preserve ocorrências repetidas legítimas.
3. Compare origem, histórico de edições, permissões, formulário e registro de sincronização. Se havia valor na origem e o envio falhou, investigue integração. Se o campo estava oculto, investigue configuração. Só atribua omissão manual com obrigação conhecida, acesso, responsável e evidência de não preenchimento. Na dúvida, mantenha causa indeterminada.
4. Calcule por etapa e responsável histórico campos preenchidos sobre obrigações observáveis vencidas, válidos sobre preenchidos e pontuais sobre obrigações com tempo verificável. Exiba contagens, exclusões, atrasos e incerteza. Use a [conferência opcional](./scripts/auditar.py) com o [formato de entrada](./references/entrada.md). Separe amostras pequenas, canais e carteiras diferentes.

Entregue os erros prioritários, exemplos anonimizados, impacto, correção de processo, integração ou treinamento, dono e data para repetir a medição. Para listar pendências, agrupe por idade e prazo. Para comparar conversão use `analisar-desempenho-vendedores`. Leve ao Brain apenas propostas de regras agregadas em `revisar-propostas-de-memoria` e aguarde aprovação.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
