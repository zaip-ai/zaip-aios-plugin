# Contexto e informações por área

## Onde guardar e consultar

Use `python -B .agents/tools/task_queue.py mapa` antes de ler ou escrever. Os caminhos lógicos apontam para a mesma fonte em todos os agentes. As oito pastas ficam em `.agents/context/`. Crie subpastas só quando usadas.

| Pasta | Responsável | Escopo e exemplo | Onde guardar os demais materiais |
|---|---|---|---|
| `business/` | Dave · CEO | Perfil, modelo de negócios, estratégia e decisões empresariais vigentes. Exemplo em `company.md`. | Metas numéricas em goals e histórico em memories. |
| `documents/` | Acervo oficial | Documentos oficiais, contratos assinados, certidões, políticas institucionais e modelos. Exemplo em `contracts/registry.md`. | Análise jurídica em finance/legal. Prefira referência externa protegida para documentos sensíveis. |
| `finance/` | John · CFO | Finanças, contabilidade, jurídico, compliance e governança. Exemplo em `legal/contract-review.md`. | Contrato assinado em documents/contracts e permissões em policies. |
| `growth/` | Ana · CGO | Marketing, vendas, canais, CRM, tracking e métricas comerciais. Exemplo em `sales/playbook.md`. | Pipeline de dados em technology e metas aprovadas em goals. |
| `operations/` | Clara · COO | Administração, pessoas, atendimento, sucesso do cliente e implantação. Exemplo em `customer-success/onboarding.md`. | Estratégia de retenção de produto em product. |
| `product/` | Manu · CPO | Produto, branding, design, experiência e retenção. Exemplo em `branding/brandbook.md`. | Arquivo do logotipo em media e atendimento em operations. |
| `technology/` | Rafa · CTO | Desenvolvimento, arquitetura, infraestrutura, engenharia de dados, segurança e integrações. Exemplo em `data-engineering/pipeline.md`. | Definição da métrica comercial em growth. |
| `media/` | Acervo compartilhado | Imagens, logotipos, áudio, vídeo e licenças de uso. Exemplo em `logos/primary.svg`. | Brandbook em product/branding. Referencie mídias sensíveis, com origem e direitos de uso. |

Antes de criar conteúdo, procure o original pelo assunto, produto e vigência. A diretoria que mantém a fonte guarda a versão vigente e o playbook. As demais apontam para ela. Entre duas versões do mesmo escopo, prevalece a aprovada e vigente pela área responsável. Se ambas divergirem ou faltar prova da vigência, preserve as duas, suspenda a decisão afetada e solicite confirmação ao responsável. A data de modificação isolada não decide.

Metas aprovadas ficam em `.agents/goals/goals.json`, criado sob demanda. O mandato e os limites de rotinas ficam em `.agents/policies/ceo-mandate.md` e `.agents/policies/autonomy-policy.json`. Resultados e histórico ficam em `.agents/memories/`. Para localizar uma referência antiga, use `python -B .agents/tools/task_queue.py mapa --referencia CAMINHO`.

| Assunto | Pasta da área | Exemplos de fonte existente |
| --- | --- | --- |
| Mídia compartilhada | `.agents/context/media/` | referências a imagens, áudios e vídeos com fonte e permissão de uso |
| Empresa e negócio | `.agents/context/business/` | perfil da empresa, modelo de negócios e decisões aprovadas sobre o negócio |
| Marca | `.agents/context/product/branding/` | plataforma de marca e Brandbook |
| Design | `.agents/context/product/design/` | guia de design, tokens e componentes |
| Marketing | `.agents/context/growth/marketing/` | estratégia e materiais de campanha |
| Vendas | `.agents/context/growth/sales/` | playbook e roteiros |
| Growth e RevOps | `.agents/context/growth/` | estratégia e experimentos |
| Operações | `.agents/context/operations/` | procedimentos e configuração das equipes |
| Desenvolvimento | `.agents/context/technology/development/` | stack e convenções |
| Arquitetura | chave `architecture` do mapa (padrão: `.agents/context/technology/architecture/`) | arquitetura vigente |
| Dados e mensuração | `.agents/context/growth/data/` | indicadores e dicionário de dados |

O mapa mantém as especialidades `customer-success`, `administration`, `people`, `legal` e `compliance` nas diretorias responsáveis. Use CS para objetivos das contas e referências ao CRM, Administração para fornecedores e patrimônio, Pessoas para papéis e responsáveis, Financeiro para fontes e critérios de fechamento, Jurídico para obrigações contratuais e Compliance para controles vigentes. Na configuração, identifique os leitores do projeto e a localização dos originais restritos. Cada fonte pode indicar o plugin, a conta e as ações permitidas.

## Critério de registro

Guarde apenas informação importante e duradoura que será necessária em outras tarefas, como decisão aprovada, regra de marca, convenção de design ou restrição operacional, ou informação que a pessoa pediu explicitamente para guardar. Prefira editar o documento existente que é fonte daquele assunto. Só crie arquivo específico na pasta da área quando não houver fonte adequada e o registro precisar existir. Use nome descritivo em inglês, conteúdo conciso, escopo, fonte e vigência quando conhecidos. Para informação transversal, escolha uma fonte existente adequada ou a área responsável, sem criar uma memória geral por padrão.

Não registre toda entrega, conversa, plano pontual, tentativa, hipótese passageira ou resultado já disponível no original. Não replique conteúdo entre áreas; quando necessário, faça referência direta à fonte. Atualize a informação vigente em vez de acrescentar entradas repetidas; preserve histórico, conteúdo humano e arquivos existentes, sem apagá-los ou resumi-los automaticamente. Uma consulta não altera arquivos. Separe empresas, projetos e acessos; não grave segredos ou transcrições privadas.

## Documentos e originais

O formato acompanha o pedido e a finalidade. Markdown não exige Word. Para par existente ou necessário, siga `sincronizar-documentos` e compare o conteúdo. Planilhas, imagens, apresentações e outros originais permanecem nos formatos adequados. Se for necessário localizar material, busque primeiro na área e nas fontes adotadas; confira escopo, versão e uso antes de reutilizar.
