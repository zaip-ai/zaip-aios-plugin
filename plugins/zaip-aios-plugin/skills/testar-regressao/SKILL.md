---
name: testar-regressao
description: "Compare o comportamento antes e depois de uma alteração. Separe regressões novas de falhas preexistentes e testes instáveis."
---

# Testar regressão entre versões

Identifique a revisão de referência, a candidata e o risco da mudança com [planejar testes](../planejar-testes/SKILL.md). Se o objetivo é testar uma publicação já ativa, use [testes pós-deploy](../testar-pos-deploy/SKILL.md).

1. Mapeie consumidores diretos e indiretos pelo diff. Selecione jornadas preservadas e registre à parte as mudanças intencionais com o novo aceite. Para correção de bug escreva um caso que falhe na base e passe na candidata.
2. Confira os comandos do projeto antes de executá-los. Rode a mesma suíte em duas cópias isoladas com dados fictícios reiniciados, relógio e semente controlados. Registre diferenças de runtime, dependências e opções de configuração. Não execute scripts externos sem revisão e isolamento.
3. Compare por ID de caso as saídas, erros e efeitos persistidos. Inclua limites, usuário sem permissão e repetição quando aplicáveis. Se a tela passa mas a fila recebe duas mensagens, a jornada falhou. Repita divergências com a mesma semente e preserve a primeira falha.
4. Classifique cada par. Sucesso seguido de falha indica regressão. Duas falhas equivalentes indicam defeito anterior. Falha seguida de sucesso sugere correção. Caso ausente, resultado alternante ou ambiente incomparável fica inconclusivo.

Entregue revisões, comando, casos cobertos, resultado de cada lado, evidência mínima e risco residual. Bloqueie o aceite quando houver regressão crítica, falha impeditiva anterior ou jornada obrigatória sem resultado. Reexecute o caso e as rotas vizinhas depois da correção.

## Comparar resultados locais

Se o projeto já exporta resultados, preserve o relatório original. Para comparar os casos obrigatórios com Python 3.10+, use o [comparador local](./scripts/comparar.py). Converta os resultados para dois JSONs no formato abaixo, com IDs técnicos sem dados pessoais. Cada lista contém uma ou mais repetições de `ok`, `pulado` ou `falha:CODIGO`. Use um código estável por tipo de falha.

```json
{"versao":"r1","suite":"checkout-v3","casos":{"login":["ok"],"saldo":["falha:total"]}}
```

Execute `python -B scripts/comparar.py base.json candidata.json` na pasta desta skill. A saída 1 indica falha na candidata, 2 indica entrada inválida, suíte diferente ou cobertura inconclusiva e 0 indica sucesso nos pares fornecidos. Um caso ausente nas duas entradas só pode ser detectado conferindo a lista planejada. A comparação não executa a suíte nem libera a publicação.

Para uma conta ou usuário demo, use [preparar demonstração](../preparar-demonstracao-sistema/SKILL.md). Reuse o cadastro e o login existentes. Se a modalidade estiver incerta, esclareça antes de alterar dados ou criar infraestrutura.
