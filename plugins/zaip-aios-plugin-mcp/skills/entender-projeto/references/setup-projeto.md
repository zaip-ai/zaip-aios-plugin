# Configuração do ZAIP-AIOS neste projeto

O instalador cria `.agents/zaip-aios/setup.json` na raiz preparada. Esse arquivo pertence à equipe e pode ser editado e versionado com o projeto. A instalação inicial usa:

```json
{
  "versao": 1,
  "ativo": true,
  "delegar": true,
  "perfil": "equilibrado",
  "preferencias": {}
}
```

| Campo | Efeito |
| --- | --- |
| `ativo` | `false` pausa o fluxo automático do ZAIP-AIOS neste projeto. Novas rodadas da fila ficam ociosas e novas tomadas, retomadas e delegações ficam suspensas. O chat segue normalmente. Um executor que já assumiu trabalho pode registrar o fechamento. |
| `delegar` | Com `false` e projeto ativo, use as skills e a fila no chat principal. O calibrador recusa novas delegações. Com `true`, o coordenador pode delegar dentro das autorizações do pedido. |
| `perfil` | `equilibrado`, `economico` ou `uniforme`. A escolha vale para este projeto. |
| `preferencias` | Objeto por ID técnico do agente, com `model`, `model_reasoning_effort` ou ambos. O uniforme guarda as preferências e usa a escolha do chat. |
| `versao` | Versão do formato do arquivo. Mantenha o valor `1` nesta edição. |

Na raiz preparada, rode um dos comandos:

```sh
python -B .agents/tools/config_projeto.py status
python -B .agents/tools/config_projeto.py desativar
python -B .agents/tools/config_projeto.py ativar
```

Também é possível trocar os dois booleanos no editor. A próxima rodada ou delegação relê o arquivo. A pausa é local. O plugin continua instalado no Codex e agendamentos já cadastrados continuam sob controle do agendador.

Para trocar o perfil ou as preferências, edite o JSON e peça **“Reaplique o setup do ZAIP-AIOS neste projeto”**. O setup sincroniza os TOMLs. Abra um novo chat quando o Codex precisar recarregar os agentes. Também é possível pedir **“Use o modo econômico neste projeto”**. As opções explícitas do setup atualizam o mesmo arquivo.

Exemplo de `preferencias` para o papel de engenharia de integração:

```json
{
  "zaip-agent-integrator": {
    "model_reasoning_effort": "high"
  }
}
```

Ao atualizar um projeto anterior, o instalador recupera o perfil e as preferências do último setup. A partir daí, este JSON contém as escolhas desejadas, e `.agents/zaip-aios/version.md` registra o que o instalador aplicou. Um arquivo inválido exige correção antes de aplicar as opções. Execute `status` para verificar sua leitura. [Critérios do esforço por papel e tarefa](../../coordenar-trabalho/references/calibracao.md)
