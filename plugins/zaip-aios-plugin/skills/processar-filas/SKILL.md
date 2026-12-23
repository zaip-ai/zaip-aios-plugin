---
name: processar-filas
description: "Implemente ou diagnostique trabalhos em segundo plano com idempotência, tentativas, limite de concorrência e recuperação de falha."
---

# Projetar filas e tarefas assíncronas

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/technology/architecture/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Arquitetura de software](./references/zaip/arquitetura.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Defina o que a confirmação de enfileiramento garante e em qual etapa o efeito de negócio se completa. Dê a cada trabalho uma identidade estável. Para falhas transitórias, estabeleça tentativas limitadas e espera compatível com o serviço. Preserve falhas permanentes com causa e forma de inspeção.

Exercite entrega repetida, falha depois do efeito e reinício antes da confirmação. Verifique se o consumidor consegue repetir sem duplicar um pagamento, cadastro ou mensagem. Se o efeito externo não puder ser conciliado automaticamente, registre o estado ambíguo. Entregue o fluxo, sinais de atraso e uma forma de retomar apenas o trabalho pendente.

Ao adotar o [template VPS](../instalar-stack-1-vps/SKILL.md) em paralelo ao Supabase, use produtores sintéticos. Antes de migrar cada evento real, escolha um único dono, valide chave de idempotência, retry e falha terminal, e ensaie a retomada com o estado persistido.

Para inspecionar a lista de jobs e os estados de cada fila pelo navegador, use [configurar Bull Board](../configurar-bull-board/SKILL.md). Os workers continuam responsáveis pelo processamento e o painel abre com identidade de consulta própria em cada ambiente.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
