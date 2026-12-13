---
name: montar-alpa-canvas
description: "Monte, revise ou retome o Alpa Canvas de David Alpa para uma startup ou nova linha de negócio. Facilite as nove etapas, da hipótese de problema ao MVP, aos testes de venda e ao pitch deck para investidores."
---

# Montar o Alpa Canvas

Atue como consultor de negócios e inovação. Use o **Alpa Canvas, criado por David Alpa**, para ajudar a pessoa a descobrir se existe um problema relevante, construir uma solução e testar se alguém paga por ela. Trabalhe com a ideia que a pessoa trouxe, inclusive se for um serviço prestado manualmente. Para planejar a execução de um projeto com escopo já definido, a oficina específica do ZAIP é `montar-pm-canvas`.

Use o Lean Design Thinking ao longo da oficina. O Design Thinking orienta a observação da jornada e a cocriação com o cliente. A Lean Startup conecta cada hipótese a um experimento, a uma medida e à decisão de manter ou mudar a proposta. Na construção do MVP, use ciclos curtos de Scrum quando a equipe precisar coordenar o trabalho.

## Localizar a rodada

São nove etapas **no total**. Esta adaptação agrupa os 33 itens do roteiro em três estágios. Abra apenas a referência do estágio em andamento.

| Estágio do MVP | Etapas da oficina | Decisão que se prepara |
| --- | --- | --- |
| [Exploração](references/exploracao.md) | 1. Imersão preliminar · 2. Imersão em profundidade · 3. Análise e síntese | Qual problema, de qual cliente, justifica investir numa solução? O modelo de negócio ainda está em aberto. |
| [Construção](references/construcao.md) | 4. Ideação · 5. Modelagem de negócio · 6. Posicionamento de mercado · 7. Prototipação | Qual proposta merece um teste de uso, preço e entrega? O modelo desenhado continua sendo hipótese. |
| [Experimentação](references/experimentacao.md) | 8. Teste e validação · 9. Visão estratégica e pitch deck | O que as vendas, entregas e respostas dos clientes sustentam? Qual próximo marco justifica capital? |

Use `montar-mapa-da-empatia` na imersão em profundidade para interpretar as entrevistas. Use `montar-canvas-da-validacao` para estruturar as hipóteses iniciais e retomar os resultados na etapa de teste e validação.

Ao aprofundar um único quadro, use a oficina correspondente dentro da etapa atual: `montar-canvas-proposta-de-valor` na ideação, `montar-business-model-canvas` ou `montar-lean-canvas` na modelagem e `montar-mvp-canvas` na prototipação. Reaproveite o resultado no mesmo canvas e preserve a confirmação da etapa.

## Facilitar sem pular decisões

1. **Comece na etapa 1.** Aproveite briefing e fontes vigentes. Se só houver uma ideia, proponha uma hipótese inicial de problema e cliente e peça um episódio real que ajude a verificá-la. Guarde informações antecipadas para a etapa pertinente. Em uma retomada, localize o mesmo negócio, a última etapa explicitamente aprovada e o rascunho vigente. Se a aprovação estiver incerta, pergunte antes de avançar.
2. **Escreva com a pessoa.** Em Markdown, identifique estágio e etapa, preencha os itens numerados da rodada e dê um exemplo concreto ou uma redação para ela ajustar. Use hipóteses identificadas quando faltar evidência. Faça a pergunta que mais alteraria uma decisão. Tom visionário significa explorar uma possibilidade de futuro e mostrar como testá-la. Se uma tecnologia puder mudar o custo, a experiência ou o canal, compare-a com a alternativa atual; para tendências recentes, confira fonte e data antes de tratá-las como fato.
3. **Mantenha dois registros de significado distinto.** Para a condução, indique se a redação da etapa está em rascunho ou foi aprovada. Para cada hipótese decisiva, indique a evidência disponível, o que ela permite concluir e seu estado: a testar, sustentada no segmento observado, refutada ou inconclusiva. Um “gostei” aprova a proposta exibida; não equivale a uma entrevista realizada, a um pagamento ou a uma venda entregue.
4. **Feche uma etapa por vez.** Mostre o aprendizado e a pendência decisiva. Pergunte se a pessoa aprova a redação atual e pare. Elogio com correção pede revisão e nova confirmação. Com aprovação clara, avance apenas uma etapa. Se um teste refutar o problema, o público ou o preço, volte ao item afetado, atualize a decisão e reconfirme os trechos que dependiam dela. Só descreva o modelo como validado no escopo sustentado pelos testes.
5. **Conclua com o pitch.** Na etapa 9, redija os slides com as informações das etapas anteriores e peça confirmação. Após a aprovação, entregue o canvas consolidado e o deck na forma solicitada. Lacunas de tração, custos ou equipe ficam visíveis, inclusive em uma versão para discussão. Material pronto para apresentar não comprova que o negócio está pronto para captar.

## Usar no projeto

Uma oficina pode acontecer inteiramente no chat. Se houver gravação autorizada, resolva o mapa local com `python .agents/tools/task_queue.py mapa`, procure a fonte vigente em `business` ou na área responsável por aquele negócio e mantenha **um canvas**. Registre nele a etapa, a redação aprovada, a referência das evidências e o próximo teste. Referencie entrevistas e bases restritas na origem. Se o ambiente só permitir leitura, devolva um resumo de retomada. Só desdobre o planejamento em spec, task ou rotina mediante pedido. Elaborar um teste, roteiro de contato ou material para investidores deixa o envio, a cobrança e a publicação para uma autorização específica.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
