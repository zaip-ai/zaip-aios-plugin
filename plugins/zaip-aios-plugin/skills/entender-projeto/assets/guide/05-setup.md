# 05 · Setup do projeto

## Como controlar o funcionamento nesta pasta?

### Leia a configuração atual

Abra a engrenagem e escolha Configurar projeto ou peça “Mostre as configurações deste projeto”. Verifique se o ZAIP-AIOS está ativo nesta pasta e se o agente pode dividir o trabalho com outros agentes. Deixe senhas e chaves fora da configuração.

### Controle o fluxo e a delegação

Na primeira instalação, o projeto e a delegação vêm ativos. Ao desativar apenas a delegação, o chat principal ainda pode usar a fila e os métodos. Ao desativar o projeto, o chat continua disponível, mas novas execuções, retomadas e delegações ficam suspensas. Quem já assumiu um trabalho pode fechar o registro.

### Escolha a orquestração

No modo Executive, o padrão inicial, Dave coordena o trabalho e envolve a direção em pedidos complexos. Direct começa no próprio chat. Hierarchical encaminha o pedido pelo diretor da área. Se baixar uma proposta de configuração, revise o arquivo e peça para aplicá-lo. Confira a mudança no projeto.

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
