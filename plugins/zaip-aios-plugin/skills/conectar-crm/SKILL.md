---
name: conectar-crm
description: "Avalie a conexão com Pipedrive, Kommo, ZAIP CRM, HubSpot ou outro CRM e verifique os acessos a contatos, leads e oportunidades."
---

# Conectar CRM ao projeto

Se a ação usar API não oficial do WhatsApp, [avise e pause antes de executar](../ativar-operacao-autonoma/references/whatsapp.md). Desaconselhe o uso, recomende a Cloud API e aguarde insistência explícita do usuário após o aviso a cada pedido. Respeite vetos e confirme o canal em caso de dúvida.

Para uma escolha de CRM, use o mapa de `mapear-jornada-do-cliente-no-crm`. Por plataforma e plano contratado, compare campos e IDs externos, histórico de responsáveis, API ou exportação, atualização de eventos, permissões por equipe, custo e manutenção. Documente evidência e data. Separe capacidade anunciada, acesso disponível e leitura testada. Não presuma conector nativo.

Na edição pública, restrinja o trabalho comercial ao diagnóstico e ao plano interno. Confira dados autorizados em leitura. Quando só houver exportação, informe o corte, as colunas ausentes e o que será preciso validar para ter visão atualizada.

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/operations/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Use a [central de canais](./references/zaip/canais.md) e confira os ativos autorizados em `docs/zaip/canais.md` se a ficha de canais já existir. A matriz identifica capacidades a validar no cliente da pessoa. Uma exportação local permite análise quando o conector está ausente.

Confirme a organização, o funil, os campos e a chave de identidade. Descubra se o cliente expõe busca, criação, atualização, notas ou movimentação de estágio. Faça a primeira leitura sobre um recurso conhecido autorizado ou de teste e evite trazer a carteira inteira.

Registre as capacidades por objeto e a política da equipe para duplicatas e oportunidades abertas. Quando uma integração for limitada à exportação, conclua a parte analítica e identifique as operações remotas pendentes.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
