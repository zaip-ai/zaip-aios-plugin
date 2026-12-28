---
name: atualizar-api-http
description: Atualize API HTTP já existente no projeto. Preserve seus consumidores e use a criação quando a ausência do objeto tiver sido confirmada.
---

# Atualizar API HTTP

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Se a ação usar API não oficial do WhatsApp, [avise e pause antes de executar](../ativar-operacao-autonoma/references/whatsapp.md). Desaconselhe o uso, recomende a Cloud API e aguarde insistência explícita do usuário após o aviso a cada pedido. Respeite vetos e confirme o canal em caso de dúvida.

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/development/`, `.agents/context/technology/knowledge/architecture/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Siga o [padrão de autoria ZAIP](./references/padrao-autoria.md). Se houver Python, a [ferramenta de conferência local](./scripts/verificar_entrega.py) aceita o modo `api` seguido do caminho do material. Informe sempre o alcance do teste.

Para criar, use criação exclusiva se disponível. Se o destino surgir, preserve e compare as versões. Altere só o solicitado. Se já atende, reutilize sem regravar. Se o cliente não acionar a skill parceira, aplique a decisão neste chat.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md), [Arquitetura de software](./references/zaip/arquitetura.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

## Escolher o modo uma única vez

Confirme escopo e versão. Procure o objeto e seus outros nomes nas fontes do projeto. Preserve guias, dados e decisões. Se a leitura falhar, esclareça antes de criar.

Escolha pela existência comprovada, no mesmo chat. Preserve destino, vetos e evidências. Antes de gravar, concilie alterações concorrentes. Orientação é só leitura.

Confira o contrato, a rota, os consumidores e a versão em uso. Se a ausência estiver confirmada, aplique `criar-api-http` diretamente em modo de criação no mesmo chat. Em presença do objeto, trabalhe na versão existente. Uma solicitação de versão paralela define outro destino.

Preserve o contrato de clientes existentes. Compare parâmetros, resposta, códigos, permissões e persistência. Informe uma eventual quebra e teste consumidores antigos junto com o novo comportamento.

Entregue o artefato, os efeitos da mudança e a verificação que de fato realizou.

Compare o contrato publicado pelo [Swagger](../documentar-api-swagger/SKILL.md) com casos do handler em cada ambiente, incluindo escopo de conta, erros e compatibilidade do cliente anterior.

Quando a rota pertence a um módulo, compare o contrato público, o adaptador HTTP, os simuladores e os clientes de frontend e backend. Preserve a entrada anterior durante a migração. Valide uma versão de cada consumidor e registre a condição de retirada e a reversão antes de remover suporte.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
