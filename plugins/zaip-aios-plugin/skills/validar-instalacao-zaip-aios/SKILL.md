---
name: validar-instalacao-zaip-aios
description: "Faça o check-up local da instalação do ZAIP-AIOS. Use para checkup, checagem, auditoria da instalação, QA pós-instalação ou validação do setup neste projeto."
---

# Verificar a instalação local do ZAIP-AIOS

Se o [instalador](../entender-projeto/references/install.md) já retornou a nota nesta operação, use esse resultado e encerre. Não repita o teste. Em pedido ambíguo, confirme qual instalação a pessoa quer conferir.

Para uma checagem avulsa, use Python 3.11+ na pasta desta skill e execute o [verificador](./scripts/checkup.py) em leitura.

```sh
python -B scripts/checkup.py automatico --projeto "RAIZ"
```

Acrescente `--painel` somente para registrar a nota no painel local. A verificação usa cinco grupos de 20 pontos cada.

- Configuração do projeto, versão, preferências e Fast.
- Bloco do ZAIP-AIOS em AGENTS.md, regras, requisitos e ferramentas gerenciadas.
- Estrutura de contexto, memória e mandato.
- Identidade e integridade dos 42 perfis, possíveis colisões no projeto e correspondência do planejador com o organograma.
- Painel local, guias e correspondência entre as tarefas e os indicadores do Brain local e do Dashboard. Se divergirem, proponha sincronizar com `python -B .agents/tools/zaip.py paineis`. Preserve o modo demonstração.

Informe a nota observada. Com 100/100, confirme a instalação local e encerre. Se o projeto estiver desativado, respeite essa preferência. Se houver falha, mostre a causa e o arquivo afetado. Preserve personalizações e só repare a pedido. Confira novamente após a correção.

Não enumere plugins, consulte marketplaces, inspecione rotinas ou agendamentos, altere o cliente, abra conversas ou faça delegações para obter a nota. A pontuação cobre apenas a instalação no projeto. Não afirme que o cliente carregou as skills ou que integrações estão ativas.
