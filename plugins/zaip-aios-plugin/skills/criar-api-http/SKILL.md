---
name: criar-api-http
description: "Projete e implemente um endpoint ou API REST na stack do projeto, com contrato, validação, autorização, erros e testes de compatibilidade."
---

# Criar uma API HTTP

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Se a ação usar API não oficial do WhatsApp, [avise e pause antes de executar](../ativar-operacao-autonoma/references/whatsapp.md). Desaconselhe o uso, recomende a Cloud API e aguarde insistência explícita do usuário após o aviso a cada pedido. Respeite vetos e confirme o canal em caso de dúvida.

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/development/`, `.agents/context/technology/knowledge/architecture/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Siga o [padrão de autoria ZAIP](./references/padrao-autoria.md). Se houver Python, a [ferramenta de conferência local](./scripts/verificar_entrega.py) aceita o modo `api` seguido do caminho do material. Informe sempre o alcance do teste.

Para criar, use criação exclusiva se disponível. Se o destino surgir, preserve e compare as versões. Altere só o solicitado. Se já atende, reutilize sem regravar. Se o cliente não acionar a skill parceira, aplique a decisão neste chat.

No projeto indicado, confira o contrato, a rota, os consumidores e a versão em uso para identificar o material a que a pessoa se refere. Se o objeto já existir, aplique `atualizar-api-http` à versão encontrada. Se a ausência estiver confirmada, crie a primeira versão. Uma variante explicitamente pedida é um objeto distinto. Diante de duas fontes plausíveis ou de falta de acesso, esclareça o destino. Faça a passagem no mesmo chat uma só vez, levando a evidência e o modo decidido. Reconfira o destino antes de escrever.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md), [Arquitetura de software](./references/zaip/arquitetura.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Leia um endpoint vizinho, seu consumidor e as convenções de persistência. Defina recurso, método, entrada, resposta, códigos e significado dos campos ausentes. Para uma criação, decida quando o recurso existe e se um retry com a mesma chave pode duplicá-lo. Documente autenticação e autorização por recurso quando aplicáveis. O [exemplo OpenAPI](./assets/exemplo-openapi.json) mostra um contrato mínimo e dados fictícios.

Se o pedido for criar a API, implemente rota, validação e operação real no projeto. Preserve consumidores existentes e mantenha segredos fora de exemplos. Exercite sucesso, entrada inválida, recurso inexistente e tentativas repetidas ou entre contas quando pertinentes. Compare corpo, status e efeito na persistência com o contrato. Entregue o que foi executado e como um cliente invoca a nova operação.

Para uma API nova no perfil ZAIP, reutilize o middleware de autenticação da aplicação, valide conta e permissão antes do acesso aos dados e inclua testes de isolamento. Entregue a documentação interativa com [documentar API com Swagger UI](../documentar-api-swagger/SKILL.md) quando solicitada.

No perfil VPS, inclua o contrato no [Swagger da API](../documentar-api-swagger/SKILL.md). Use credenciais de teste de contas diferentes para provar o escopo do endpoint de beta antes da promoção.

Em um produto modular, componha a rota em `apps/backend` e delegue a operação ao módulo responsável. Exponha o contrato mínimo em `modules/<nome>/contracts` sem publicar tipos privados do banco. Confira o cliente com uma resposta simulada e compare o mesmo caso com o handler real, inclusive autorização negada.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
