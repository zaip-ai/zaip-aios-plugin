---
name: configurar-central-omnichannel
description: "Descubra os conectores disponíveis no Codex ou no Dot e organize contas, capacidades e testes por canal."
---

# Configurar a central de canais

Se a ação usar API não oficial do WhatsApp, [avise e pause antes de executar](../ativar-operacao-autonoma/references/whatsapp.md). Desaconselhe o uso, recomende a Cloud API e aguarde insistência explícita do usuário após o aviso a cada pedido. Respeite vetos e confirme o canal em caso de dúvida.

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/operations/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Use o [modelo de registro de canais](./assets/canais.md) para iniciar uma ficha nova. Preserve uma ficha existente e confirme quaisquer capacidades novas antes de marcá-las como verificadas.

Use a [central de canais](./references/zaip/canais.md) e confira os ativos autorizados em `docs/zaip/canais.md` se a ficha de canais já existir. A matriz identifica capacidades a validar no cliente da pessoa. Uma exportação local permite análise quando o conector está ausente.

Comece pelo que a empresa quer fazer, como ler um comentário, enviar um e-mail ou publicar uma peça. Inventarie os plugins, MCPs, APIs e superfícies realmente oferecidos pela sessão. Mostre quais já atendem à operação, quais precisam de login e quais dependem de configuração adicional. Para serviços imprevistos, acrescente linhas à mesma matriz.

Use o modelo de canais e salve ou atualize o registro no projeto quando solicitado. Para cada vínculo autorizado, confira a identidade do ativo e execute uma leitura mínima. Diferencie autenticação bem-sucedida, recurso visível e capacidade específica de escrita. Proponha uma primeira ação verificável, como listar o post mais recente da conta selecionada.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
