---
name: implementar-backend
description: "Implemente uma regra de negócio no serviço da aplicação, preservando transações, contratos e comportamento em concorrência."
---

# Implementar lógica de backend

Se a ação usar API não oficial do WhatsApp, [avise e pause antes de executar](../ativar-operacao-autonoma/references/whatsapp.md). Desaconselhe o uso, recomende a Cloud API e aguarde insistência explícita do usuário após o aviso a cada pedido. Respeite vetos e confirme o canal em caso de dúvida.

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/technology/development/`, `.agents/context/technology/architecture/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md), [Arquitetura de software](./references/zaip/arquitetura.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Siga um caso desde a entrada até o estado persistido. Identifique o ponto que hoje valida permissão e a regra que deve permanecer verdadeira antes e depois da operação. Reutilize o serviço e o padrão de acesso existentes. Coloque na mesma transação as mudanças que precisam ter sucesso juntas e trate efeitos externos separadamente.

Teste o caso normal, erro parcial, repetição e disputa pelo mesmo recurso quando cabíveis. Observe o estado final e o que o próximo consumidor consegue ler. Informe quais dependências foram simuladas e se algum efeito ficou pendente. Para uma pergunta de desenho, entregue o fluxo e as invariantes sem criar arquivos por iniciativa própria.

No perfil modular, use `apps/backend` para compor rotas Hono, workers e dependências. Mantenha os casos de uso em `modules/<nome>/backend`, as regras em `domain` e os contratos públicos em `contracts`. Acesse dados de outro módulo pela interface autorizada. Isole o acesso ao Core e a serviços estratégicos atrás de contratos substituíveis por simuladores. Teste a regra sem infraestrutura e a operação pelo consumidor. Confira as [fronteiras do módulo](../criar-modulo/references/modulos.md).

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
