# Contexto e informações por área

## Onde ler e onde escrever

No projeto preparado, consulte `python .agents/tools/task_queue.py mapa` para resolver cada caminho de área abreviado abaixo. O resolvedor seleciona a fonte vigente no checkout. Consulte somente a área relacionada à tarefa. Não crie uma memória geral, índice genérico, ficha por área ou catálogo de entregas por padrão. Arquivos antigos, inclusive `docs/zaip/empresa.md` e `docs/zaip/memoria.md`, podem conter informações úteis: leia-os quando pertinentes e preserve-os, sem migração ou exclusão automática.

| Assunto | Pasta da área | Exemplos de fonte existente |
| --- | --- | --- |
| Mídia compartilhada | `.agents/context/media/` | referências a imagens, áudios e vídeos com fonte e permissão de uso |
| Empresa e negócio | `.agents/context/business/` | perfil da empresa, modelo de negócios e decisões aprovadas sobre o negócio |
| Marca | `.agents/context/branding/` | plataforma de marca e Brandbook |
| Design | `.agents/context/design/` | guia de design, tokens e componentes |
| Marketing | `.agents/context/marketing/` | estratégia e materiais de campanha |
| Vendas | `.agents/context/sales/` | playbook e roteiros |
| Growth e RevOps | `.agents/context/growth/` | estratégia e experimentos |
| Operações | `.agents/context/operations/` | procedimentos e configuração das equipes |
| Desenvolvimento | `.agents/context/development/` | stack e convenções |
| Arquitetura | chave `architecture` do mapa (padrão: `.agents/context/development/architecture/`) | arquitetura vigente |
| Dados e mensuração | `.agents/context/data/` | indicadores e dicionário de dados |

O mapa também aceita as áreas opcionais `customer-success`, `administration`, `people`, `finance`, `legal` e `compliance`. Use CS para objetivos das contas e referências ao CRM, Administração para fornecedores e patrimônio, Pessoas para papéis e responsáveis, Financeiro para fontes e critérios de fechamento, Jurídico para obrigações contratuais e Compliance para controles vigentes. Na configuração, identifique os leitores do projeto e a localização dos originais restritos. Cada fonte pode indicar o plugin, a conta e as ações permitidas.

## Critério de registro

Guarde apenas informação importante e duradoura que será necessária em outras tarefas, como decisão aprovada, regra de marca, convenção de design ou restrição operacional, ou informação que a pessoa pediu explicitamente para guardar. Prefira editar o documento existente que é fonte daquele assunto. Só crie arquivo específico na pasta da área quando não houver fonte adequada e o registro precisar existir. Use nome descritivo em inglês, conteúdo conciso, escopo, fonte e vigência quando conhecidos. Para informação transversal, escolha uma fonte existente adequada ou a área responsável, sem criar uma memória geral por padrão.

Não registre toda entrega, conversa, plano pontual, tentativa, hipótese passageira ou resultado já disponível no original. Não replique conteúdo entre áreas; quando necessário, faça referência direta à fonte. Atualize a informação vigente em vez de acrescentar entradas repetidas; preserve histórico, conteúdo humano e arquivos existentes, sem apagá-los ou resumi-los automaticamente. Uma consulta não altera arquivos. Separe empresas, projetos e acessos; não grave segredos ou transcrições privadas.

## Documentos e originais

O formato acompanha o pedido e a finalidade. Markdown não exige Word. Para par existente ou necessário, siga `sincronizar-documentos` e compare o conteúdo. Planilhas, imagens, apresentações e outros originais permanecem nos formatos adequados. Se for necessário localizar material, busque primeiro na área e nas fontes adotadas; confira escopo, versão e uso antes de reutilizar.
