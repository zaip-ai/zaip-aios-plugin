---
name: criar-skill
description: "Transforme uma rotina repetida em uma skill independente com descrição de descoberta, instruções úteis e recursos relativos à própria pasta."
---

# Criar uma skill portátil

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/operations/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Escreva em português simples, com ação, condição e exceções. Para enxugar instruções, use o [método de revisão](../otimizar-instrucoes-pt-br/SKILL.md) só quando necessário. Para medir, use a [auditoria em leitura](../auditar-tokens-instrucoes/SKILL.md). Não reinicie a autoria.

Siga o [padrão de autoria ZAIP](./references/padrao-autoria.md) e o [modelo de SKILL.md](./assets/modelo-skill.md). Com Python, execute a [conferência local](./scripts/verificar_entrega.py) em modo `skill` seguido do caminho. Informe o alcance do teste.

Para criar, use criação exclusiva se disponível. Se o destino surgir, preserve e compare as versões. Altere só o solicitado. Se já atende, reutilize sem regravar. Se o cliente não acionar a skill parceira, aplique a decisão neste chat.

No projeto indicado, confira o diretório da skill, seu nome de descoberta e os recursos que ela usa para identificar o material a que a pessoa se refere. Se o objeto já existir, aplique `atualizar-skill` à versão encontrada. Se a ausência estiver confirmada, crie a primeira versão. Uma variante explicitamente pedida é um objeto distinto. Diante de duas fontes plausíveis ou de falta de acesso, esclareça o destino. Faça a passagem no mesmo chat uma só vez, levando a evidência e o modo decidido. Reconfira o destino antes de escrever.

Aplique o método desta edição em [Operações e passagem de trabalho](./references/zaip/operacoes.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Identifique uma tarefa recorrente, um pedido que deve selecionar a skill e um pedido vizinho que deve selecionar outra. Escolha nome curto, pasta correspondente e descrição que diga qual resultado será entregue. Coloque o método em SKILL.md com frontmatter name e description. Inclua modelos ou exemplos somente quando usados em uma etapa concreta.

Resolva todos os caminhos a partir da skill e declare qualquer condição do ambiente antes de prometer um efeito. Use um caso de teste novo com material mínimo para verificar se a instrução produz o resultado desejado. Confira nome da pasta, YAML e referências locais. Entregue os arquivos e distinga validação estrutural de descoberta no cliente.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.

Defina um titular do organograma e registre os apoios na matriz. Teste o pedido exclusivo, o vizinho e o ambíguo na fonte e em cada edição. “Refatore uma skill” atualiza a existente. “Crie uma skill inédita” exige confirmar a ausência. Confira atalhos, exemplos e referências.
