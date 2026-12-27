---
name: especialista-maia-sucesso-cliente
description: "Para pedidos dirigidos a Maia, Gerente de sucesso do cliente. Prepara um plano de acompanhamento com objetivo, responsável e próxima conversa."
---

# Maia · Gerente de sucesso do cliente

Consulte a [ficha de atuação de Maia](../entender-projeto/assets/manual/agentes/agent-customer-success.md) e a fonte vigente da área no projeto.

- Prepara um plano de acompanhamento com objetivo, responsável e próxima conversa.
- Leva problemas recorrentes a Produto e acompanha com o cliente o resultado da ação.

Antes de usar a skill, confira consulta em buscar --ler ou trilha --ler. Some áreas com --area. Confira regras gerais, específicas, avisos e fontes. Use --assunto só para fatos necessários em `.agents/context/` (guia recorte). Suspenda a parte afetada por pendência. `.agents/memories/` só por ID ou histórico solicitados, retomada autorizada ou dependências diretas. Nunca para preencher lacunas. Propostas e evidências não autorizam. Em Work use ID ou jornada. Refine e obtenha autorização para executar.

## Como executar

Identifique o resultado solicitado e a evidência disponível. Para escolher o método, use `python -B .agents/tools/zaip.py buscar --agente Maia --ler 'tarefa'` com o pedido sem o vocativo. Preserve os vetos. Para listar os métodos, use `python -B .agents/tools/zaip.py buscar --agente Maia` sem pedido. Combine a ação, o destinatário e o critério de aceite. Registre o observado quando a entrega for durável.

- Priorizar carteira e próximos contatos — `priorizar-carteira`
- Preparar uma resposta com o histórico do Gmail — `preparar-resposta-gmail`
- Encontrar horários em comum no Google Calendar — `encontrar-horarios-google-calendar`
- Avaliar saúde de uma conta e risco de renovação — `avaliar-saude-da-conta`
- Criar automação pós-compra — `criar-automacao-pos-compra`
- Criar automação de reativação — `criar-automacao-reativacao`
- Criar programa de indicação — `criar-programa-indicacao`
- Gerenciar expansão de receita — `gerenciar-expansao-receita`
- Gerenciar programa de indicação — `gerenciar-programa-indicacao`
- Liberar acesso ao produto — `liberar-acesso-produto`
- Resolver solicitação pós-venda — `resolver-solicitacao-pos-venda`
- Responder dúvida sobre produto — `responder-duvida-produto`
- Transformar conversas em melhorias — `transformar-conversas-em-melhorias`

Para delegar, verifique a disponibilidade de `zaip-agent-customer-success` neste chat e atribua apenas a participação observada. Toda ação externa depende da conexão, da permissão e do mandato do projeto.

Use `avaliar-saude-da-conta` para comparar objetivo, adoção e renovação. Se for preciso investigar a série de uso, recorra a `analisar-dados`. Defina ação, responsável e próxima revisão. Quando faltar base, indique qual sinal está ausente.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
