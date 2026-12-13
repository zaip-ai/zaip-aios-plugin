---
name: promover-vps-de-contingencia
description: "Conduzir ou ensaiar a promoção manual do segundo nó de uma stack de duas VPS com isolamento comprovado do nó antigo, restauração e teste da borda."
---

# Promover a VPS de contingência

Use esta skill quando o operador pedir um ensaio ou uma promoção na topologia de duas VPS. Identifique o ambiente, o nó titular, o reserva, os serviços de escrita, workers e callbacks, a autoridade externa que consegue impedir a retomada do titular e o limite de perda de dados aceito (RPO). Registre a hora do incidente para medir o tempo de recuperação (RTO). Confirme o escopo de operação com base no pedido atual.

O controlador precisa ficar acessível durante a perda de qualquer nó. Seu diretório de estado, os adaptadores executáveis e as credenciais de operador ficam sob administração independente das duas VPS. Uma interrupção da conexão com o titular pode ocorrer enquanto seus workers continuam consumindo. O adaptador de autoridade deve atestar o desligamento e a trava de reinício, ou a revogação efetiva das três capacidades de escrever, consumir e receber callbacks, inclusive após um reboot.

## Ensaio local

Em uma pasta vazia, inicialize dois bancos SQLite com eventos fictícios, um backup e uma autoridade de teste. Os comandos a seguir usam somente a máquina do operador.

```sh
python scripts/lab_adapter.py init ./ensaio --stack exemplo
python scripts/failover.py promote ./ensaio/controller.json ./ensaio/controle --from A --to B --operation ensaio-001
python scripts/failover.py status ./ensaio/controller.json ./ensaio/controle
python scripts/lab_adapter.py status ./ensaio
```

Leia o recibo `controle/ensaio-001.receipt.json`. Ele identifica a cópia, o digest da release, a geração da titularidade, o RPO calculado e o RTO medido. Repetir o mesmo comando retoma a operação e verifica a borda. Após uma falha no meio, preserve o journal e use o mesmo ID. `status` lê o último estágio persistido.

Para um ensaio em máquinas distintas, o adaptador fornece `init ./ensaio --vm vm.json`, que usa SSH para os stores de teste e o supervisor do hipervisor para o fencing. A instalação dos convidados e as condições para usar provedores reais constam no [contrato de adaptadores](assets/CONTRATO.md).

## Operação

1. Confirme a origem, o ambiente e o destino com `authority.observe` e `edge.observe`. Qualifique os quatro adaptadores e um restore do backup antes de configurar o controlador para o ambiente do cliente.
2. Execute `promote` com um ID novo. A aquisição da geração congela a release e impede outro operador de atribuir a mesma titularidade. O controlador verifica isolamento durável antes de restaurar, conceder a escrita e encaminhar tráfego.
3. O restore fixa o backup, a release e o ledger de eventos por digest. O canário verifica um callback e um trabalho de fila ligados ao mesmo ID no destino. Após a confirmação da nova rota, o controlador repete o canário pela borda. Consulte o recibo antes de comunicar a retomada.
4. Mantenha o antigo titular bloqueado. Para religá-lo, prepare antes uma quarentena que persista no boot, revogue credenciais de escrita e assegure que workers e callbacks permaneçam desabilitados. Reintegre-o como reserva após resincronização e teste de restauração. A devolução da titularidade exige uma nova promoção com outro ID.

Use `--incident-at` com o timestamp Unix do primeiro impacto conhecido. Se omitido, o relógio de RTO começa na invocação do controlador. A simulação local e o ensaio QEMU exercitam dados sintéticos. Instalação de duas VPS, proteção da rede e publicação de releases têm seus próprios procedimentos.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
