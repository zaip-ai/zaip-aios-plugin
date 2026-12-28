---
name: processar-filas
description: "Implemente ou diagnostique trabalhos em segundo plano com idempotência, tentativas, limite de concorrência e recuperação de falha."
---

# Projetar filas e tarefas assíncronas

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Para contratos de entrega e isolamento use configurar-filas-bullmq. Para diagnóstico use analisar-filas. Para espera automática use configurar-retries-filas. Falha definitiva segue configurar-dlq. Desbloqueio e retry individual são operações distintas, via destravar-fila e reagendar-retry-manual.

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/architecture/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Arquitetura de software](./references/zaip/arquitetura.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Defina o que a confirmação de enfileiramento garante e em qual etapa o efeito de negócio se completa. Dê a cada trabalho uma identidade estável. Para falhas transitórias, estabeleça tentativas limitadas e espera compatível com o serviço. Preserve falhas permanentes com causa e forma de inspeção.

Exercite entrega repetida, falha depois do efeito e reinício antes da confirmação. Verifique se o consumidor consegue repetir sem duplicar um pagamento, cadastro ou mensagem. Se o efeito externo não puder ser conciliado automaticamente, registre o estado ambíguo. Entregue o fluxo, sinais de atraso e uma forma de retomar apenas o trabalho pendente.

Ao adotar o [template VPS](../instalar-stack-1-vps/SKILL.md) em paralelo ao Supabase, use produtores sintéticos. Antes de migrar cada evento real, escolha um único dono, valide chave de idempotência, retry e falha terminal, e ensaie a retomada com o estado persistido.

Para inspecionar a lista de jobs e os estados de cada fila pelo navegador, use [configurar Bull Board](../configurar-bull-board/SKILL.md). Os workers continuam responsáveis pelo processamento e o painel abre com identidade de consulta própria em cada ambiente.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
