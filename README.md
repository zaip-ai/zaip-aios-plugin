# ZAIP-AIOS v5.8 para Codex

O ZAIP-AIOS reúne **516 skills em português e 42 agentes**, organizados em 20 squads e 5 tribos. Você pode analisar dados, criar materiais e acompanhar entregas. Em uma pasta configurada, a equipe também pode consultar decisões e retomar tarefas de outras conversas.

[Instalar](#instalar-no-codex) · [Atualizar](#atualizar-uma-instalação-existente) · [Configurar um projeto](#configurar-um-projeto) · [Orquestração](#modos-de-orquestração) · [Perfis e Fast](#perfis-e-fast) · [Catálogo de skills](plugins/zaip-aios-plugin/skills/entender-projeto/assets/manual/CATALOGO.md) · [Baixar a versão 5.8.4](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v5.8.4)

## Instalar no Codex

Cole este pedido em um chat do Codex com acesso ao terminal.

> Instale o plugin ZAIP-AIOS no meu Codex a partir de https://github.com/zaip-ai/zaip-aios-plugin.

Se preferir usar o terminal, execute com uma versão do Codex CLI que ofereça o comando `plugin`.

```sh
codex plugin marketplace add https://github.com/zaip-ai/zaip-aios-plugin --ref main
codex plugin add zaip-aios-plugin@zaip-aios
```

Abra uma nova conversa para carregar o ZAIP-AIOS v5.8.4.

No Windows, se o Git exibir `Filename too long`, confira se `CODEX_HOME` aponta para uma pasta muito profunda. Prefira um caminho curto para uma instalação nova. Se já usa o Codex, preserve a pasta de configuração existente.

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

**Orquestração, perfil e velocidade são independentes.** Em projetos novos, `Executive` distribui o trabalho e `Balanced` ajusta o esforço. A opção `allow-fast-mode-via-chat` vem como `true` e permite mudar a velocidade pelo chat. O plugin mantém a velocidade atual até você pedir a troca.

| Perfil | Como funciona |
| --- | --- |
| **Balanced** | Padrão. Ajusta o esforço à complexidade e ao impacto da tarefa. |
| **Economic** | Reduz o esforço de tarefas comuns e críticas nos agentes que aceitam ajuste. |
| **Uniform** | Usa o modelo e o esforço da conversa quando o aplicativo permite. |

Para trocar, peça **“Use o perfil Economic neste projeto”** e abra uma conversa nova. As preferências ficam em `.agents/zaip-aios/setup.json`. [Guia dos perfis](plugins/zaip-aios-plugin/skills/entender-projeto/assets/guide/agent-effort.md)

Para mudar a velocidade na conversa, peça **“Ative o Fast”** ou **“Desative o Fast e volte para Standard”**. Confira a mudança no seletor do Codex. Ela vale a partir do próximo turno e os especialistas herdam a velocidade da conversa principal. Se o controle pelo chat estiver indisponível, use o seletor. Fast pode consumir mais franquia.

Ao atualizar, o instalador preserva restrições explícitas. Se `allow-fast-mode-via-chat` estiver como `false`, você ainda pode pedir para desligar o Fast. Para permitir a ativação pelo chat, execute `python -B .agents/tools/zaip.py project_config permitir-fast` na raiz do projeto atualizado e reabra o projeto.

## Novidades da versão 5.8.4

O Brain oferece 19 ações para investigar fontes, comparar decisões, medir resultados e planejar correções. Escolha uma ação, revise os trechos e cole o pedido no Codex. Os pedidos copiados autorizam apenas a análise. A nova skill [Manter o catálogo de produtos e serviços](plugins/zaip-aios-plugin/skills/manter-catalogo-produtos/SKILL.md) ajuda a refletir decisões aprovadas nas fichas de produto.

A busca indica um responsável para cada uma das 516 skills, inclusive nos 20 guias de squad. Dave orienta as revisões estratégicas, Rafa avalia dependências e reversões, Bia investiga fontes, Gabi mede resultados e Lia orienta correções de conteúdo. Para consultar a distribuição completa, veja a [tabela de ações e responsáveis](plugins/zaip-aios-plugin/skills/entender-projeto/assets/README-plugin.md#painéis-e-ações-do-brain-na-v584).

Ao configurar o projeto, abra `ZAIP-AIOS Dashboard.html` e `ZAIP-AIOS Brain.html` na raiz. O globo do Mundi fica em `.agents/mundi/index.html`. O Brain começa com dados fictícios. Mantenha cópias com documentos internos fora do Git.

O histórico do Brain fica nos commits do Git e nas versões publicadas no GitHub. O instalador não cria pastas `history` ou `archive`. Atualizações preservam acervos antigos.

- Peça “Mostre o impacto de remover esta decisão do Brain, sem editar”. O guia [Remover conteúdo do Brain](plugins/zaip-aios-plugin/skills/remover-conteudo-brain/SKILL.md) verifica recuperação e autorização.
- Se o arquivo já saiu, peça “Corrija os links quebrados do Brain e confira o grafo”. O guia [Reparar referências do Brain](plugins/zaip-aios-plugin/skills/reparar-referencias-brain/SKILL.md) orienta a localizar a versão no Git e testar as correções.

Desde a [v5.4.0](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v5.4.0), o catálogo ganhou 36 skills. Experimente estes pedidos no Codex.

- “Mapeie as dependências deste módulo e identifique quais contratos precisam ser preservados.”
- “Prepare um plano de reversão e os testes para depois do deploy. Não publique nada.”
- “Confira a migração do banco e indique quais permissões precisam ser testadas.”

O suporte da edição CLI continua em `https://aios.zaip.com.br/mcp`. A única ferramenta remota, `reportar_erro_zaip`, envia um relato de falha crítica do plugin após a sua autorização do texto e do destinatário.

O gerador local de PDF usa ReportLab, Pillow e pypdf. Para incluir códigos QR, use também qrcode. O executor protegido opcional usa cryptography para assinaturas Ed25519.

## Conferir o pacote

Na [release 5.8.4](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v5.8.4), escolha **`zaip-aios-5.8.4-codex.zip`**. O [diretório instalado pelo Codex](plugins/zaip-aios-plugin/) contém o ZIP extraído e um [manifesto adicional](plugins/zaip-aios-plugin/.codex-plugin/plugin.json). Use o link público desta página para baixar a edição CLI, inclusive se o guia interno citar o repositório de origem. Os arquivos **Source code** contêm o repositório completo.

O SHA-256 do ZIP é `4ab2c86b6a226a0c45935adaca37259fc02b9bfe9557620b94753ded8ffdcef6`. O recibo de distribuição identifica a versão e os testes realizados.

Para conferir as assinaturas, use Python 3.11+ e OpenSSH. Confirme por um canal de confiança a impressão digital Ed25519 `SHA256:XlPnXbYzPHc0TAsKa5q1W/FDK1/aaTgpLjPMwFFdQzs` da [chave pública](tools/release.allowed_signers). Baixe o ZIP, o inventário `.components.json` e os dois arquivos `.sig` na mesma pasta, preservando os nomes originais. Na raiz de uma cópia deste repositório, substitua `CAMINHO` pela pasta dos anexos e execute o [verificador](tools/release_integrity.py).

```sh
python -B tools/release_integrity.py "CAMINHO/zaip-aios-5.8.4-codex.zip"
```
