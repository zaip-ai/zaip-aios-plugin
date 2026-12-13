---
name: criar-mcp-local
description: "Transforme uma operação local ou uma API existente em ferramentas MCP por stdio e teste descoberta e chamada em um projeto de desenvolvimento."
---

# Criar um MCP local

Para Google Ads, Meta Ads e Kommo CRM, descubra primeiro as ferramentas do servidor local entregue pelo plugin. Para empacotar um deles separadamente ou converter outra API, siga o [maker executável e a configuração por .env](./references/maker.md). Use o script da própria skill instalada. Valide a descoberta a partir da instalação e uma chamada simulada antes de propor acesso real.

Entregue planos e respostas pontuais na conversa por padrão. Salve um arquivo Markdown somente quando o usuário pedir, quando necessário para reutilização em outras tarefas ou quando a tarefa exigir alterar um arquivo existente; não crie arquivos de memória ou índice apenas para uma resposta pontual. Para planos, não crie Word por padrão: só produza se solicitado ou se for necessário ao entregável para leitura ou edição pela equipe. Brandbooks, manuais e relatórios podem justificar Word. Respeite os formatos pedidos; se alterar um par vigente, reconcilie seus formatos conforme o [procedimento de pares](./references/PARES.md).

Consulte as fontes existentes nas áreas pertinentes (`.agents/development/`, `.agents/architecture/`). Quando for necessário salvar material, use a pasta da área responsável em `.agents/<área>/`, salvo destino solicitado ou convenção existente. Preserve fontes existentes e siga a estrutura do projeto para código e configuração. Registre apenas informação importante e duradoura, necessária a outras tarefas ou expressamente solicitada. Prefira atualizar a fonte existente na área responsável; não crie ficha, índice ou catálogo só porque uma entrega foi salva. Se indispensável um registro novo, use a pasta da área e inclua somente contexto, fonte e vigência necessários. Atualize a informação vigente sem duplicar históricos; preserve registros existentes e decisões humanas. Em consulta, apenas leia.

Siga o [padrão de autoria ZAIP](./references/padrao-autoria.md). Se houver Python, a [ferramenta de conferência local](./scripts/verificar_entrega.py) aceita o modo `mcp` seguido do caminho do material. Confira o formato com a [listagem de ferramentas fictícias](./assets/listagem-mcp.json). Informe sempre o alcance do teste.

Ao gravar uma primeira versão, use criação exclusiva quando a ferramenta permitir. Se alguém criou o destino durante o trabalho, preserve-o e compare as versões. Para material existente, aplique só a diferença pedida. Se já atende ao pedido e não há mudança identificável, reutilize-o sem regravar. Se o cliente não conseguir acionar a entrada parceira, aplique a mesma decisão no chat atual.

No projeto indicado, confira o projeto do servidor, a ferramenta e o protocolo negociado para identificar o material a que a pessoa se refere. Se o objeto já existir, aplique `atualizar-mcp-local` à versão encontrada. Se a ausência estiver confirmada, crie a primeira versão. Uma variante explicitamente pedida é um objeto distinto. Diante de duas fontes plausíveis ou de falta de acesso, esclareça o destino. Faça a passagem no mesmo chat uma só vez, levando a evidência e o modo decidido. Reconfira o destino antes de escrever.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md), [Arquitetura de software](./references/zaip/arquitetura.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Parta da ação que a pessoa quer realizar e de uma origem autorizada, como uma coleção local de exemplos ou um contrato OpenAPI. Selecione as operações necessárias e exponha uma ferramenta específica por ação. Declare nomes, tipos, campos obrigatórios, efeitos e erros. Evite uma ferramenta genérica capaz de executar comandos ou requisitar URLs arbitrárias.

Quando a pessoa pedir implementação, construa o servidor no projeto de destino com o SDK compatível já usado ali, se houver. O cliente inicia o processo. Reserve stdin e stdout para JSON-RPC e use stderr para diagnóstico. Limite leitura e escrita aos recursos autorizados. Para API externa, injete um adaptador local de teste e deixe credenciais fora do código e exemplos.

Exercite inicialização, notificação de pronto, listagem e chamada válida, argumento inválido e recurso ausente. Use o [diálogo ilustrativo](./assets/dialogo-stdio.md) como referência. Entregue a configuração do cliente com comando e argumentos próprios do projeto. Informe separadamente o que foi testado no transporte, no cliente e no serviço de destino.

Para domínio HTTPS e ferramentas próprias, siga [criar MCP remoto](../criar-mcp-remoto/SKILL.md). Para o endpoint de suporte do diretório OpenAI, siga [criar MCP de plugin ZAIP](../criar-mcp-plugin-openai/SKILL.md).

## Conferir a origem das dependências MCP

Inspecione estaticamente o manifesto, o comando, seus argumentos e os arquivos de dependências antes de iniciar qualquer servidor. Localize pacotes sem versão, intervalos, tags como latest, branches e imagens sem digest. Para cada referência, informe arquivo e entrada, origem e versão exata, commit completo ou digest correspondente aos bytes qualificados. Caso falte comprovação, registre a pendência. Para comandos locais confira o arquivo e seu lockfile. Em conexões HTTPS remotas registre a URL e a evidência disponibilizada pelo operador sobre a versão servida. A URL sozinha não identifica a revisão. Omita valores de credenciais do relatório.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
