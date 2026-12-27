---
name: revisar-seguranca-aplicacao
description: "Faça uma revisão defensiva de código e configuração do próprio projeto com foco em autorização, dados sensíveis e limites de confiança."
---

# Revisar controles da aplicação

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/operations/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Governança de processos](./references/zaip/governanca.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Identifique ativos, atores, entradas e limites entre componentes. Leia o caminho que valida o ator, o recurso e a operação, os lugares que registram dados e a política de acesso do armazenamento. Priorize problemas demonstráveis em configuração ou código fornecidos e descreva arquivo, condição e impacto.

Entregue correções defensivas, como reduzir privilégios, validar no servidor ou minimizar informações em logs. Valide por testes locais de política e asserções sobre saídas esperadas usando dados fictícios. Uma revisão documental não certifica conformidade. Para uma exigência de governança informada, relacione-a a um controle, um responsável conhecido e sua evidência.

Para endurecimento do sistema operacional de uma VPS, encaminhe à [segurança do host](../proteger-stack-1-vps/SKILL.md). Na aplicação, confira sessão, autorização no backend, escopo por conta, minimização dos logs e negação de acesso entre ambientes.

Siga uma operação sensível da autenticação à persistência. Confira validade e revogação da sessão, conta ativa, permissão para a operação e propriedade do recurso. No servidor, valide tipos, limites e campos permitidos antes de gravar ou enfileirar. Calcule privilégios e valores protegidos a partir de fontes confiáveis.

Nos testes locais, compare a resposta esperada com os casos de sessão expirada, permissão ausente e entrada inválida. Confirme que a recusa não grava nem emite eventos de negócio. Confira exposição de dados em respostas, erros, logs e telemetria. Para separar organizações, [revise o isolamento por conta](../isolar-acesso-por-conta/SKILL.md).

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
