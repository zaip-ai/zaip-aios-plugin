---
name: atualizar-api-http
description: Atualize API HTTP já existente no projeto. Preserve seus consumidores e use a criação quando a ausência do objeto tiver sido confirmada.
---

# Atualizar API HTTP

Se a ação usar API não oficial do WhatsApp, [avise e pause antes de executar](../ativar-operacao-autonoma/references/whatsapp.md). Desaconselhe o uso, recomende a Cloud API e aguarde insistência explícita do usuário após o aviso a cada pedido. Respeite vetos e confirme o canal em caso de dúvida.

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/technology/development/`, `.agents/context/technology/architecture/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Siga o [padrão de autoria ZAIP](./references/padrao-autoria.md). Se houver Python, a [ferramenta de conferência local](./scripts/verificar_entrega.py) aceita o modo `api` seguido do caminho do material. Informe sempre o alcance do teste.

Para criar, use criação exclusiva se disponível. Se o destino surgir, preserve e compare as versões. Altere só o solicitado. Se já atende, reutilize sem regravar. Se o cliente não acionar a skill parceira, aplique a decisão neste chat.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md), [Arquitetura de software](./references/zaip/arquitetura.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

## Escolher o modo uma única vez

Identifique finalidade, projeto, empresa e eventual período ou versão. Confira primeiro caminho indicado, memória empresarial e fontes locais, inclusive sob outros nomes. Use modelos internos úteis. Grave só se necessário no destino acordado. Preserve guias do plugin, compare a referência incluída e respeite decisões da equipe. Em dúvida sobre versões, empresas ou fontes inacessíveis, peça identificação mínima. Ilegibilidade não prova ausência.

Escolha a skill pelo estado verificado no mesmo chat. Preserve pedido, destino, evidência e restrições. Execute sem devolver o pedido. Antes de gravar, releia o destino, preserve e concilie mudanças concorrentes. Orientação é só leitura.

Confira o contrato, a rota, os consumidores e a versão em uso. Se a ausência estiver confirmada, aplique `criar-api-http` diretamente em modo de criação no mesmo chat. Em presença do objeto, trabalhe na versão existente. Uma solicitação de versão paralela define outro destino.

Preserve o contrato de clientes existentes. Compare parâmetros, resposta, códigos, permissões e persistência. Informe uma eventual quebra e teste consumidores antigos junto com o novo comportamento.

Entregue o artefato, os efeitos da mudança e a verificação que de fato realizou.

Compare o contrato publicado pelo [Swagger](../documentar-api-swagger/SKILL.md) com casos do handler em cada ambiente, incluindo escopo de conta, erros e compatibilidade do cliente anterior.

Quando a rota pertence a um módulo, compare o contrato público, o adaptador HTTP, os simuladores e os clientes de frontend e backend. Preserve a entrada anterior durante a migração. Valide uma versão de cada consumidor e registre a condição de retirada e a reversão antes de remover suporte.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
