---
name: integrar-apis-webhooks
description: "Implemente um adaptador de API ou receptor de webhook com contrato explícito, autenticação apropriada, repetição segura e conciliação."
---

# Integrar APIs e webhooks

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Se a ação usar API não oficial do WhatsApp, [avise e pause antes de executar](../ativar-operacao-autonoma/references/whatsapp.md). Desaconselhe o uso, recomende a Cloud API e aguarde insistência explícita do usuário após o aviso a cada pedido. Respeite vetos e confirme o canal em caso de dúvida.

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/development/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Siga o [padrão de autoria ZAIP](./references/padrao-autoria.md). Se houver Python, a [ferramenta de conferência local](./scripts/verificar_entrega.py) aceita o modo `fluxo` seguido do caminho do material. Use o [plano com evento repetido](./assets/exemplo-fluxo.json) para exercitar a deduplicação. Informe sempre o alcance do teste.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Defina produtor, consumidor, evento de negócio e momento de confirmação. Converta o contrato externo em tipos locais e preserve um identificador estável. Para webhooks assinados, mantenha os bytes exigidos para verificação antes de interpretar o corpo. Configure timeout e diferencie falhas transitórias, permanentes e aceite assíncrono.

Use exemplos fictícios para exercitar sucesso, repetição, resposta atrasada e evento desconhecido. Se a integração cria algo no destino, localize um recibo ou uma consulta de conciliação antes de marcar a entrega. Entregue a implementação ou contrato pedido e indique se o último salto foi exercitado com um simulador ou com o destino real.

No [mapa de domínios](../configurar-dominios-da-stack/SKILL.md), adote o receiver por caminho. Registre o produtor e o destino anteriores, verifique assinatura e deduplicação com fixture e preserve os callbacks que ainda usam a origem antiga.

O [produtor de exemplo para beta](assets/callback-beta.mjs) aceita uma fila BullMQ injetada e o corpo original em bytes. Ele verifica o HMAC e a janela de cinco minutos antes de gravar um canário, reconhece o evento após a confirmação do Redis e reutiliza o ID nas reentregas. A retenção do exemplo é de 24 horas. Na integração com o provedor real, use o algoritmo e a janela de reentrega dele e proteja cada efeito de negócio com idempotência persistente.

Mantenha o recebimento HTTP na aplicação e a regra de processamento no módulo dono do evento. Para Core e serviços estratégicos isolados, registre o contrato mínimo e injete o adaptador de produção na composição. Exercite falhas e repetições com simuladores, sem copiar credenciais ou implementações privadas para o módulo.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
