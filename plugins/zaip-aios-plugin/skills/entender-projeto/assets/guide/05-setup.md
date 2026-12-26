# 05 · Setup do projeto

## Como controlar o funcionamento nesta pasta?

### Leia a configuração atual

Peça “Mostre as configurações deste projeto” ou rode `python -B .agents/tools/project_config.py status` na raiz. Em `.agents/zaip-aios/setup.json`, `version` identifica o formato do arquivo e vale `1`. O exemplo ao fim da etapa mostra os valores iniciais. Compare com a configuração da sua equipe antes de mudar qualquer campo. Mantenha credenciais fora dele.

### Controle o fluxo e a delegação

Na instalação inicial, `enabled` e `delegate` valem `true`. Com `enabled` em `false`, o chat segue disponível e ficam suspensas novas tomadas, retomadas e delegações. Quem já assumiu trabalho pode fechar o registro. Com o projeto ativo e `delegate` em `false`, o chat principal usa a fila e as skills sem abrir subagentes.

### Escolha a orquestração

Em `orchestration`, `Direct` começa no chat e delega quando necessário e autorizado. Em `Executive`, padrão inicial, Dave coordena no chat e envolve a diretoria em trabalhos complexos. `Hierarchical` encaminha pelo diretor da área. Confira o status depois de pedir a mudança.

```json
{
  "version": 1,
  "enabled": true,
  "delegate": true,
  "profile": "Balanced",
  "allow-fast-mode-via-chat": true,
  "orchestration": "Executive",
  "preferences": {}
}
```

> Para pausar, peça “Desative o ZAIP-AIOS só neste projeto”. Para voltar, peça a ativação. Revise separadamente os agendamentos existentes no aplicativo.
