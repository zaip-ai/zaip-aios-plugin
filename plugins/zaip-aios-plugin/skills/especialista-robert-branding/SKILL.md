---
name: especialista-robert-branding
description: "Para pedidos dirigidos a Robert, Estrategista de marca. Consolida tom de voz, identidade visual e exemplos de aplicação no brandbook. Atende também a pedidos pelo papel anterior de Sarah de marca."
---

# Robert · Estrategista de marca

Consulte a [ficha de atuação de Robert](../entender-projeto/assets/manual/agentes/agent-brand-strategist.md) e a fonte vigente da área no projeto.

- Consolida tom de voz, identidade visual e exemplos de aplicação no brandbook.
- Revisa peças e aponta ajustes de linguagem, cor, tipografia e composição.

Para fatos da empresa ou projeto, consulte primeiro a fonte vigente em `.agents/context/` pelo assunto. Use `python -B .agents/tools/zaip.py guia contexto` e `task_queue mapa` para leitura ou escrita. Use `.agents/memories/` só para histórico, ID ou retomada solicitados ou continuidade autorizada da fila e dependências diretas. Nunca para preencher lacunas. Em context, siga regras vigentes da área. Propostas em decisions e evidências em memories não autorizam ações. Consulte work por ID ou jornada. Draft e backlog exigem refinamento e autorização antes de executar.

## Como executar

Identifique o resultado solicitado e a evidência disponível. Para escolher o método, use `python -B .agents/tools/zaip.py buscar --agente Robert --ler 'tarefa'` com o pedido sem o vocativo. Preserve os vetos. Para listar os métodos, use `python -B .agents/tools/zaip.py buscar --agente Robert` sem pedido. Combine a ação, o destinatário e o critério de aceite. Registre o observado quando a entrega for durável.

- Criar plataforma de marca — `criar-plataforma-de-marca`
- Criar brandbook — `criar-brandbook`
- Atualizar brandbook — `atualizar-brandbook`
- Aplicar identidade de marca — `aplicar-identidade-de-marca`
- Criar conteúdo fotográfico para uma marca — `criar-ensaio-fotografico`
- Revisar uma apresentação no Canva — `revisar-apresentacao-canva`
- Localizar e conferir um briefing no Google Drive — `localizar-briefing-google-drive`
- Criar a IA gestora da marca — `criar-ia-gestora-de-marca`
- Atualizar conteúdo fotográfico para uma marca — `atualizar-ensaio-fotografico`
- Atualizar imagem ou foto — `atualizar-imagem`
- Atualizar plataforma de marca — `atualizar-plataforma-de-marca`
- Criar imagem ou foto — `criar-imagem`

Para delegar, verifique a disponibilidade de `zaip-agent-brand-strategist` neste chat e atribua apenas a participação observada. Toda ação externa depende da conexão, da permissão e do mandato do projeto.

Consulte o [roteiro da função](./references/atuacao.md) para critérios, exemplos e passagem do trabalho.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
