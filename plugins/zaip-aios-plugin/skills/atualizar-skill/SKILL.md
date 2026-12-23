---
name: atualizar-skill
description: Atualize skill portátil já existente no projeto. Preserve seus consumidores e use a criação quando a ausência do objeto tiver sido confirmada.
---

# Atualizar skill portátil

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/operations/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Escreva em português simples, com ação, condição e exceções. Para enxugar instruções, use o [método de revisão](../otimizar-instrucoes-pt-br/SKILL.md) só quando necessário. Para medir, use a [auditoria em leitura](../auditar-tokens-instrucoes/SKILL.md). Não reinicie a autoria.

Siga o [padrão de autoria ZAIP](./references/padrao-autoria.md) e o [modelo de SKILL.md](./assets/modelo-skill.md). Com Python, execute a [conferência local](./scripts/verificar_entrega.py) em modo `skill` seguido do caminho. Informe o alcance do teste.

Para criar, use criação exclusiva se disponível. Se o destino surgir, preserve e compare as versões. Altere só o solicitado. Se já atende, reutilize sem regravar. Se o cliente não acionar a skill parceira, aplique a decisão neste chat.

Aplique o método desta edição em [Operações e passagem de trabalho](./references/zaip/operacoes.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

## Escolher o modo uma única vez

Identifique finalidade, projeto, empresa e eventual período ou versão. Confira primeiro caminho indicado, memória empresarial e fontes locais, inclusive sob outros nomes. Use modelos internos úteis. Grave só se necessário no destino acordado. Preserve guias do plugin, compare a referência incluída e respeite decisões da equipe. Em dúvida sobre versões, empresas ou fontes inacessíveis, peça identificação mínima. Ilegibilidade não prova ausência.

Escolha a skill pelo estado verificado no mesmo chat. Preserve pedido, destino, evidência e restrições. Execute sem devolver o pedido. Antes de gravar, releia o destino, preserve e concilie mudanças concorrentes. Orientação é só leitura.

Confira o diretório da skill, seu nome de descoberta e os recursos que ela usa. Se a ausência estiver confirmada, aplique `criar-skill` diretamente em modo de criação no mesmo chat. Em presença do objeto, trabalhe na versão existente. Uma solicitação de versão paralela define outro destino.

Preserve os fluxos já atendidos e confirme que a descrição continua distinguindo a skill de suas vizinhas. Confira o YAML, as referências relativas e pelo menos um cenário representativo afetado pela revisão.

Entregue o artefato, os efeitos da mudança e a verificação que de fato realizou.

## Conferir pedidos vizinhos

Quando a mudança afetar descoberta, use [Auditar sobreposição de skills](../auditar-sobreposicao-skills/SKILL.md) e repita os casos exclusivos e o caso ambíguo.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
