---
name: modularizar-funcionalidade
description: "Separe uma funcionalidade existente do código legado em um módulo extraível dentro do produto. Migre frontend e backend por etapas, mantendo contratos e consumidores ativos."
---

# Modularizar funcionalidade

Use quando uma capacidade existente precisa ganhar um limite próprio. Para simplificar código sem criar esse limite, use [refatorar projeto](../refatorar-projeto/SKILL.md).

1. Consulte a estrutura atual, a stack escolhida e o [guia modular](../criar-modulo/references/modulos.md). [Mapeie dependências](../mapear-dependencias-codigo/SKILL.md) e ligue cada caminho atual ao destino previsto, ao contrato público e ao teste que demonstra equivalência. Marque os arquivos que devem ficar na aplicação.
2. Capture o comportamento antes de mover código. Inclua entrada válida, erro, autorização e efeito persistido. Extraia uma regra por vez, injete os serviços exigidos e mantenha um adaptador compatível para consumidores antigos. Preserve a origem oficial do produto, com frontend e backend juntos. Core e serviços estratégicos continuam isolados.
3. Por exemplo, para modularizar o cálculo de frete, mova a regra do controlador para `modules/frete`. Mantenha a rota e a tela como entradas e substitua o serviço de tarifas por uma interface com simulador nos testes. Compare preço, arredondamento e indisponibilidade do serviço nos dois caminhos. Evite repetir operações com efeito real.
4. Migre um consumidor por vez. Compare os testes de caracterização, o build, os efeitos e a jornada a cada etapa. Se houver regressão, recoloque o consumidor na implementação anterior e confira o estado dos dados. Retire a ponte apenas após comprovar que ninguém mais a usa.

## Ensaiar a movimentação

Consulte o [roteiro de movimentação](./references/mover.md). Configure `ZAIP_TYPESCRIPT` com o caminho absoluto de `lib/typescript.js` de uma instalação confiável do TypeScript 5.9.3, fora do recorte. Separe uma pasta privada só com as fontes TS, TSX, JS ou JSX compatíveis e seus consumidores. Use essa pasta como RAIZ. Guarde o mapa JSON fora dela, com caminhos relativos à RAIZ. Por exemplo, para mover o cálculo de frete, use o seguinte mapa.

```json
{"movimentos":[{"origem":"src/calcular-frete.ts","destino":"modules/frete/domain/calcular-frete.ts"}]}
```

Na pasta desta skill, use o [utilitário de movimentação](./scripts/mover.mjs) com `node scripts/mover.mjs RAIZ MAPA.json` para simular. Confira a prévia. Para materializar a cópia, use `node scripts/mover.mjs RAIZ MAPA.json --aplicar DESTINO` com caminhos absolutos e uma pasta nova fora da origem. A origem permanece intacta. Revise as referências, o diff e a compilação antes de aplicar qualquer mudança ao produto. Mantenha a cópia privada.

Entregue o mapa atualizado, o teste de [isolamento](../validar-isolamento-modulo/SKILL.md), a integração com o produto e o plano de retorno. Se houver solicitação de trabalho externo, passe apenas o recorte aprovado à [preparação](../preparar-projeto-externo/SKILL.md).

Diferencie o objeto antes de mover dados. Para código com o mesmo comportamento use refatorar-projeto. Extração de módulo usa modularizar-funcionalidade. Para diretórios use refatorar-estrutura-pastas e para esquema use refatorar-banco-dados. Para métodos use atualizar-skill. No acervo ZAIP use migrar-estrutura-zaip-aios e preserve o mérito em refatorar-decisoes-antigas. Caracterize consumidores, permissões e retorno antes de escrever.
