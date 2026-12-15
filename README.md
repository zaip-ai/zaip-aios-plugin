# ZAIP-AIOS v5 para Codex

O ZAIP-AIOS reúne **466 skills em português e 42 agentes**, organizados em 20 squads e 5 tribos. Você pode analisar dados, criar materiais e acompanhar entregas. Em uma pasta configurada, a equipe também pode consultar decisões e retomar tarefas de outras conversas.

[Instalar](#instalar-no-codex) · [Atualizar](#atualizar-uma-instalação-existente) · [Configurar um projeto](#configurar-um-projeto) · [Orquestração](#modos-de-orquestração) · [Perfis e Fast](#perfis-e-fast) · [Catálogo de skills](plugins/zaip-aios-plugin/skills/entender-projeto/assets/manual/CATALOGO.md) · [Baixar a versão 5.2.0](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v5.2.0-docs.1)

## Instalar no Codex

Cole este pedido em um chat do Codex com acesso ao terminal.

> Instale o plugin ZAIP-AIOS no meu Codex a partir de https://github.com/zaip-ai/zaip-aios-plugin.

Se preferir usar o terminal, execute com uma versão do Codex CLI que ofereça o comando `plugin`.

```sh
codex plugin marketplace add https://github.com/zaip-ai/zaip-aios-plugin --ref main
codex plugin add zaip-aios-plugin@zaip-aios
```

Abra uma nova conversa para carregar o ZAIP-AIOS v5.2.0.

## Atualizar uma instalação existente

A v5 usa o identificador **`zaip-aios-plugin@zaip-aios`**. A v4.5.1 permanece disponível na [release anterior](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v4.5.1). Se você usa a v4, faça uma cópia dos arquivos do projeto conforme as instruções abaixo e desative a entrada `zaip-aios-plugin-mcp` no Codex para evitar skills duplicadas.

Para atualizar o marketplace já cadastrado e instalar a v5, execute os comandos abaixo.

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

**Orquestração, perfil e velocidade são independentes.** Na primeira instalação, `Executive` distribui o trabalho, `Balanced` ajusta o esforço e `fast: false` mantém a velocidade padrão.

| Perfil | Como funciona |
| --- | --- |
| **Balanced** | Padrão. Ajusta o esforço à complexidade e ao impacto da tarefa. |
| **Economic** | Reduz o esforço de tarefas comuns e críticas nos agentes que aceitam ajuste. |
| **Uniform** | Usa o modelo e o esforço da conversa quando o aplicativo permite. |

Para trocar, peça **“Use o perfil Economic neste projeto”** e abra uma conversa nova. As preferências ficam em `.agents/zaip-aios/setup.json`. [Guia dos perfis](plugins/zaip-aios-plugin/skills/entender-projeto/assets/guide/agent-effort.md)

Para mudar a velocidade, peça **“Ative o Fast neste projeto”** ou **“Desative o Fast”**. A preferência vale para a sessão principal e seus especialistas. Fast pode consumir mais franquia. Confira a seleção em uma nova conversa na pasta do projeto.

## Novidades da versão 5.2.0

- **Check-up local automático.** Cada grupo vale 20 pontos. O instalador confere configuração, instruções e ferramentas, contexto e memória, 42 perfis e painel. A nota chega a **100/100** quando os cinco grupos passam.
- **Atualização da v5.1.3.** Depois de atualizar o marketplace, peça a atualização do projeto na pasta aberta. O painel substitui a nota anterior pela nova verificação. Em caso de falha, confira o arquivo indicado antes de repetir a checagem.

[Guia da fila](plugins/zaip-aios-plugin/skills/coordenar-trabalho/references/queue.md) · [Contexto e memória](plugins/zaip-aios-plugin/skills/entender-projeto/references/conversations.md) · [Privacidade](https://zaip.com.br/zaip-aios/privacidade/)

## Conferir o pacote

Na [revisão de documentação da v5.2.0](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v5.2.0-docs.1), escolha **`zaip-aios-5.2.0-codex.zip`** para o Codex CLI. Os arquivos **Source code** são cópias do repositório. O [diretório instalado pelo Codex](plugins/zaip-aios-plugin/) contém o ZIP extraído e um [manifesto adicional do Codex CLI](plugins/zaip-aios-plugin/.codex-plugin/plugin.json).

A revisão `docs.1` mantém o plugin na versão `5.2.0` e atualiza o guia de orquestração. O SHA-256 do ZIP é `083d5330fc77778888f9e330322f59c5bc6ebafad7616a1abc34bbd43d980514`. O recibo da distribuição identifica a versão e os testes realizados. O executor protegido opcional requer o pacote Python `cryptography` para assinaturas Ed25519.

Para conferir as assinaturas, use Python 3.11+ e OpenSSH. Confirme por um canal de confiança a impressão digital Ed25519 `SHA256:XlPnXbYzPHc0TAsKa5q1W/FDK1/aaTgpLjPMwFFdQzs` da [chave pública](tools/release.allowed_signers). Baixe o ZIP, o inventário `.components.json` e os dois arquivos `.sig` na mesma pasta, preservando os nomes originais. Na raiz de uma cópia deste repositório, substitua `CAMINHO` pela pasta dos anexos e execute o [verificador](tools/release_integrity.py).

```sh
python -B tools/release_integrity.py "CAMINHO/zaip-aios-5.2.0-codex.zip"
```
