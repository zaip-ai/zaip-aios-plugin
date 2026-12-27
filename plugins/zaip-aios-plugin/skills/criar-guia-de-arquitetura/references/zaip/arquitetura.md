# Arquitetura de software ZAIP

Consulte o documento principal `.agents/context/technology/knowledge/architecture/software-architecture.md` ou a fonte vigente identificada pela equipe. Preserve decisões, diferenças locais, histórico e a autoridade de arquivos gerenciados. Consulte o perfil de stack antes de escolher uma tecnologia.

## Descoberta e desenho

Qual jornada deve funcionar, quem pode acioná-la, que comandos e consultas existem e quem detém cada dado? Quais são as entradas, contratos públicos, restrições, integrações e modos de falha? Que parte está proposta, escolhida, implementada ou comprovadamente implantada? Leia os requisitos, módulos, testes e configuração em uso. Uma consulta de arquitetura fica em leitura.

## Como organizar o produto

Use um repositório principal por produto ou domínio, com frontend e backend juntos. Organize cada funcionalidade para que seja possível testá-la e extrair uma cópia mínima sem dividir o produto. Core e serviços estratégicos permanecem isolados, com contratos explícitos e acesso controlado. Não copie essas implementações para o produto ou para entregas externas.

| Caminho de referência | Responsabilidade |
| --- | --- |
| `apps/frontend` | Compor rotas, navegação e telas do produto. |
| `apps/backend` | Compor a API, os workers, os adaptadores e as dependências de execução. |
| `apps/site` | Manter o site independente quando existir. |
| `modules/<nome>/frontend` e `backend` | Reunir a interface e os casos de uso da funcionalidade pelos lados que a utilizam. |
| `modules/<nome>/domain` | Proteger as regras de negócio sem depender da infraestrutura. |
| `modules/<nome>/contracts` e `index.ts` | Expor contratos e operações públicas sem revelar detalhes privados nem enviar código de servidor ao navegador. |
| `modules/<nome>/testing` e `module.json` | Separar os simuladores de teste e declarar o módulo, suas entradas e dependências no manifesto. |
| `packages` | Compartilhar bibliotecas reutilizáveis sem conhecer a aplicação ou as regras privadas dos módulos. |
| `tests/e2e` | Comprovar jornadas entre aplicações. Mantenha os testes unitários junto do código. |

Exemplo. Para calcular o frete, `apps/frontend` monta a tela de `modules/frete/frontend`. A API em `apps/backend` chama a operação pública de frete. A regra em `domain` recebe a tarifa por uma dependência injetada. Nos testes, `testing` fornece uma tarifa fictícia e simula indisponibilidade. Confira preço, arredondamento e erro nos dois ambientes.

## Invariantes para implementar e revisar

- Use `apps → modules → packages`. Aplicações compõem módulos, módulos expõem contratos públicos e packages reúnem bibliotecas reutilizáveis. Registre a raiz de composição de cada módulo. Proíba dependências no sentido inverso e o acesso ao armazenamento ou adaptador privado de outro módulo.
- Em Clean Architecture, domínio desconhece HTTP, banco, sistema de arquivos e fornecedor. Casos de uso orquestram ports. Adaptadores apontam para dentro. Injete relógio, IDs e I/O para testar.
- Em CQRS, comandos modificam estado e consultas só retornam dados. Queries não publicam, não escrevem e não importam ports de escrita. Um comando crítico define autorização, idempotência, concorrência, auditoria e recuperação. A separação lógica vale mesmo com um único banco e processo.
- Entre módulos, use apenas a entrada pública ou os contratos expostos. Evite ciclos, inclusive por aliases e reexportações. Restrinja `testing` aos testes. O site não importa o dashboard nem detalhes privados do backend.
- No perfil de referência, 401 a 800 linhas físicas geram aviso; 801 ou mais, erro. Exclua artefatos gerados, dependências e lockfiles. Uma exceção temporária de legado registra arquivo, teto sem crescimento, responsável, motivo e vencimento.

## Adequar projetos existentes

1. Respeite a stack adotada. Se a aplicação está em outra árvore ou em repositórios separados, identifique caminhos equivalentes, revisões e contratos. A unificação de repositórios exige escopo próprio. Preserve as fronteiras existentes até a migração aprovada.
2. Escolha um fluxo e monte o mapa de origem → destino, consumidor, contrato, dono dos dados e teste. Registre o comportamento anterior, incluindo erro, permissões e efeitos. Por exemplo, mova a regra de `src/controllers/frete.ts` para `modules/frete/domain` e preserve a rota com um adaptador.
3. Migre por fatias reversíveis. Ajuste imports, aliases, exports, build, testes e CI. Compare a mesma jornada antes e depois de cada etapa. Em caso de regressão, redirecione o consumidor ao caminho anterior e reconcilie efeitos persistidos. Retire o adaptador só depois de validar todos os consumidores.
4. Para testar a extração, use uma cópia mínima com contratos, dados fictícios e simuladores, sem credenciais ou acesso à origem. Valide também a integração no produto. A revisão de isolamento não concede autorização para compartilhar.

## Entrega

Produza mapa de limites e fluxos com atores, dono dos dados, dependências, falha, autorização, isolamento e reversão. Registre opção, alternativas, consequência e evidência. Para mudança de topologia, confira diagrama, papéis, rede, persistência, filas, capacidade, backup, observabilidade e recuperação. Preserve histórico relevante e releia a revisão antes de editar. Confira fronteiras, CQRS, perfil e testes com os recursos locais disponíveis. Uma diferença descoberta em infraestrutura gera pendência de adaptação; a revisão documental não concede deploy.
