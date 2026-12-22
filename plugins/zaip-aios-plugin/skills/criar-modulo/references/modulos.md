# Engenharia modular para novos produtos e legado

O padrão de referência usa um repositório oficial por produto ou domínio independente. Frontend e backend compartilham o histórico e a fila, com entradas e builds separados. Um produto pode operar sozinho ou participar de uma experiência integrada por contratos versionados. Core privado, identidade, mensageria, credenciais e outros serviços estratégicos conservam suas fronteiras. Adapte as responsabilidades ao perfil aprovado do projeto.

## Onde colocar cada mudança

| Local de referência | Responsabilidade | Como verificar |
| --- | --- | --- |
| `apps/frontend`, `apps/backend`, `apps/site` | Compor as telas, a API, os workers ou o site existente. Criar só as superfícies usadas. | O site não importa a aplicação privada. O navegador não recebe implementações de servidor. |
| `modules/<nome>/frontend` e `backend` | Interface e adaptadores da funcionalidade. | Usar contratos para atravessar a fronteira. Testar permissões também no servidor. |
| `domain`, `contracts` e `index.ts` do módulo | Regra independente e tipos públicos. As aplicações usam `frontend/index.ts` e `backend/index.ts` separados. | Outro módulo usa apenas o contrato público. Evite índices que reexportam as duas superfícies. O domínio não conhece Hono, SQL ou fornecedores. |
| `testing` do módulo | Simuladores, dados inventados e testes de comportamento. | A aplicação real não importa o simulador. Mantenha testes unitários junto da regra. |
| `packages`, `tests/e2e` | Bibliotecas técnicas compartilhadas e jornadas entre aplicações. | Verificar a direção `apps → modules → packages` e o resultado visto pelo consumidor. |

Em operações maiores, separe comandos, consultas, portas e adaptadores. Consultar não grava nem publica eventos. Um comando crítico define quem pode executar, repetição segura, concorrência, auditoria e reversão. O servidor confirma conta ativa, produto, permissão e, se aplicável, habilitação e limite da funcionalidade. A medição de uso vincula custos à operação e à tentativa. A cobrança aplica o plano sem duplicar uma venda por repetição técnica. Uma funcionalidade comercial pode reunir vários módulos.

## Adaptar um projeto em uso

1. Abra a arquitetura da equipe, os manifestos, lockfiles, testes e a configuração de build. Mapeie o equivalente local das pastas. Uma API pequena pode dispensar interface. Se as aplicações já estiverem em repositórios separados, preserve os históricos, teste ambos os consumidores e trate a consolidação como migração própria.
2. [Audite a arquitetura](../../auditar-arquitetura-projeto/SKILL.md) e [mapeie as dependências](../../mapear-dependencias-codigo/SKILL.md). Escolha uma funcionalidade e registre caminho anterior, destino, contrato, consumidores, teste de caracterização e ação de retorno.
3. Exemplo de migração de um quadro de tarefas. Tire do componente a consulta direta ao serviço de métricas. Defina o contrato de leitura dos campos que a tela usa. Injete um adaptador real na aplicação e uma implementação fictícia no ensaio. Preserve a rota anterior enquanto houver consumidores e mantenha a regra de permissão no servidor.
4. Use a [simulação de movimentos](../../modularizar-funcionalidade/references/mover.md) antes de editar. Corrija aliases, exportações e entradas de build. Compare o resultado anterior com o novo em sucesso, dados vazios, falha e acesso negado. A simulação só reorganiza caminhos e referências compatíveis. O agente precisa ajustar os contratos e a lógica.
5. [Teste o módulo isolado](../../validar-isolamento-modulo/SKILL.md) e novamente dentro do produto. Integre uma fatia por vez. Se falhar, recoloque o adaptador ou entrada anterior e preserve as mudanças simultâneas. Remova a ponte só depois de verificar todos os consumidores.

## Exemplo executável

Use Python 3.11+, Node 22.13+, npm e uma cópia confiável do TypeScript 5.9.3. Aponte `ZAIP_TYPESCRIPT` para o caminho absoluto de `typescript/lib/typescript.js` fora da área em análise. Na falta dessa cópia, instale em uma pasta de ferramentas separada com `npm install --ignore-scripts --no-audit --no-fund --save-exact typescript@5.9.3` quando autorizado. Não carregue o compilador recebido de terceiros.

Na pasta da skill use o [gerador](../scripts/modulos.py). Substitua PRODUTO pelo caminho absoluto. A primeira linha cria uma pasta nova. A segunda mostra como acrescentar outro módulo em um produto existente. A terceira confere a árvore local do módulo agenda em ambos os perfis.

```text
python -I -B scripts/modulos.py iniciar PRODUTO agenda
python -I -B scripts/modulos.py criar PRODUTO reservas
python -I -B scripts/modulos.py conferir PRODUTO agenda
```

O [modelo](../assets/modelo/package.json) inclui React, Vite, TypeScript, Hono e lockfile. Não altera os scripts de um produto existente. Ao adicionar um módulo, conecte os pontos públicos aos consumidores reais e incorpore seus testes ao comando da equipe. O exemplo inicial usa Vite para a demonstração com dados fictícios e Hono em memória. Use `npm ci --ignore-scripts` somente para insumos revisados em ambiente autorizado, depois `npm run typecheck`, `npm test`, `npm run build` e `npm run dev`. Use `--offline` na instalação para um cache já preparado. Confira o seletor da tela e as quatro respostas. Não publique a demonstração como aplicação de produção.

## Manifesto privado e autorização

`modules/<nome>/module.json` usa `schema` 1. Registre nome, versão, entradas públicas, dependências, verificações e se o módulo admite exportação. `exportable: false` bloqueia o fluxo modular. Os perfis em `external` determinam o teto de acesso. O responsável confere o escopo de cada contratação antes de preparar uma cópia.

- `frontend` permite editar a tela. O recorte recebe uma API simulada no caminho da API, sem código do domínio ou backend real.
- `completo` inclui a implementação local de API e domínio listada. A identidade, o acesso a dados e os provedores continuam simulados.
- Cada perfil contém `editaveis`, `apoio` e `novos`. Cada mapa relaciona o destino externo à origem interna. Liste caminhos exatos em ASCII, relativos à raiz. Para edição e criação, mantenha o mesmo caminho em ambos os lados. O apoio pode substituir arquivos por simuladores de `testing/`. Não exporte o manifesto. O arquivo `ESCOPO.json` contém só as três listas ordenadas de caminhos externos. Quando o mapa mudar, atualize esse escopo e revalide os perfis.
- O exemplo autoriza um novo `frontend/Label.tsx`. Depois da incorporação, mova o caminho de `novos` para apoio ou edição no próximo escopo. Não reutilize uma vaga ocupada. Em contratação de backend, prepare um perfil próprio que exclua a tela real quando desnecessária.
- Os campos descritivos de dependências e testes orientam a revisão. O gerador confere os perfis, o escopo, o lockfile e o grafo do recorte. Não executa comandos descritos no manifesto ou na entrega.

Antes de compartilhar, substitua o briefing do exercício e siga o [ciclo externo](../../preparar-projeto-externo/references/fluxo.md). O agente deve interromper a liberação se faltar revisão de conteúdo, permissão, simulação ou execução isolada.
