---
name: conectar-google-ads
description: "Configure acesso ao Google Ads pelo MCP do Google ou API e confirme conta, vínculo com gerenciador e leitura de relatórios."
---

# Conectar Google Ads por MCP ou API

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/operations/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Use a [central de canais](./references/zaip/canais.md) e confira os ativos autorizados em `docs/zaip/canais.md` se a ficha de canais já existir. A matriz identifica capacidades a validar no cliente da pessoa. Uma exportação local permite análise quando o conector está ausente.

Identifique o cliente que anuncia e, quando aplicável, a conta gerenciadora. No MCP oficial verifique o modo e as operações efetivamente oferecidas pela versão. No uso por API, confira requisitos da integração e armazene credenciais somente no mecanismo seguro do host.

Comece com uma consulta limitada de conta e uma métrica em período conhecido. Anote fuso e moeda. A existência de operações de leitura ou alterações pontuais de ativos não demonstra capacidade de criar campanhas ou aumentar verba. Uma alteração pedida depende da ferramenta, destino e autorização correspondentes.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.

Para integrar a aplicação do cliente com usuários externos, comece por configurar-google-oauth e use integrar-google-ads-api ou integrar-google-analytics-api. O acesso do conector pertence à sessão autorizada.
