# Contexto e informações por área

## Onde ler e onde escrever

No projeto preparado, consulte `python .agents/tools/task_queue.py mapa` para resolver cada caminho de área abreviado abaixo. O resolvedor seleciona a fonte vigente no checkout. Consulte a área relacionada à tarefa, o mapa em `knowledge/README.md` e as regras aplicáveis da área e da subárea. Não crie uma memória geral, índice genérico, ficha por área ou catálogo de entregas por padrão. Arquivos antigos, inclusive `docs/zaip/empresa.md` e `docs/zaip/memoria.md`, podem conter informações úteis: leia-os quando pertinentes e preserve-os, sem migração ou exclusão automática.

| Assunto | Pasta da área | Exemplos de fonte existente |
| --- | --- | --- |
| Empresa e negócio | `.agents/context/business/` | perfil da empresa, modelo de negócios e definições vigentes |
| Marca | `.agents/context/product/knowledge/branding/` | plataforma de marca e Brandbook |
| Design | `.agents/context/product/knowledge/design/` | guia de design, tokens e componentes |
| Marketing | `.agents/context/growth/knowledge/marketing/` | estratégia e materiais de campanha |
| Vendas | `.agents/context/growth/knowledge/sales/` | playbook e roteiros |
| Growth e RevOps | `.agents/context/growth/` | estratégia e experimentos |
| Operações | `.agents/context/operations/` | procedimentos e configuração das equipes |
| Desenvolvimento | `.agents/context/technology/knowledge/development/` | stack e convenções |
| Arquitetura | chave `architecture` do mapa (padrão: `.agents/context/technology/knowledge/architecture/`) | arquitetura vigente |
| Dados e mensuração | `.agents/context/growth/knowledge/data/` | indicadores e dicionário de dados |

## Critério de registro

Guarde apenas informação importante e duradoura que será necessária em outras tarefas, como decisão aprovada, regra de marca, convenção de design ou restrição operacional, ou informação que a pessoa pediu explicitamente para guardar. Prefira editar o documento existente que é fonte daquele assunto. Na área, registre conhecimento em `knowledge/` e regras aprovadas em `rules/`, preservando a subárea. Crie arquivo apenas se faltar fonte adequada e o registro for necessário. Use nome descritivo, conteúdo conciso, escopo, fonte e vigência quando conhecidos. Para informação transversal, escolha uma fonte existente adequada ou a área responsável, sem criar uma memória geral por padrão.

Não registre toda entrega, conversa, plano pontual, tentativa, hipótese passageira ou resultado já disponível no original. Não replique conteúdo entre áreas; quando necessário, faça referência direta à fonte. Atualize a informação vigente em vez de acrescentar entradas repetidas; preserve histórico, conteúdo humano e arquivos existentes, sem apagá-los ou resumi-los automaticamente. Uma consulta não altera arquivos. Separe empresas, projetos e acessos; não grave segredos ou transcrições privadas.

## Documentos e originais

O formato acompanha o pedido e a finalidade. Markdown não exige Word. Para par existente ou necessário, siga `sincronizar-documentos` e compare o conteúdo. Planilhas, imagens, apresentações e outros originais permanecem nos formatos adequados. Se for necessário localizar material, busque primeiro na área e nas fontes adotadas; confira escopo, versão e uso antes de reutilizar.
