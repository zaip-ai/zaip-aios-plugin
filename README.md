# ZAIP-AIOS v4 para Codex

O ZAIP-AIOS reúne **350 skills em português e 42 agentes**, organizados em 20 squads e 5 tribos. Você pode analisar dados, criar materiais e acompanhar entregas. Em uma pasta configurada, a equipe também pode consultar decisões e retomar tarefas de outras conversas.

[Instalar](#instalar-no-codex) · [Atualizar](#atualizar-uma-instalação-existente) · [Configurar um projeto](#configurar-um-projeto) · [Catálogo de skills](plugins/zaip-aios-plugin-mcp/skills/entender-projeto/assets/manual/CATALOGO.md) · [Baixar a versão 4.5.1](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v4.5.1)

## Instalar no Codex

Cole este pedido em um chat do Codex com acesso ao terminal.

> Instale o plugin ZAIP-AIOS no meu Codex a partir de https://github.com/zaip-ai/zaip-aios-plugin e confirme se a versão instalada está habilitada.

Se preferir usar o terminal, execute com uma versão do Codex CLI que ofereça o comando `plugin`.

```sh
codex plugin marketplace add https://github.com/zaip-ai/zaip-aios-plugin --ref main
codex plugin add zaip-aios-plugin-mcp@zaip-aios
codex plugin list -m zaip-aios --json
```

Confira o nome `zaip-aios-plugin-mcp@zaip-aios` e os campos `version`, `installed` e `enabled`. A versão desta publicação é `4.5.1`. Os dois últimos campos devem estar como `true`. Abra uma conversa nova para carregar o plugin.

## Atualizar uma instalação existente

Se você já cadastrou este marketplace no Codex, atualize a lista de plugins e instale a versão atual.

```sh
codex plugin marketplace upgrade zaip-aios
codex plugin add zaip-aios-plugin-mcp@zaip-aios
codex plugin list -m zaip-aios --json
```

Depois, abra uma conversa nova em cada projeto que deseja atualizar e peça **“Atualize o ZAIP-AIOS neste projeto e confira a instalação.”** Antes de começar, siga a orientação de cópia de segurança abaixo.

## Configurar um projeto

**Antes de instalar ou atualizar em uma pasta**, salve uma cópia de `AGENTS.md`, `.agents` e `.codex/agents`, se existirem. O instalador substitui todo o `AGENTS.md` pelo modelo do ZAIP-AIOS. Use Python 3.11 ou superior, com permissão de escrita na pasta.

1. Abra a pasta do projeto no Codex e peça **“Instale o ZAIP-AIOS neste projeto.”**
2. Aguarde o check-up automático. **100/100** confirma que a instalação foi testada nessa pasta. Para repetir, peça **“Faça um check-up da instalação do ZAIP-AIOS.”**
3. Conte o que sua empresa faz e qual tarefa quer realizar primeiro. Para deixar essa etapa para depois, diga **“Agora não”**.
4. Abra uma conversa nova na mesma pasta para carregar os perfis. Experimente **“Mostre as entregas pendentes e indique a fonte de cada informação.”**

Sem uma pasta configurada, você pode usar os métodos disponíveis no chat. Para guardar memórias e contexto do projeto, é preciso abrir a pasta preparada e permitir a gravação.

### Escolher um perfil

| Perfil | Como funciona |
| --- | --- |
| **Balanced** | Padrão. Ajusta o esforço à complexidade e ao impacto da tarefa. |
| **Economic** | Reduz o esforço de tarefas comuns e críticas nos agentes que aceitam ajuste. |
| **Uniform** | Usa o modelo e o esforço da conversa quando o aplicativo permite. |

Para trocar, peça **“Use o perfil Economic neste projeto”** e abra uma conversa nova. As preferências ficam em `.agents/zaip-aios/setup.json`. [Guia dos perfis](plugins/zaip-aios-plugin-mcp/skills/entender-projeto/assets/guide/agent-effort.md)

## Novidades da versão 4.5.1

- **Recuperação de arquivos.** Com autorização e o hash aprovado, o executor tenta restaurar o arquivo, testa novamente e reverte a correção se o teste falhar.
- **Revisão independente.** A equipe pode exigir uma assinatura para aprovar a entrega. Mudar os arquivos ou as evidências invalida a revisão.
- **Retomada de publicações.** A fila consulta o GitHub para conferir branches, tags ou anexos registrados antes de repetir uma operação. Se houver dúvida, a ação permanece pendente.
- **Memória do projeto.** A busca aponta possíveis divergências em regras, valores e prazos escritos em português. Confira as fontes antes de atualizar uma decisão.

[Guia da fila](plugins/zaip-aios-plugin-mcp/skills/coordenar-trabalho/references/queue.md) · [Contexto e memória](plugins/zaip-aios-plugin-mcp/skills/entender-projeto/references/conversations.md) · [Privacidade](https://zaip.com.br/zaip-aios/privacidade/)

## Conferir o pacote

Na [release v4.5.1](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v4.5.1), escolha **ZAIP-AIOS v4.zip**. Os arquivos **Source code** são cópias do repositório. O [diretório instalado pelo Codex](plugins/zaip-aios-plugin-mcp/) contém o ZIP extraído e um [manifesto adicional do Codex CLI](plugins/zaip-aios-plugin-mcp/.codex-plugin/plugin.json).

O SHA-256 do ZIP é `30c5ffed21f67bf1aa1da3297b347488851d33102663ef0abdf1d7a447e3cc2e`. O recibo da distribuição identifica a versão e os testes aprovados.

Para conferir as assinaturas, use Python 3.11+ e OpenSSH. Confirme por um canal de confiança a impressão digital Ed25519 `SHA256:XlPnXbYzPHc0TAsKa5q1W/FDK1/aaTgpLjPMwFFdQzs` da [chave pública](tools/release.allowed_signers). Baixe o ZIP, o inventário `.components.json` e os dois arquivos `.sig` na mesma pasta, preservando os nomes originais. Na raiz de uma cópia deste repositório, substitua `CAMINHO` pela pasta dos anexos e execute o [verificador](tools/release_integrity.py).

```sh
python -B tools/release_integrity.py "CAMINHO/zaip-aios-4.5.1-envio.zip"
```
