---
name: atualizar-mcp-local
description: Atualize MCP local já existente no projeto. Preserve seus consumidores e use a criação quando a ausência do objeto tiver sido confirmada.
---

# Atualizar MCP local

Nos MCPs gerados pelo [maker distribuído](../criar-mcp-local/references/maker.md), atualize o adaptador ou o módulo do provedor. Gere a nova saída em uma pasta temporária e aplique apenas as diferenças de código, contrato e configuração necessárias. Preserve o `.env` da pessoa e teste o pacote fora do checkout com uma API simulada.

Entregue planos e respostas pontuais na conversa por padrão. Salve um arquivo Markdown somente quando o usuário pedir, quando necessário para reutilização em outras tarefas ou quando a tarefa exigir alterar um arquivo existente; não crie arquivos de memória ou índice apenas para uma resposta pontual. Para planos, não crie Word por padrão: só produza se solicitado ou se for necessário ao entregável para leitura ou edição pela equipe. Brandbooks, manuais e relatórios podem justificar Word. Respeite os formatos pedidos; se alterar um par vigente, reconcilie seus formatos conforme o [procedimento de pares](./references/PARES.md).

Consulte as fontes existentes nas áreas pertinentes (`.agents/development/`, `.agents/architecture/`). Quando for necessário salvar material, use a pasta da área responsável em `.agents/<área>/`, salvo destino solicitado ou convenção existente. Preserve fontes existentes e siga a estrutura do projeto para código e configuração. Registre apenas informação importante e duradoura, necessária a outras tarefas ou expressamente solicitada. Prefira atualizar a fonte existente na área responsável; não crie ficha, índice ou catálogo só porque uma entrega foi salva. Se indispensável um registro novo, use a pasta da área e inclua somente contexto, fonte e vigência necessários. Atualize a informação vigente sem duplicar históricos; preserve registros existentes e decisões humanas. Em consulta, apenas leia.

Siga o [padrão de autoria ZAIP](./references/padrao-autoria.md). Se houver Python, a [ferramenta de conferência local](./scripts/verificar_entrega.py) aceita o modo `mcp` seguido do caminho do material. Confira o formato com a [listagem de ferramentas fictícias](./assets/listagem-mcp.json). Informe sempre o alcance do teste.

Ao gravar uma primeira versão, use criação exclusiva quando a ferramenta permitir. Se alguém criou o destino durante o trabalho, preserve-o e compare as versões. Para material existente, aplique só a diferença pedida. Se já atende ao pedido e não há mudança identificável, reutilize-o sem regravar. Se o cliente não conseguir acionar a entrada parceira, aplique a mesma decisão no chat atual.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md), [Arquitetura de software](./references/zaip/arquitetura.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

## Escolher o modo uma única vez

Identifique o objeto pedido por finalidade, projeto, empresa e, quando pertinente, período ou versão. Inspecione primeiro o caminho indicado, a memória da empresa e as fontes locais adotadas. O mesmo material pode ter outro nome. Use um modelo de trabalho da empresa quando útil; só grave no destino acordado quando a entrega exigir arquivo. Preserve os guias de método distribuídos com o plugin. Compare com a referência empacotada e preserve qualquer decisão já registrada pela equipe. Na dúvida entre versões, organizações ou fontes inacessíveis, peça apenas a identificação necessária. Uma entrada ilegível não comprova ausência.

Resolva o modo no mesmo chat. Preserve o pedido original, o destino, a evidência da verificação e as restrições. Use a skill correspondente ao estado encontrado. A skill que recebe essa decisão vai diretamente ao trabalho, sem devolver o pedido. Antes de gravar, releia o destino. Se o estado mudou enquanto trabalhava, preserve o conteúdo novo e reconcilie a mudança antes de prosseguir. Uma solicitação apenas de orientação continua em leitura.

Confira o projeto do servidor, a ferramenta e o protocolo negociado. Se a ausência estiver confirmada, aplique `criar-mcp-local` diretamente em modo de criação no mesmo chat. Em presença do objeto, trabalhe na versão existente. Uma solicitação de versão paralela define outro destino.

Preserve o nome público, o esquema e a semântica das chamadas existentes quando o pedido for compatível. Exercite inicialização, listagem, chamada válida e erro com entradas sintéticas. Informe qual cliente ou transporte realmente participou.

Entregue o artefato, os efeitos da mudança e a verificação que de fato realizou.

## Conferir a origem das dependências MCP

Inspecione estaticamente o manifesto, o comando, seus argumentos e os arquivos de dependências antes de iniciar qualquer servidor. Localize pacotes sem versão, intervalos, tags como latest, branches e imagens sem digest. Para cada referência, informe arquivo e entrada, origem e versão exata, commit completo ou digest correspondente aos bytes qualificados. Caso falte comprovação, registre a pendência. Para comandos locais confira o arquivo e seu lockfile. Em conexões HTTPS remotas registre a URL e a evidência disponibilizada pelo operador sobre a versão servida. A URL sozinha não identifica a revisão. Omita valores de credenciais do relatório.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
