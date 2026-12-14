---
name: atualizar-plugins-usados
description: "Registrar ou recomendar plugins no repositório, consultar a lista da equipe e atualizar os usos confirmados com evidência."
---

# Atualizar plugins usados

Use `.agents/plugins/project-plugins.md` na raiz indicada. A lista ajuda a preparar a equipe. Todo plugin disponível e autorizado pode ser usado mesmo ausente dela. Consulte a lista apenas para pedidos sobre o registro ou a instalação dos plugins salvos. Para instalar, use [Instalar plugins do projeto](../instalar-plugins-do-projeto/SKILL.md). Para mudar o código ou a versão de um plugin, use [Atualizar plugin](../atualizar-plugin/SKILL.md).

Em consulta, responda sem gravar. Para registrar, preserve o texto da equipe e separe recomendações de uso confirmado. Se faltar o documento, use o [modelo](assets/project-plugins.md).

- **Recomendações do projeto** indicam o que instalar e por quê. Use a prioridade da equipe ou Recomendado quando omitida. Uma recomendação dispensa evidência de uso.
- **Uso confirmado** exige finalidade e evidência de uma chamada observada, um recibo ou confirmação da equipe. O serviço na stack, acesso pela CLI ou disponibilidade no chat são insuficientes.
- **Recomendações básicas** são opcionais. Preserve as sugestões separadas da seleção da equipe.

Use o [gravador local](scripts/registrar.py) a partir desta skill. Exemplos fictícios de operações independentes:

```sh
python -B scripts/registrar.py --projeto RAIZ --plugin Canva --recomendar "Criar peças de campanha" --prioridade Recomendado
python -B scripts/registrar.py --projeto RAIZ --plugin Canva --uso "Revisar o material" --evidencia "Revisão confirmada pela equipe"
```

Confira grafias e aliases antes de registrar. Não grave credenciais, dados pessoais ou o estado local de instalação. Uma remoção solicitada altera só a linha e a seção indicadas. Em tabelas personalizadas, edite o trecho correspondente preservando as demais informações. Se houver concorrência, releia a fonte e reconcilie as mudanças. Confira o resultado e informe o que mudou.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
