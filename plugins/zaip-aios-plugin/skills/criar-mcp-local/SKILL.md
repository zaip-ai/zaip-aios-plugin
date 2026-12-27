---
name: criar-mcp-local
description: "Transforme uma operação local ou uma API existente em ferramentas MCP por stdio e teste descoberta e chamada em um projeto de desenvolvimento."
---

# Criar um MCP local

Para Google Ads, Meta Ads e Kommo CRM, descubra primeiro as ferramentas do servidor local entregue pelo plugin. Para empacotar um deles separadamente ou converter outra API, siga o [maker executável e a configuração por .env](./references/maker.md). Use o script da própria skill instalada. Valide a descoberta a partir da instalação e uma chamada simulada antes de propor acesso real.

Planos e respostas pontuais só no chat, sem memória ou índice. Respeite o formato pedido. Markdown para reúso ou edição. Word se solicitado ou necessário à equipe, inclusive em brandbooks, manuais e relatórios. [Reconcilie pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/development/`, `.agents/context/technology/knowledge/architecture/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Siga o [padrão de autoria ZAIP](./references/padrao-autoria.md). Se houver Python, a [ferramenta de conferência local](./scripts/verificar_entrega.py) aceita o modo `mcp` seguido do caminho do material. Confira o formato com a [listagem de ferramentas fictícias](./assets/listagem-mcp.json). Informe sempre o alcance do teste.

Para criar, use criação exclusiva se disponível. Se o destino surgir, preserve e compare as versões. Altere só o solicitado. Se já atende, reutilize sem regravar. Se o cliente não acionar a skill parceira, aplique a decisão neste chat.

No projeto indicado, confira o projeto do servidor, a ferramenta e o protocolo negociado para identificar o material a que a pessoa se refere. Se o objeto já existir, aplique `atualizar-mcp-local` à versão encontrada. Se a ausência estiver confirmada, crie a primeira versão. Uma variante explicitamente pedida é um objeto distinto. Diante de duas fontes plausíveis ou de falta de acesso, esclareça o destino. Faça a passagem no mesmo chat uma só vez, levando a evidência e o modo decidido. Reconfira o destino antes de escrever.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md), [Arquitetura de software](./references/zaip/arquitetura.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Parta da ação que a pessoa quer realizar e de uma origem autorizada, como uma coleção local de exemplos ou um contrato OpenAPI. Selecione as operações necessárias e exponha uma ferramenta específica por ação. Declare nomes, tipos, campos obrigatórios, efeitos e erros. Evite uma ferramenta genérica capaz de executar comandos ou requisitar URLs arbitrárias.

Quando a pessoa pedir implementação, construa o servidor no projeto de destino com o SDK compatível já usado ali, se houver. O cliente inicia o processo. Reserve stdin e stdout para JSON-RPC e use stderr para diagnóstico. Limite leitura e escrita aos recursos autorizados. Para API externa, injete um adaptador local de teste e deixe credenciais fora do código e exemplos.

Exercite inicialização, notificação de pronto, listagem e chamada válida, argumento inválido e recurso ausente. Use o [diálogo ilustrativo](./assets/dialogo-stdio.md) como referência. Entregue a configuração do cliente com comando e argumentos próprios do projeto. Informe separadamente o que foi testado no transporte, no cliente e no serviço de destino.

Para domínio HTTPS e ferramentas próprias, siga [criar MCP remoto](../criar-mcp-remoto/SKILL.md). Para o endpoint de suporte do diretório OpenAI, siga [criar MCP de plugin ZAIP](../criar-mcp-plugin-openai/SKILL.md).

## Conferir a origem das dependências MCP

Inspecione estaticamente o manifesto, o comando, seus argumentos e os arquivos de dependências antes de iniciar qualquer servidor. Localize pacotes sem versão, intervalos, tags como latest, branches e imagens sem digest. Para cada referência, informe arquivo e entrada, origem e versão exata, commit completo ou digest correspondente aos bytes qualificados. Caso falte comprovação, registre a pendência. Para comandos locais confira o arquivo e seu lockfile. Em conexões HTTPS remotas registre a URL e a evidência disponibilizada pelo operador sobre a versão servida. A URL sozinha não identifica a revisão. Omita valores de credenciais do relatório.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
