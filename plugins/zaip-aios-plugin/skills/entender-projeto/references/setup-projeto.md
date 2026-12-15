# Configuração do ZAIP-AIOS neste projeto

O instalador cria `.agents/zaip-aios/setup.json` na raiz preparada. Esse arquivo pertence à equipe e pode ser editado e versionado com o projeto. A instalação inicial usa:

```json
{
  "version": 1,
  "enabled": true,
  "delegate": true,
  "profile": "Balanced",
  "fast": false,
  "orchestration": "Executive",
  "preferences": {}
}
```

| Campo | Efeito |
| --- | --- |
| `enabled` | `false` pausa o fluxo automático do ZAIP-AIOS neste projeto. Novas rodadas da fila ficam ociosas e novas tomadas, retomadas e delegações ficam suspensas. O chat segue normalmente. Um executor que já assumiu trabalho pode registrar o fechamento. |
| `delegate` | Com `false` e projeto ativo, use as skills e a fila no chat principal. O calibrador recusa novas delegações. Com `true`, o coordenador pode delegar dentro das autorizações do pedido. |
| `orchestration` | Direct, Executive (padrão) ou Hierarchical. |
| `fast` | Booleano. O padrão é `false`. Fast pode consumir mais franquia. |
| `profile` | `Balanced`, `Economic` ou `Uniform`. A escolha vale para este projeto. |
| `preferences` | Objeto por ID técnico do agente, com `model`, `model_reasoning_effort` ou ambos. Nos modos Balanced e Economic, cada papel usa `gpt-6.3-astra` por padrão. O Uniform guarda as preferências e usa a escolha do chat. |
| `version` | Versão do formato do arquivo. Mantenha o valor `1` nesta edição. |

Na raiz preparada, rode um dos comandos:

```sh
python -B .agents/tools/project_config.py status
python -B .agents/tools/project_config.py desativar
python -B .agents/tools/project_config.py ativar
```

Para “mude a orquestração para Direct”, execute `python -B .agents/tools/project_config.py Direct` na raiz. Substitua Direct por Executive ou Hierarchical conforme o pedido. Confira com `status`. Veja as [rotas](../../coordenar-trabalho/references/escolher-equipe.md).

Para trocar a velocidade a pedido, use `python -B .agents/tools/project_config.py fast-on` ou `fast-off` na raiz. Isso sincroniza o setup e a linha gerenciada em `.codex/config.toml`. Confira a velocidade ao abrir uma nova conversa no projeto confiável. Fast é uma preferência da sessão principal, herdada pelos especialistas. Mantenha o modelo e o esforço do perfil. Não passe `service_tier` em `spawn_agent` nem altere cada TOML de agente. Confira `service_tier_solicitado` na calibração. A velocidade efetiva depende da sessão, do modelo e das permissões. Se o cliente não confirmar a velocidade, informe somente a preferência configurada.

Também é possível trocar `enabled` e `delegate` no editor. A próxima rodada ou delegação relê o arquivo. A pausa é local. O plugin continua instalado no Codex e agendamentos já cadastrados continuam sob controle do agendador.

## Trocar o perfil pelo chat

Peça **“Use o perfil Economic neste projeto”**, **“Use o perfil Uniform neste projeto”** ou **“Volte ao perfil Balanced neste projeto”**. O instalador salva a escolha e sincroniza os 42 arquivos de agentes. Abra um novo chat na mesma pasta para recarregá-los. [Quando usar cada perfil e como comparar os níveis](../assets/guide/agent-effort.md).

Para ajustar os campos manualmente, edite o JSON e peça **“Reaplique o setup do ZAIP-AIOS neste projeto”**. Atualizar sem informar um novo perfil preserva a escolha anterior. O Uniform mantém as preferências individuais salvas, mas deixa de aplicá-las até a volta ao Balanced ou ao Economic.

Exemplo de `preferences` para o papel de engenharia de integração:

```json
{
  "zaip-agent-integrator": {
    "model_reasoning_effort": "high"
  }
}
```

Ao atualizar um projeto anterior, o instalador recupera o perfil e as preferências do último setup. A partir daí, este JSON contém as escolhas desejadas, e `.agents/zaip-aios/version.md` registra o que o instalador aplicou. Um arquivo inválido exige correção antes de aplicar as opções. Execute `status` para verificar sua leitura. [Critérios do esforço por papel e tarefa](../../coordenar-trabalho/references/calibracao.md)
