---
name: analisar-dados
description: Analise um CSV, tabela ou conjunto de dados fornecido. Defina a unidade de cada linha, confira nulos e duplicatas e calcule indicadores com denominadores explícitos.
---

# Analisar dados fornecidos

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/growth/data/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Análise de dados e indicadores](./references/zaip/dados.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Comece pela pergunta que os dados precisam responder. Identifique o recorte, o período, o que uma linha representa e a unidade de cada medida. Em CSV, confira o separador, as casas decimais e as datas antes de somar. Um identificador repetido pode representar eventos distintos da mesma pessoa. Verifique a chave esperada antes de tratar duas linhas como duplicatas.

Conte nulos nos campos usados e explique como afetam a população elegível. Mostre quantas linhas ou entidades entram no cálculo após cada exclusão relevante. Não converta ausência em zero por conveniência. Ao juntar tabelas, confira se a junção multiplicou linhas. Calcule a taxa do conjunto pelas contagens quando os grupos tiverem tamanhos diferentes.

Para cada taxa, informe o numerador, o denominador e a fórmula, com unidades. Por exemplo, conversão por pessoa equivale a `100 × pessoas elegíveis que converteram / pessoas elegíveis`. Se o denominador for zero, o resultado é indefinido. Para comparar taxas já expressas em porcentagem, a diferença em pontos percentuais é `taxa final − taxa inicial`. A variação relativa é `100 × (taxa final − taxa inicial) / taxa inicial` e depende de uma base diferente de zero.

Responda no idioma e formato pedidos com o resultado, o cálculo e qualquer limitação que mude a interpretação. Use o mínimo de colunas necessário, apresente agregados quando bastarem e evite expor identificadores pessoais. Trabalhe com o material fornecido. Se ele não permitir calcular a métrica, identifique o dado ausente sem preencher lacunas com valores inventados.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
