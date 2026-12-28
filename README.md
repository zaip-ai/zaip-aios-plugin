# ZAIP-AIOS para Codex

O ZAIP-AIOS reúne **590 skills em português e 42 agentes**, organizados em 20 squads e 5 tribos. Você pode analisar dados, criar materiais e acompanhar entregas. Em uma pasta configurada, a equipe também pode consultar decisões e retomar tarefas de outras conversas.

[Instalar](#instalar-no-codex) · [Atualizar](#atualizar-uma-instalação-existente) · [Configurar um projeto](#configurar-um-projeto) · [Orquestração](#modos-de-orquestração) · [Perfis e Fast](#perfis-e-fast) · [Catálogo de skills](plugins/zaip-aios-plugin/skills/entender-projeto/assets/manual/CATALOGO.md) · [Baixar a versão 6.3.0](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v6.3.0)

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

Para atualizar o marketplace e instalar o plugin, mantenha o identificador **`zaip-aios-plugin@zaip-aios`** e execute os comandos abaixo.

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

## Central de ajuda

No Dashboard, abra a Central de ajuda pelo ícone de interrogação ou use **Como usar** para consultar a página atual. No Brain, use **Central de ajuda** para consultar decisões vigentes, documentos no Drive, reuniões e jornadas. No Mundi, use a central para preparar a planilha e conferir o mapa. Cada painel inclui o percurso offline e oito referências técnicas. Consulte o [índice completo](plugins/zaip-aios-plugin/skills/entender-projeto/assets/guide/README.md).

Para localizar uma transcrição do Google Meet, confira o documento de texto na pasta privada `Google Meet` ou indique a URL da pasta autorizada. O agente pode preparar uma síntese, propostas e tarefas em rascunho. A aprovação dos efeitos e a autorização para executar tarefas são decisões separadas.

## Como organizar o projeto

- **Context** organiza o conhecimento em `knowledge/` e as regras em `rules/` por área e subárea. A consulta começa pelo assunto do pedido.
- **Memories** guarda conversas, atas, entregas e análises. Insights, aprendizados e perguntas apontam para a análise que os originou. Configure o armazenamento privado para consultar documentos com a conta autorizada.
- **Work** organiza tarefas avulsas ou agrupadas em jornadas e subjornadas. As tarefas de reunião começam em rascunho. A pessoa responsável decide o que vai para o backlog e autoriza a execução separadamente.
- A pasta **Rotinas** oferece [27 modelos opcionais](plugins/zaip-aios-plugin/skills/entender-projeto/assets/routines/README.md). A instalação só copia os arquivos. Cada agendamento exige um pedido específico.

Para conhecer as opções, consulte o [guia de curadoria](plugins/zaip-aios-plugin/skills/entender-projeto/assets/guide/curation.md). Para organizar um projeto existente, peça **“Mostre a prévia da migração para Work, sem alterar os dados”**. Confira o inventário e a compatibilidade com os painéis usados pela equipe. A atualização do plugin preserva a escolha de quando migrar.

## Qual ZIP baixar

A revisão 3 da v6.3.0 recupera os gráficos e as metas do Dashboard, melhora a visualização das conexões no Brain e atualiza os guias. O padrão de infraestrutura usa Hostinger para o backend e Cloudflare para DNS, CDN e frontend estático no Pages. Antes de atualizar, faça uma cópia privada e confira a prévia.

A versão 6.3 verifica as regras obrigatórias aplicáveis antes de usar uma skill e consulta o conhecimento quando precisa de fatos do projeto. Inclui novos métodos para integrações com o Google, infraestrutura e trabalho entre repositórios. Para análises, use `realizar-analise`. Para usá-la, peça “Analise esta reunião e registre os aprendizados que tenham evidências de resultado”. No Dashboard, o X de uma janela de detalhe retorna à tela anterior.

Antes de atualizar o projeto, guarde uma cópia privada dos dados. Confira na prévia os caminhos de conhecimento, regras e análises. Revise os arquivos personalizados e as pendências de conciliação antes de aplicar.

| Uso | Arquivo | Identificador |
| --- | --- | --- |
| Instalar no Codex | [zaip-aios-6.3.0-codex-r3.zip](https://github.com/zaip-ai/zaip-aios-plugin/releases/download/v6.3.0/zaip-aios-6.3.0-codex-r3.zip) | `zaip-aios-plugin` |
| Cadastro original da OpenAI | [zaip-aios-plugin-mcp-6.3.0-r3.zip](https://github.com/zaip-ai/zaip-aios-plugin/releases/download/v6.3.0/zaip-aios-plugin-mcp-6.3.0-r3.zip) | `zaip-aios-plugin-mcp` |

## Conferir os pacotes

A [release no GitHub](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v6.3.0) contém os pacotes assinados. O [diretório do Codex](plugins/zaip-aios-plugin/) contém os arquivos do ZIP do Codex com um [manifesto de instalação](plugins/zaip-aios-plugin/.codex-plugin/plugin.json).

| Edição | SHA-256 do ZIP |
| --- | --- |
| Codex | `705c79998943b73fd71a17feff04f1b210dd4f32a7293fdda4a662e2df448c6c` |
| Cadastro original | `20fd4718b9692fcce88ca2f982516f8960295b0975498d6efc397669aee03733` |

Use Python 3.11+ e OpenSSH. Confira a [chave pública](tools/release-v594.allowed_signers) por um canal de confiança. A impressão digital Ed25519 é `SHA256:ZNO+K+YvNvFbgQ3Tf9FErvUESe/sQNLQFLnuKf0+MoM`.

Baixe o ZIP da edição escolhida, o inventário `.components.json` e os dois arquivos `.sig` na mesma pasta, preservando os nomes originais. Use a versão indicada na release. Na raiz deste repositório, substitua `CAMINHO` pela pasta dos anexos.

```sh
# Para o Codex
python -B tools/release_integrity.py "CAMINHO/zaip-aios-6.3.0-codex-r3.zip"

# Para a ficha inicial da OpenAI
python -B tools/release_integrity.py "CAMINHO/zaip-aios-plugin-mcp-6.3.0-r3.zip"
```
