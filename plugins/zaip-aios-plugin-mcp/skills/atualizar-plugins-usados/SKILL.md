---
name: atualizar-plugins-usados
description: "Registra os plugins ou conectores que a equipe usou em um projeto. Use para atualizar a lista de plugins usados, documentar o uso de um conector ou manter as recomendações em plugins_usados.md."
---

# Atualizar plugins usados

1. Localize a raiz do projeto indicado e leia seu AGENTS.md. O destino é `.agents/plugins/plugins_usados.md` nessa raiz. Se o pedido for só de consulta ou de recomendação, leia o registro e responda no chat. Para modificar o código ou a versão de um plugin, consulte a skill `atualizar-plugin`.
2. Para cada plugin usado, identifique o nome, a finalidade no projeto e uma evidência. Aceite uma chamada com resultado observado, um recibo ou uma confirmação explícita da equipe sobre o uso. Prefira links relativos a registros que outras pessoas possam conferir. A presença de um serviço na stack, uma chamada pela CLI e a disponibilidade do conector no Codex, isoladamente, são insuficientes para afirmar que o plugin foi usado. Se faltar evidência, peça a informação antes de registrar esse uso.
3. Se faltar o arquivo, crie a pasta e copie o [modelo inicial](assets/plugins_usados.md). Em **Uso confirmado**, mantenha uma linha por plugin. Reconheça diferenças de capitalização e aliases conhecidos, como “conector do GitHub” e “GitHub”. Acrescente finalidades e referências novas à linha existente. Preserve informações anteriores, anotações da equipe e as demais seções. Um pedido repetido com os mesmos dados deve manter o arquivo idêntico.
4. Mantenha sugestões somente em **Recomendações básicas do ZAIP-AIOS**. Cloudflare, GitHub e Supabase são o ponto de partida opcional do modelo. Um plugin pode aparecer nas duas seções se também tiver uso comprovado. Alterar recomendações ou registrar uso exige apenas edição local de Markdown.
5. Antes de salvar, exclua credenciais e dados pessoais do texto a acrescentar. Releia o arquivo após a edição, confira a referência e informe quais linhas mudaram. Se a equipe pedir a retirada de um registro incorreto, ajuste apenas a entrada indicada.

Para registrar uso confirmado na tabela padrão, execute o [utilitário local](scripts/registrar.py) a partir da pasta desta skill. Use o nome canônico que já consta do registro. O comando cria o arquivo a partir do modelo quando necessário.

```text
python -B scripts/registrar.py --projeto RAIZ --plugin "Nome do plugin" --uso "Finalidade observada" --evidencia "Referência verificável"
```

Em caso de escrita concorrente, aguarde e releia o arquivo. Se uma execução interrompida deixar `.plugins_usados.lock`, confira se outro processo ainda está escrevendo antes de remover essa trava. Tabelas personalizadas podem ser mantidas por edição direta.
