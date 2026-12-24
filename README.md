# ZAIP-AIOS v6.0 para Codex

O ZAIP-AIOS reúne **517 skills em português e 42 agentes**, organizados em 20 squads e 5 tribos. Você pode analisar dados, criar materiais e acompanhar entregas. Em uma pasta configurada, a equipe também pode consultar decisões e retomar tarefas de outras conversas.

[Instalar](#instalar-no-codex) · [Atualizar](#atualizar-uma-instalação-existente) · [Configurar um projeto](#configurar-um-projeto) · [Orquestração](#modos-de-orquestração) · [Perfis e Fast](#perfis-e-fast) · [Catálogo de skills](plugins/zaip-aios-plugin/skills/entender-projeto/assets/manual/CATALOGO.md) · [Baixar a versão 6.0.0](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v6.0.0)

## Instalar no Codex

Abra o repositório de destino no Codex e cole este pedido em um chat com acesso ao terminal. O link identifica a origem do plugin. A pasta aberta é o destino da configuração.

> Instale a última versão do zaip-aios-plugin nesse repositório https://github.com/zaip-ai/zaip-aios-plugin

Esse pedido inclui duas etapas. Instale ou atualize `zaip-aios-plugin@zaip-aios` no Codex e depois use a skill `entender-projeto` para preparar a pasta aberta. Se a instalação estiver registrada em `.agents/zaip-aios/version.md`, use a atualização. Se o projeto já tiver apenas um `AGENTS.md` próprio entre os destinos do setup, a primeira instalação preserva o texto e acrescenta um bloco gerenciado. Confira a prévia antes de aplicar. Não use a instalação limpa para resolver um conflito.

Se preferir usar o terminal, execute com uma versão do Codex CLI que ofereça o comando `plugin`.

```sh
codex plugin marketplace add https://github.com/zaip-ai/zaip-aios-plugin --ref main
codex plugin add zaip-aios-plugin@zaip-aios
```

Os comandos acima instalam o plugin no Codex. Para concluir no repositório, siga [Configurar um projeto](#configurar-um-projeto). Se a skill ainda não aparecer no chat, abra uma nova conversa na mesma pasta.

Para executar manualmente essa segunda etapa, localize o `installedPath` retornado por `codex plugin add zaip-aios-plugin@zaip-aios --json`. Na raiz do projeto de destino, use Python 3.11 ou superior e substitua `PASTA_DO_PLUGIN` pelo caminho retornado.

```sh
python -B "PASTA_DO_PLUGIN/skills/entender-projeto/scripts/preparar_projeto.py" --projeto .
```

Para um projeto com registro de instalação, acrescente `--atualizar` já na prévia. Depois de conferir a pasta e os efeitos, repita o mesmo comando com `--aplicar`. Verifique a versão, a nota, as pendências e os atalhos do Brain e do Dashboard.

No Windows, se o Git exibir `Filename too long`, confira se `CODEX_HOME` aponta para uma pasta muito profunda. Prefira um caminho curto para uma instalação nova. Se já usa o Codex, preserve a pasta de configuração existente.

## Atualizar uma instalação existente

A revisão 2 da v6.0.0 mantém o identificador **`zaip-aios-plugin@zaip-aios`**. A v4.5.1 permanece disponível na [release histórica](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v4.5.1). Se você usa a v4, faça uma cópia dos arquivos do projeto conforme as instruções abaixo e desative a entrada `zaip-aios-plugin-mcp` no Codex para evitar skills duplicadas.

Para atualizar o marketplace já cadastrado e instalar a versão mais recente da série 6.0, execute os comandos abaixo.

```sh
codex plugin marketplace upgrade zaip-aios
codex plugin add zaip-aios-plugin@zaip-aios
```

Depois, abra uma conversa nova em cada projeto que deseja atualizar e peça **“Atualize o ZAIP-AIOS neste projeto e confira a instalação.”** Confira a prévia antes de aplicar as alterações.

## Configurar um projeto

Use Python 3.11 ou superior e permita a escrita na pasta. O instalador mostra uma prévia. A atualização preserva os dados e as instruções da equipe. Uma instalação do zero exige confirmação específica e arquiva as pastas indicadas, inclusive perfis e configurações de terceiros. Guarde o backup em sigilo.

1. Abra a pasta no Codex e peça **“Instale o ZAIP-AIOS neste projeto.”**
2. Confira a prévia. Ao aplicar, o instalador já calcula a nota e a registra no painel. A verificação local dispensa a listagem de plugins, a inspeção de rotinas e as conversas de teste.
3. Conte o que sua empresa faz e qual tarefa quer realizar primeiro. Para deixar essa etapa para depois, diga **“Agora não”**.
4. Abra uma conversa nova na mesma pasta para carregar os perfis. Experimente **“Mostre as entregas pendentes e indique a fonte de cada informação.”**

Sem uma pasta configurada, você pode usar os métodos disponíveis no chat. Para guardar memórias e contexto do projeto, é preciso abrir a pasta preparada e permitir a gravação.

## Modos de orquestração

A orquestração define **quem recebe o pedido, quem executa e quem confere o resultado**. O modo padrão é **Executive**. A comparação abaixo vale quando você pede um resultado sem indicar um agente ou squad.

### O mesmo pedido nos três modos

> Use este CSV do Meta Ads para calcular o custo por lead de cada campanha. Ordene a tabela do menor para o maior.

| Modo | Quando escolher | Como a equipe atende esse pedido |
| --- | --- | --- |
| **Direct** | Prefere resolver no chat e delegar só quando necessário. | **Chat principal**. O próprio chat calcula os valores e entrega a tabela. |
| **Executive** (padrão) | Alterna entre tarefas simples e projetos complexos. | **Dave → Enzo → Dave**. Enzo, especialista em mídia paga, calcula os valores. Dave entrega a tabela. |
| **Hierarchical** | Quer validação da diretoria até em execuções simples. | **Dave → Ana → Enzo → Ana → Dave**. Ana, diretora de Growth, orienta Enzo e confere os cálculos antes da entrega. |

Em **Executive** e **Hierarchical**, o chat principal assume o papel de Dave, o CEO. Se você pedir uma investigação sobre por que o custo por lead dobrou, Dave envolve a diretoria responsável em ambos os modos. Uma dúvida como “O que é custo por lead?” pode ser respondida diretamente nos três modos.

**E se o pedido envolver várias áreas?** Para avaliar se vale aumentar a verba sem perder margem, Dave pode consultar Ana sobre o desempenho da campanha e John, diretor financeiro, sobre o orçamento. Cada diretor valida os dados da sua área. Dave reúne as conclusões em uma recomendação. Alterar a verba exige autorização específica.

### Como mudar de modo

- **No chat**, pergunte “Qual é a orquestração deste projeto?” ou peça “Mude a orquestração para Direct”. Para voltar ao padrão, peça “Use a orquestração Executive neste projeto”.
- **No painel**, abra `ZAIP-AIOS Dashboard.html` → **Configurar projeto** → **Orquestração**. Escolha o modo e clique em **Salvar proposta de configuração**. Revise o arquivo e peça ao Codex “Aplique o `zaip-setup.json` neste projeto”. Exportar a proposta ainda não altera o projeto.
- **No terminal**, execute na raiz do projeto preparado. O primeiro comando consulta o estado atual. O segundo muda o modo para `Hierarchical`.

```sh
python -B .agents/tools/project_config.py status
python -B .agents/tools/project_config.py Hierarchical
```

O campo `orchestration` em `.agents/zaip-aios/setup.json` guarda a escolha só para esse projeto. A atualização preserva o modo escolhido. Se o campo estiver ausente, vale `Executive`.

### Quando a rota muda

- **Agente ou squad indicado.** O pedido “Enzo, calcule o custo por lead deste CSV” vai direto a Enzo, mesmo em Hierarchical.
- **Sem delegação.** Diga “Faça sem delegar” para manter esse pedido no chat. Com `delegate: false` ou sem suporte a subagentes, o chat aplica os métodos da equipe sem revisão independente.
- **Projeto pausado.** Com `enabled: false`, o chat segue normalmente, sem acionar o fluxo do ZAIP-AIOS.

[Guia de configuração do projeto](plugins/zaip-aios-plugin/skills/entender-projeto/references/setup-projeto.md) · [Como escolher a equipe](plugins/zaip-aios-plugin/skills/coordenar-trabalho/references/escolher-equipe.md)

## Perfis e Fast

**Orquestração, perfil e velocidade são independentes.** Em projetos novos, `Executive` distribui o trabalho e `Balanced` ajusta o esforço. A opção `allow-fast-mode-via-chat` vem como `true` e permite mudar a velocidade pelo chat. O plugin mantém a velocidade atual até você pedir a troca.

| Perfil | Como funciona |
| --- | --- |
| **Balanced** | Padrão. Ajusta o esforço à complexidade e ao impacto da tarefa. |
| **Economic** | Reduz o esforço de tarefas comuns e críticas nos agentes que aceitam ajuste. |
| **Uniform** | Usa o modelo e o esforço da conversa quando o aplicativo permite. |

Para trocar, peça **“Use o perfil Economic neste projeto”** e abra uma conversa nova. As preferências ficam em `.agents/zaip-aios/setup.json`. [Guia dos perfis](plugins/zaip-aios-plugin/skills/entender-projeto/assets/guide/agent-effort.md)

Para mudar a velocidade na conversa, peça **“Ative o Fast”** ou **“Desative o Fast e volte para Standard”**. Confira a mudança no seletor do Codex. Ela vale a partir do próximo turno e os especialistas herdam a velocidade da conversa principal. Se o controle pelo chat estiver indisponível, use o seletor. Fast pode consumir mais franquia.

Ao atualizar, o instalador preserva restrições explícitas. Se `allow-fast-mode-via-chat` estiver como `false`, você ainda pode pedir para desligar o Fast. Para permitir a ativação pelo chat, execute `python -B .agents/tools/zaip.py project_config permitir-fast` na raiz do projeto atualizado e reabra o projeto.

## Mudanças da v6.0

O chat compara a ação, o assunto e o resultado esperado. A busca reconhece melhor solicitações de revisão de arquivos, permissões e integração de contatos. A edição do portal oferece métodos de análise em lugar de algumas operações comerciais disponíveis no Codex. Para avaliar abandono por etapa, diferencie a desistência de uma análise geral do funil.

Se o projeto já contém uma cópia instalada dos arquivos do plugin em `.agents`, a atualização confere os metadados e o conteúdo antes de sincronizar a cópia. Se o instalador indicar uma personalização, preserve os arquivos e revise a divergência antes de continuar. Projetos sem essa cópia não precisam de uma instalação extra.

A primeira lista de sugestões usa títulos, descrições e termos relacionados e adapta o tamanho da lista ao pedido. O chat pode comparar as opções e continuar a busca sem repetir os títulos já apresentados. Se souber o identificador da skill, use a busca direta. O diretor solicitado mantém a responsabilidade pelo encaminhamento.

Os embeddings permanecem desativados por padrão. A escolha de Fast acompanha o chat quando o projeto permite. Os vetos do pedido continuam valendo ao escolher uma skill. Uma sugestão de publicação ou cobrança exige a autorização correspondente.

## Brain mais compacto na v5.9.1

Em **Jornadas**, a tela inicial mostra “Visão geral” uma única vez, no seletor. O cabeçalho começa a 8 px do topo. Ao abrir uma jornada, você continua vendo o caminho para voltar. Se houver correções locais, o botão de exportação aparece ao lado do seletor.

Depois de [atualizar o plugin no Codex](https://github.com/zaip-ai/zaip-aios-plugin#atualizar-uma-instalação-existente), atualize o projeto e reabra `ZAIP-AIOS Brain.html`. Se você já gerou um Brain com os dados do projeto, a atualização preserva esse HTML. Para aplicar o novo visual a ele, regenere a visualização local com `python -B .agents/brain/build.py --local` na raiz do projeto. O HTML gerado contém dados do projeto e deve permanecer privado.

### Outros recursos da v5.9

- Peça uma entrega ao CEO ou diretamente a um dos cinco diretores. A busca encontra as 517 skills pelo identificador, mesmo quando o pedido começa com outro agente.
- Navegue pelas jornadas e subjornadas do Brain. Os vínculos secundários conectam entregas sem duplicar a contagem de tarefas.
- Registre o contexto, o motivo e o nome de quem aprovou cada decisão. O novo guia de revisão ajuda a recuperar decisões antigas com fontes específicas.
- Ajuste a validação ao risco da tarefa com os níveis Lite, Default e Critical. O trabalho local respeita o escopo de publicação autorizado.

[Assistir à demonstração da v5.9.0](https://nvgopgvpruacxzllftsq.supabase.co/storage/v1/object/public/publico/zaip-aios/5.9.0/demonstracao.mp4)

## Qual ZIP baixar

| Uso | Arquivo da v6.0.0 | Nome do pacote e chave MCP |
| --- | --- | --- |
| Instalar no Codex | [`zaip-aios-6.0.0-codex-r2.zip`](https://github.com/zaip-ai/zaip-aios-plugin/releases/download/v6.0.0/zaip-aios-6.0.0-codex-r2.zip) | `zaip-aios-plugin` |
| Atualizar a ficha inicial ZAIP-AIOS da OpenAI, publicada como 3.5.1 | [`zaip-aios-plugin-mcp-6.0.0.zip`](https://github.com/zaip-ai/zaip-aios-plugin/releases/download/v6.0.0/zaip-aios-plugin-mcp-6.0.0.zip) | `zaip-aios-plugin-mcp` |

A edição da ficha inicial preserva o nome público **ZAIP-AIOS**, o endereço `https://plugin.zaip.com.br/mcp-codex` e a conexão sem autenticação. Antes de reenviar o rascunho, confira **Package name**, **MCP key** e **MCP URL** na ficha. O envio para revisão na OpenAI é uma etapa separada.

## Conferir os pacotes

A revisão 2 do Codex e a ficha inicial estão na [release 6.0.0](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v6.0.0). O arquivo sem o sufixo `-r2` e o código-fonte da tag inicial permanecem disponíveis para consulta histórica. O [diretório instalado pelo Codex](plugins/zaip-aios-plugin/) contém o ZIP extraído e um [manifesto adicional](plugins/zaip-aios-plugin/.codex-plugin/plugin.json). Use o link público desta página para baixar a edição CLI, inclusive se o guia interno citar o repositório de origem. Os arquivos **Source code** contêm o repositório completo.

| Edição | SHA-256 do ZIP |
| --- | --- |
| Codex | `d6e8319c92e3c6f029131802e70b55b786f6820f81bf3508307f04239bede303` |
| OpenAI, ficha inicial | `5578718ed2f201dafdfeec1ddde6822739c478c6fa6d1d12834e7e27baadd0da` |

Use Python 3.11+ e OpenSSH. Confirme a impressão digital Ed25519 por um canal de confiança. O [verificador](tools/release_integrity.py) escolhe a chave pela versão declarada no conteúdo e recusa a outra identidade.

| Versão do pacote | Chave pública | Impressão digital |
|---|---|---|
| Anterior à 5.9.4 | [Histórica](tools/release.allowed_signers) | `SHA256:XlPnXbYzPHc0TAsKa5q1W/FDK1/aaTgpLjPMwFFdQzs` |
| A partir da 5.9.4 | [Atual](tools/release-v594.allowed_signers) | `SHA256:ZNO+K+YvNvFbgQ3Tf9FErvUESe/sQNLQFLnuKf0+MoM` |

Baixe o ZIP da edição escolhida, o inventário `.components.json` e os dois arquivos `.sig` na mesma pasta, preservando os nomes originais. Use a versão indicada na release. Na raiz deste repositório, substitua `CAMINHO` pela pasta dos anexos.

```sh
# Para o Codex
python -B tools/release_integrity.py "CAMINHO/zaip-aios-6.0.0-codex-r2.zip"

# Para a ficha inicial da OpenAI
python -B tools/release_integrity.py "CAMINHO/zaip-aios-plugin-mcp-6.0.0.zip"
```
