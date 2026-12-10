# Controlador de contingência

Execute estes comandos em uma terceira máquina com Python 3. Os dois primeiros criam dados sintéticos e consultam seu estado. Use diretórios novos e externos à saída gerada.

```sh
python3 scripts/lab_adapter.py init /tmp/pair-fixture --stack produto
python3 scripts/failover.py status /tmp/pair-fixture/controller.json /tmp/pair-journal
python3 scripts/failover.py promote /tmp/pair-fixture/controller.json /tmp/pair-journal --from A --to B --operation fixture-1
python3 scripts/failover.py status /tmp/pair-fixture/controller.json /tmp/pair-journal
```

O comando de inicialização prepara a configuração, o adaptador, um banco da autoridade, dois bancos de nó e um ponto de recuperação de laboratório. Veja as etapas de ativação de uma borda HTTP local e os parâmetros do controlador em [contrato](../../promover-vps-de-contingencia/assets/CONTRATO.md). A promoção operacional requer os quatro adaptadores do provedor, verificados por digest, e a integração com a assinatura de concessões de [sign-grant.py](sign-grant.py). Mantenha as chaves de gestão e da autoridade em um local protegido fora das duas VPS.
