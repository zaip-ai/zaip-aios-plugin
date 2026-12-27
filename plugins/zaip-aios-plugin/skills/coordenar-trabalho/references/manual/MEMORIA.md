# Contexto e informações por área

## Onde guardar e consultar

Use `python -B .agents/tools/task_queue.py mapa` antes de ler ou escrever. Os caminhos lógicos apontam para a mesma fonte em todos os agentes. As seis áreas de `.agents/context/` organizam Conhecimento (`knowledge/`) e Regras (`rules/`). Escolhas ficam em `.agents/decisions/<área>/`. Crie subpastas só quando usadas.

Mapa de cada área em `knowledge/README.md`. Consulte as regras gerais e as da subárea em `rules/` antes de agir. Em Operações, as fontes e a configuração das equipes ficam em `operations/knowledge/project-sources.md` e `operations/knowledge/team-setup.md`.

| Pasta | Responsável | Escopo e exemplo | Onde guardar os demais materiais |
|---|---|---|---|
| `business/` | Dave · CEO | Perfil, modelo de negócios, estratégia e definições empresariais vigentes. Exemplo em `knowledge/company.md`. | Metas numéricas em goals e histórico em memories. |
| `finance/` | John · CFO | Finanças, contabilidade, jurídico, compliance e governança. Exemplo em `knowledge/legal/contract-review.md`. | Contrato assinado no provedor configurado e conhecimento confirmado em finance/knowledge/contracts. |
| `growth/` | Ana · CGO | Marketing, vendas, canais, CRM, tracking e métricas comerciais. Exemplo em `knowledge/sales/playbook.md`. | Pipeline de dados em technology e metas aprovadas em goals. |
| `operations/` | Clara · COO | Administração, pessoas, atendimento, sucesso do cliente e implantação. Exemplo em `knowledge/customer-success/onboarding.md`. | Estratégia de retenção de produto em product. |
| `product/` | Manu · CPO | Produto, branding, design, experiência e retenção. Exemplo em `knowledge/branding/brandbook.md`. | Arquivo do logotipo no provedor configurado e atendimento em operations. |
| `technology/` | Rafa · CTO | Desenvolvimento, arquitetura, infraestrutura, engenharia de dados, segurança e integrações. Exemplo em `knowledge/data-engineering/pipeline.md`. | Definição da métrica comercial em growth. |

Antes de criar conteúdo, procure o original pelo assunto, produto e vigência. A diretoria que mantém a fonte guarda a versão vigente e o playbook. As demais apontam para ela. Entre duas versões do mesmo escopo, prevalece a aprovada e vigente pela área responsável. Se ambas divergirem ou faltar prova da vigência, preserve as duas, suspenda a decisão afetada e solicite confirmação ao responsável. A data de modificação isolada não decide.

Metas aprovadas ficam em `.agents/goals/goals.json`, criado sob demanda. O mandato e os limites de rotinas ficam em `.agents/rules/ceo-mandate.md` e `.agents/rules/autonomy-policy.json`. Resultados e histórico ficam em `.agents/memories/`. Para localizar uma referência antiga, use `python -B .agents/tools/task_queue.py mapa --referencia CAMINHO`.

| Assunto | Pasta da área | Exemplos de fonte existente |
| --- | --- | --- |
| Mídia compartilhada | Armazenamento privado configurado por finalidade | Originais no provedor e fichas autorizadas na área privada do projeto, consultáveis pelo ID |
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

O mapa mantém as especialidades `customer-success`, `administration`, `people`, `legal` e `compliance` nas diretorias responsáveis. Use CS para objetivos das contas e referências ao CRM, Administração para fornecedores e patrimônio, Pessoas para papéis e responsáveis, Financeiro para fontes e critérios de fechamento, Jurídico para obrigações contratuais e Compliance para controles vigentes. Na configuração, identifique os leitores do projeto e a localização dos originais restritos. Cada fonte pode indicar o plugin, a conta e as ações permitidas.

## Critério de registro

Guarde apenas informação importante e duradoura que será necessária em outras tarefas, como decisão aprovada, regra de marca, convenção de design ou restrição operacional, ou informação que a pessoa pediu explicitamente para guardar. Prefira editar o documento existente que é fonte daquele assunto. Na área, registre conhecimento em `knowledge/` e regras aprovadas em `rules/`, preservando a subárea. Crie arquivo apenas se faltar fonte adequada e o registro for necessário. Use nome descritivo em inglês, conteúdo conciso, escopo, fonte e vigência quando conhecidos. Para informação transversal, escolha uma fonte existente adequada ou a área responsável, sem criar uma memória geral por padrão.

Não registre toda entrega, conversa, plano pontual, tentativa, hipótese passageira ou resultado já disponível no original. Não replique conteúdo entre áreas; quando necessário, faça referência direta à fonte. Atualize a informação vigente em vez de acrescentar entradas repetidas; preserve histórico, conteúdo humano e arquivos existentes, sem apagá-los ou resumi-los automaticamente. Uma consulta não altera arquivos. Separe empresas, projetos e acessos; não grave segredos ou transcrições privadas.

## Documentos e originais

O formato acompanha o pedido e a finalidade. Markdown não exige Word. Para par existente ou necessário, siga `sincronizar-documentos` e compare o conteúdo. Planilhas, imagens, apresentações e outros originais permanecem nos formatos adequados. Se for necessário localizar material, busque primeiro na área e nas fontes adotadas; confira escopo, versão e uso antes de reutilizar.
