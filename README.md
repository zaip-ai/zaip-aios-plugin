# ZAIP-AIOS v5 para Codex

O ZAIP-AIOS reúne **466 skills em português e 42 agentes**, organizados em 20 squads e 5 tribos. Você pode analisar dados, criar materiais e acompanhar entregas. Em uma pasta configurada, a equipe também pode consultar decisões e retomar tarefas de outras conversas.

[Instalar](#instalar-no-codex) · [Atualizar](#atualizar-uma-instalação-existente) · [Configurar um projeto](#configurar-um-projeto) · [Catálogo de skills](plugins/zaip-aios-plugin/skills/entender-projeto/assets/manual/CATALOGO.md) · [Baixar a versão 5.1.3](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v5.1.3)

## Instalar no Codex

Cole este pedido em um chat do Codex com acesso ao terminal.

> Instale o plugin ZAIP-AIOS no meu Codex a partir de https://github.com/zaip-ai/zaip-aios-plugin e confirme se a versão instalada está habilitada.

Se preferir usar o terminal, execute com uma versão do Codex CLI que ofereça o comando `plugin`.

```sh
codex plugin marketplace add https://github.com/zaip-ai/zaip-aios-plugin --ref main
codex plugin add zaip-aios-plugin@zaip-aios
codex plugin list -m zaip-aios --json
```

Confira o nome `zaip-aios-plugin@zaip-aios` e os campos `version`, `installed` e `enabled`. A versão desta publicação é `5.1.3`. Os dois últimos campos devem estar como `true`. Abra uma conversa nova para carregar o plugin.

## Atualizar uma instalação existente

A v5 usa o identificador **`zaip-aios-plugin@zaip-aios`**. A v4.5.1 permanece disponível na [release anterior](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v4.5.1). Se você usa a v4, faça uma cópia dos arquivos do projeto conforme as instruções abaixo e desative a entrada `zaip-aios-plugin-mcp` no Codex para evitar skills duplicadas.

Para atualizar o marketplace já cadastrado e instalar a v5, execute os comandos abaixo.

```sh
codex plugin marketplace upgrade zaip-aios
codex plugin add zaip-aios-plugin@zaip-aios
codex plugin list -m zaip-aios --json
```

Depois, abra uma conversa nova em cada projeto que deseja atualizar e peça **“Atualize o ZAIP-AIOS neste projeto e confira a instalação.”** Confira a prévia antes de aplicar as alterações.

## Configurar um projeto

Use Python 3.11 ou superior e permita a escrita na pasta. O instalador mostra uma prévia. A atualização preserva os dados e as instruções da equipe. Uma instalação do zero exige confirmação específica e arquiva as pastas indicadas, inclusive perfis e configurações de terceiros. Guarde o backup em sigilo.

1. Abra a pasta no Codex e peça **“Instale o ZAIP-AIOS com verificação completa de 100/100.”**
2. O teste completo usa a franquia do Codex CLI autenticado em seis conversas com dados fictícios e duas delegações. O painel mostra **100/100** quando os 29 critérios passam. Para evitar o uso da franquia, peça a verificação local, que cobre até 77 pontos. Para retomar, use o ensaio indicado na resposta.
3. Conte o que sua empresa faz e qual tarefa quer realizar primeiro. Para deixar essa etapa para depois, diga **“Agora não”**.
4. Abra uma conversa nova na mesma pasta para carregar os perfis. Experimente **“Mostre as entregas pendentes e indique a fonte de cada informação.”**

Sem uma pasta configurada, você pode usar os métodos disponíveis no chat. Para guardar memórias e contexto do projeto, é preciso abrir a pasta preparada e permitir a gravação.

### Escolher um perfil

| Perfil | Como funciona |
| --- | --- |
| **Balanced** | Padrão. Ajusta o esforço à complexidade e ao impacto da tarefa. |
| **Economic** | Reduz o esforço de tarefas comuns e críticas nos agentes que aceitam ajuste. |
| **Uniform** | Usa o modelo e o esforço da conversa quando o aplicativo permite. |

Para trocar, peça **“Use o perfil Economic neste projeto”** e abra uma conversa nova. As preferências ficam em `.agents/zaip-aios/setup.json`. [Guia dos perfis](plugins/zaip-aios-plugin/skills/entender-projeto/assets/guide/agent-effort.md)

## Novidades da versão 5.1.3

- **Instalação e verificação.** O instalador pode executar o teste completo na mesma aplicação. A validação reconhece a descrição atual dos 42 agentes.
- **Orquestração.** Executive é o padrão. Dave atua no chat principal e envolve diretores nas entregas complexas. Direct deixa a escolha da rota com o chat. Hierarchical passa pela diretoria mesmo em execuções simples. Os limites de delegação e as aprovações da equipe continuam valendo.
- **Fast.** A opção começa desligada. Para ativar, peça “Ative o Fast neste projeto”. O modelo e o esforço continuam definidos pelo perfil. A velocidade da sessão principal vale para especialistas e pode consumir mais franquia. Confira a seleção em nova conversa no projeto confiável.
- **Painel.** Abra `ZAIP-AIOS Dashboard.html` e escolha **Configurar projeto** para exportar uma proposta. Revise as opções antes de pedir ao Codex que aplique o arquivo.

[Guia da fila](plugins/zaip-aios-plugin/skills/coordenar-trabalho/references/queue.md) · [Contexto e memória](plugins/zaip-aios-plugin/skills/entender-projeto/references/conversations.md) · [Privacidade](https://zaip.com.br/zaip-aios/privacidade/)

## Conferir o pacote

Na [release v5.1.3](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v5.1.3), escolha **`zaip-aios-5.1.3-codex.zip`** para o Codex CLI. Os arquivos **Source code** são cópias do repositório. O [diretório instalado pelo Codex](plugins/zaip-aios-plugin/) contém o ZIP extraído e um [manifesto adicional do Codex CLI](plugins/zaip-aios-plugin/.codex-plugin/plugin.json).

O SHA-256 do ZIP é `76ce8cf547d51fed53a2028d8907b36e2f9efc95cf300663e10d3bb0b3f54986`. O recibo da distribuição identifica a versão e os testes realizados. O executor protegido opcional requer o pacote Python `cryptography` para assinaturas Ed25519.

Para conferir as assinaturas, use Python 3.11+ e OpenSSH. Confirme por um canal de confiança a impressão digital Ed25519 `SHA256:XlPnXbYzPHc0TAsKa5q1W/FDK1/aaTgpLjPMwFFdQzs` da [chave pública](tools/release.allowed_signers). Baixe o ZIP, o inventário `.components.json` e os dois arquivos `.sig` na mesma pasta, preservando os nomes originais. Na raiz de uma cópia deste repositório, substitua `CAMINHO` pela pasta dos anexos e execute o [verificador](tools/release_integrity.py).

```sh
python -B tools/release_integrity.py "CAMINHO/zaip-aios-5.1.3-codex.zip"
```
