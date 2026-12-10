# Guia do projeto ZAIP-AIOS

Com o projeto aberto no Codex, descreva a entrega e indique a fonte que a equipe pode usar. Por exemplo, peça “Use esta exportação do CRM para identificar clientes que renovam neste mês e ainda têm um chamado aberto”.

## Escolha o guia pelo pedido

| Quero… | Onde começar |
| --- | --- |
| Decidir se preciso de conversa, tarefa, spec ou PRD | [Workflow](workflow.md) |
| Conferir o esforço de cada agente e quando ele varia com a tarefa | [Esforço dos 42 agentes no perfil equilibrado](esforco-dos-agentes.md) |
| Guardar o parecer ou os textos produzidos em um chat | `conversas.md` |
| Assumir uma tarefa, registrar um teste ou retomar uma tentativa | `fila.md` |
| Saber quem pode aprovar um gasto ou uma exceção | [Alçadas e decisões](decisoes.md) |
| Conferir dependências e versões de um projeto de software | [Stack do projeto](stack.md) |
| Cadastrar, ativar ou atualizar o horário de uma rotina | `rotinas.md` |

Para escolher um especialista ou squad, consulte o organograma no README instalado um nível acima, em `.agents/zaip-aios/README.md`.

## Conferir o projeto após o setup

1. Abra um novo chat na mesma pasta e confira se o Codex carregou os perfis do projeto. Se o cliente pedir confiança na pasta, essa decisão cabe à pessoa responsável.
2. Na raiz, execute `python .agents/tools/fila.py mapa` para localizar as fontes vigentes. Em um projeto novo, `.agents/context/operations/fontes-do-projeto.md` indica onde começar e `.agents/memories/instalacao.md` registra a instalação. Em projetos legados, siga os caminhos do mapa.
3. Para completar o contexto, peça **“Continue a configuração da empresa”**. Nome, atividade, público, porte e faixa de faturamento são opcionais. Quando uma área usar dados sensíveis, combine quem pode ler o repositório e o que deve continuar no sistema de origem.

O exemplo `.agents/routines/consumir-fila.md` começa inativo. Se a equipe quiser executá-lo periodicamente, defina escopo, horário e fuso e peça o agendamento no Codex.
