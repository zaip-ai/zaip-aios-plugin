# ZAIP-AIOS

O **ZAIP-AIOS** reúne **42 agentes em 5 setores e 20 squads** para planejar, executar e acompanhar o trabalho da empresa no Codex. Você descreve o resultado que espera, indica as fontes e define o que a equipe pode fazer. O agente consulta o contexto relevante e apresenta as entregas com as evidências disponíveis.

[Começar no Codex](#comece-pelo-projeto-aberto-no-codex) · [Consultar a equipe](#os-42-agentes-por-tribo) · [Acompanhar tarefas](#acompanhar-o-trabalho) · [Escolher uma rotina](#como-agendar-uma-rotina) · [Abrir o índice de guias](guide/README.md)

## Central de ajuda local

Abra **Central de ajuda** pelo ícone de interrogação do Dashboard ou em Configurações. **Como usar** abre a etapa da página atual. Ao abrir uma tarefa, uma etapa e uma entrega, use **X** ou **Esc** para voltar uma tela por vez. No Brain, use a central no menu lateral. No Mundi, abra a ajuda junto de Importar planilha. Os guias funcionam offline. Os formulários de atendimento exigem internet.

Para consultar uma transcrição de reunião, conecte o Google Drive privado e confira a pasta **Google Meet** na raiz ou configure a URL da pasta autorizada. Se houver só uma gravação, verifique se a transcrição foi gerada. Veja [como localizar o texto](guide/22-meet.md) e [como revisar propostas e vigência](guide/23-aprovacao.md).

## Como o projeto organiza o conhecimento

Para guardar só a ata, peça “Registre a síntese da reunião, sem análise”. Para investigar um problema, peça “Analise esta reunião e registre os aprendizados com evidências”. Se quiser apenas consultar, acrescente “sem salvar”.

A skill [realizar-analise](../../realizar-analise/SKILL.md) separa a evidência da interpretação e registra a fonte e a revisão da reunião. Na triagem de reuniões, importância e qualidade da evidência são avaliadas separadamente. Um pedido explícito de análise vale também para assuntos de baixo impacto. Cada análise pode gerar zero ou vários destaques. Um insight é uma hipótese, uma pergunta aponta uma lacuna e um aprendizado exige um resultado observado. Consulte [como salvar e retomar](guide/R06-curation.md#resultados-de-uma-análise).

O [guia de curadoria](guide/R06-curation.md) explica como consultar documentos privados, revisar propostas e agrupar tarefas. Cada repositório funciona de forma autônoma. A hierarquia entre repositórios pertence ao Zaip Brain Cloud.

- **Contexto** reúne Conhecimento e Regras em vigor. Consulte primeiro a área envolvida e todas as obrigações aplicáveis.
- **Memórias** reúne conversas, atas, análises e entregas. Guarde originais no armazenamento privado configurado.
- **Decisões** guarda propostas e escolhas por área dona. Uma aprovação só muda o contexto quando a pessoa confirma também o efeito apresentado.
- **Work** reúne jornadas, subjornadas e tarefas. Planeje sem criar agrupamentos artificiais. O refinamento humano leva ao backlog e a autorização de execução libera o cartão. Veja os [exemplos da fila](../../coordenar-trabalho/references/queue.md).
- A pasta **Rotinas** reúne [27 modelos inativos](routines/README.md). A instalação apenas copia os arquivos. Agendar uma rotina exige um pedido específico.

## Como fazer um pedido

Os 42 perfis orientam a consulta ao contexto vigente para questões da empresa. Use `python -B .agents/tools/zaip.py guia contexto` no projeto preparado. A pesquisa `python -B .agents/tools/zaip.py contexto --area growth --find negociação` inclui subáreas e aceita também nomes como `vendas`, `marca`, `CS` e `sucesso do cliente`. A consulta não grava índice nem pesquisa o histórico.

A busca local considera a ação, o assunto e o resultado esperado. Por exemplo, “Descubra em qual etapa perdemos mais clientes” direciona a análise para o abandono por etapa. Os embeddings são opcionais e ficam desligados por padrão.

- **Pedido aberto ou dirigido.** Peça “Compare as campanhas de Meta Ads das últimas duas semanas” ou “Ana, compare as campanhas de Meta Ads das últimas duas semanas”. No modo Executive, Dave coordena o primeiro pedido. No segundo, Ana recebe a demanda diretamente. A busca também funciona pelo nome da skill, sem precisar saber quem é o titular.
- **Contexto sob demanda.** Uma dúvida simples fica no chat. Para localizar uma regra, o agente consulta as políticas da área e do tema. A memória entra na consulta quando você pede histórico, indica um ID ou retoma uma atividade autorizada.
- **Decisões.** Uma proposta registra área, temas, origem e data. A aprovação ou rejeição registra a pessoa responsável e o horário. Para mudar uma política em vigor, confirme o efeito e o escopo da alteração.
- **Jornadas no Brain.** Navegue por empresa, projeto, jornada, subjornada e tarefa. Cada tarefa tem no máximo uma jornada principal. Vínculos secundários permitem navegar sem duplicar contagens. O percentual mede cartões concluídos. Avalie o objetivo pelos critérios da jornada. Confira as sugestões antes de confirmar correções e importá-las no projeto.
- **Validação por risco.** Lite exige uma verificação específica. Default inclui teste e outra modalidade, com uma terceira para mudanças de maior alcance. Critical exige ao menos três verificações, com teste e revisão independente sobre a mesma versão do arquivo. Uma mudança local pode ser concluída localmente. Validar uma entrega não autoriza deploy.

### Painéis e ações do Brain

Abra `ZAIP-AIOS Dashboard.html` e `ZAIP-AIOS Brain.html` na raiz do projeto. O Mundi fica em `.agents/mundi/index.html`. Os painéis funcionam localmente. O Brain começa com uma demonstração e o Mundi processa CSV e XLSX no navegador. Para ler os documentos do projeto, gere uma cópia privada com `python -B .agents/brain/build.py --local` apenas quando autorizado.

No Brain, selecione uma fonte, abra Ações e escolha o objetivo. Para comparar, inclua uma segunda fonte. Confira os trechos, retire dados sensíveis e copie o prompt. Cole manualmente na conversa do projeto certo no Codex. A primeira linha indica a skill. O ID ACT permite vincular a resposta a um registro posterior. Não há envio automático, gravação de memória ou execução de rollback ao copiar.

| Pergunta ou ação | Skill | Responsável | Apoio |
| --- | --- | --- | --- |
| Por que decidimos isso? Como reproduzir a jornada ou verificar a entrega? | `investigar-no-brain` | Bia | Clara, Dave |
| Onde as fontes divergem? Quais as alternativas? | `comparar-fontes-brain` | Bia | Lia, Dave |
| Quem pode ser afetado? | `analisar-impactos-brain` | Rafa | Manu, Nanda, Dave |
| O resultado mudou após a entrega? | `mensurar-impacto-brain` | Gabi | Manu, Dave |
| Analise esta reunião e registre os aprendizados com evidências. | `realizar-analise` | Gabi | Bia, Lia |
| O que a matriz ou o calendário revela? | `analisar-insights-brain` | Gabi | Bia |
| Que aprendizado se aplica a outro caso? | `extrair-aprendizados-brain` | Bia | Clara, Manu |
| Como corrigir uma informação ou atualizar a documentação? | `corrigir-conteudo-brain` | Lia | Clara |
| Como passar decisões antigas para a ficha oficial sem mudar a escolha? | `refatorar-decisoes-antigas` | Lia | Clara, Renata, Dave |
| Como alterar, substituir ou revogar uma decisão? | `revisar-decisao-brain` | Dave | Manu, Renata |
| Como voltar ao comportamento anterior preservando mudanças posteriores? | `planejar-rollback-brain` | Rafa | Nanda, Clara |
| Como preparar a minuta de uma tarefa? | `coordenar-trabalho` | Dave | Manu |
| Como atualizar o catálogo após uma decisão de produto? | `manter-catalogo-produtos` | Bia | Manu |

O responsável orienta o pedido. Consulte os apoios conforme o assunto. Dave conduz a revisão de decisões estratégicas ou que envolvem várias áreas. Se o impacto se limitar a uma área, consulte a diretoria responsável. A indicação na busca não concede autorização para executar mudanças.

Quando uma decisão aprovada mudar um produto ou serviço, use `manter-catalogo-produtos` para refletir o efeito na ficha de `.agents/context/product/knowledge/product-catalog.md`. A ficha resume público, problema, entrega, funcionamento, estágio, condições e fontes. Crie o catálogo na primeira gravação autorizada. Uma hipótese fica na prévia. Uma mudança de oferta atualiza a ficha existente e preserva o histórico no Git.

### Histórico do Brain

O Brain mantém o conteúdo vigente no projeto. Para recuperar um arquivo compartilhável, identifique o commit no Git. Publicar no GitHub depende de autorização. Preserve os dados privados, as cópias locais do Brain e a pasta `.local/` fora da publicação.

A otimização de memórias e tarefas é manual. Peça uma prévia antes de consolidar ou arquivar. Os backups técnicos da instalação ficam separados do histórico do conteúdo.

1. Peça ao Codex “Mostre o impacto de remover esta decisão do Brain, sem alterar arquivos”. Identifique a decisão ou informe o caminho.
2. Para uma prévia local, execute `python -B .agents/brain/historico.py --arquivo CAMINHO --revisao HEAD` na raiz. Substitua `CAMINHO` pelo arquivo relativo. O diagnóstico compara os bytes e indica links diretos em documentos ativos. Confira também IDs, geradores, imagens e testes.
3. Depois de autorizar a remoção, use [Remover conteúdo do Brain](../../remover-conteudo-brain/SKILL.md) e [Reparar referências do Brain](../../reparar-referencias-brain/SKILL.md). Antes de excluir, confirme que a versão foi preservada e migre os vínculos. Se faltar histórico ou houver alterações locais, preserve o original até resolver a divergência.
4. Para conferir uma versão removida, procure o último commit que **contém** o arquivo com `git log --all -- CAMINHO`. Confira com `git show COMMIT:CAMINHO` e use esse commit no diagnóstico. Restaure em uma cópia isolada antes de substituir a versão atual.

### Instalação e busca

**ZAIP-AIOS 6.3.0 · Revisão 3** · O catálogo deste checkout reúne 590 skills. Confira a [consulta de regras e Knowledge por skill](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/propostas/6.3.0/contexto.md). Veja a [revisão de infraestrutura, filas e serviços modulares](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/propostas/6.3.0/infra.md). Consulte o [plano de aceite](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/propostas/6.3.0/aceite.md) e o [guia de uso](guide/README.md). Veja as [mudanças da revisão 3](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/propostas/6.3.0/revisao-3.md) e os [downloads para Codex](https://github.com/zaip-ai/zaip-aios-plugin/releases/tag/v6.3.0). A tabela identifica os arquivos em `dist/6.3.0/r3/`.

Escolha o pacote local conforme o destino. Confira o [plano de verificação](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/propostas/6.3.0/aceite.md) e os endereços dos manifestos. A montagem local não confirma a publicação dos serviços.

| Destino | Arquivo | Identificador e chave MCP | Endereço do suporte |
| --- | --- | --- | --- |
| Portal, edição versionada | `ZAIP-AIOS v6.3.zip` | `zaip-aios-v6-3` | `https://plugin.zaip.com.br/mcp-zaip-aios-v6-3` |
| Portal, cadastro original ZAIP-AIOS | `ZAIP-AIOS v6.3 - cadastro original.zip` | `zaip-aios-plugin-mcp` | `https://plugin.zaip.com.br/mcp-codex` |
| Codex CLI, marketplace local | `ZAIP-AIOS v6.3 - Codex CLI.zip` | `zaip-aios-plugin` | `https://aios.zaip.com.br/mcp` |

Preserve a identidade e a rota de cada cadastro. Consulte o [roteiro de verificação](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/portal-v6.md). A configuração do projeto permite escolher Fast pelo chat do Codex.

A busca local separa o assunto dos limites de execução. Se a primeira opção não for pertinente, confira as alternativas e refine o pedido. Em tarefas com várias áreas, a equipe confere as evidências de cada responsável e preserva os critérios de aceite na recomendação final.

Para ler um guia por partes, use `python -B .agents/tools/zaip.py buscar --ler --trecho 1 "revisar-contrato-comercial"`. Confira o identificador e a numeração no fim do trecho antes de pedir o próximo.

O setup instala uma busca local pelos **590 guias**. Mesmo se o Codex omitir parte da lista inicial, as instruções do projeto pedem a busca antes de executar uma tarefa. O lançador procura Python 3.11 ou superior. A verificação de confiança lê a decisão registrada para a pasta e preserva as permissões.

**Biblioteca de cada agente.** A busca indica um agente para cada uma das 590 skills. São 528 métodos com um titular e apoios quando necessário, 42 fichas vinculadas ao próprio agente e 20 guias de squad com um integrante responsável. Para conferir quem orienta um squad, use `python -B .agents/tools/zaip.py buscar squad-tecnologia-engenharia`. Use `python -B .agents/tools/zaip.py buscar --agente Nanda` para ver a primeira página ou `python -B .agents/tools/zaip.py buscar --agente Nanda --ler "Confira o contrato entre módulos sem editar"` para consultar a tarefa. A busca reconhece também “Nanda, confira o contrato entre módulos sem editar”. Uma consulta apenas por “Nanda” abre a ficha. Veja [como as bibliotecas são geradas e testadas](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/descoberta-setores-552.md).

**Busca por setor.** A busca infere Tech, Growth, Finance, Ops, Produto e assuntos gerais. Use `python -B .agents/tools/zaip.py buscar --setor Tech --pagina 1` para ver oito títulos. Com um pedido, a busca retorna até três sugestões. Acrescente `--ler` para abrir apenas o primeiro guia. É possível repetir `--setor` em pedidos que envolvam várias áreas. Veja o [plano de descoberta por setor](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/descoberta-setores-552.md).

**Contexto e decisões.** No projeto atualizado, execute `python -B .agents/tools/zaip.py otimizar contexto --area product` ou troque `contexto` por `decisoes`. O relatório aponta repetições e diferenças com referências às fontes. Confira exceções e vigência antes de consolidar. Use `--sintese` para uma prévia e `--orcamento 1500` para limitar a saída em bytes. Só use `--atualizar` com autorização para guardar o índice privado. O [ensaio com 600 arquivos](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/auditoria-contexto-552.md) explica as medições.

**Nomes dos subagentes sem hooks.** A rota e a calibração fornecem o perfil e o título completo, por exemplo, **Rafa Diretor de Tecnologia Zaip Agent**. Confira a [identidade da chamada](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/portal-v6.md#identidade-e-teste-de-delegação) em uma conversa nova.

Na raiz do projeto atualizado, teste a busca com `python -B .agents/tools/zaip.py buscar --ler "Separe receita própria e GMV dos clientes"`. O guia esperado é `validar-consumo-cobranca`. O resultado não autoriza cobrar ou publicar. Para conferir o ambiente, execute `python -B .agents/tools/zaip.py python` e `python -B .agents/tools/zaip.py confianca`. Confira a origem da pasta antes de decidir se confia nela. Abra uma conversa nova após atualizar e confirme os perfis reais pelas chamadas e pelos retornos.

Peça “Refatore as decisões antigas no novo padrão usando as memórias e os chats vinculados, só prévia”. [Lia orienta a conversão](../../refatorar-decisoes-antigas/SKILL.md) sem alterar os recibos históricos. [Audite as chamadas dos agentes e os acessos aos dados](#como-auditar-agentes-e-dados) ou [confira segurança, compatibilidade, cobrança e recuperação de uma versão](#como-validar-uma-mudança).

- **WhatsApp**. O ZAIP-AIOS recomenda a Cloud API oficial da Meta. A cada pedido para executar uma integração não oficial, a equipe deve [avisar sobre os riscos e pausar](../../ativar-operacao-autonoma/references/whatsapp.md). Só pode retomar após insistência explícita do usuário em nova mensagem, dentro do escopo permitido. Rotinas automáticas exigem a via oficial verificada.

- **Refatoração modular**. Peça “Mapeie as dependências de agenda, preserve o comportamento e prepare só a tela para trabalho externo”. O [guia com exemplo executável](../../criar-modulo/references/modulos.md) cobre código existente e projetos novos.
- **Desenvolvimento externo com IA**. Peça “Prepare uma cópia isolada só com os arquivos autorizados”. A equipe pode [preparar o recorte](../../preparar-projeto-externo/SKILL.md), [validar a saída](../../validar-projeto-externo/SKILL.md), [revisar o retorno](../../revisar-entrega-externa/SKILL.md) e [integrar em uma branch interna](../../integrar-entrega-externa/SKILL.md). O [exemplo com Git](../../preparar-projeto-externo/references/fluxo.md) usa arquivos de texto, dados inventados e aprovação vinculada à revisão testada. A origem interna continua oficial.
- **Fast pelo chat**. A configuração do projeto permite ou bloqueia o uso de Fast. A seleção do chat principal vale para os subagentes nativos e pode ser alterada a qualquer momento.

## Exemplos de uso por área

- **ZAIP Brain**. Peça “Investigue os documentos desta empresa, resuma o que mudou e me apresente os registros para aprovação”. A pesquisa começa em leitura. O projeto recebe apenas os itens escolhidos. Compare fontes alteradas e preserve as referências completas.
- **Brandbook**. Peça “Prepare o texto no Word e proponha as aplicações”. Após aprovação, produza os dois PDFs, o kit de marca e os mockups. A IA gestora pode virar um plugin privado com o avatar e o guia da empresa. O gerador opcional de PDF usa Python 3.11+, ReportLab, Pillow, pypdf e, para códigos QR, qrcode.
- **Gestão**. Confronte vendas, competência e recebimentos, projete caixa e estime o fôlego da empresa. Audite o preenchimento do CRM e atribua vendas a influenciadores sem duplicação. Para infraestrutura compartilhada, confira versões por repositório e a jornada completa do serviço.

Com **590 habilidades (skills)**, a equipe pode criar campanhas de marketing, acompanhar vendas, melhorar produtos, atender clientes, automatizar processos, analisar margens, gerenciar a infraestrutura de TI e desenvolver sistemas e integrações.

Você define as metas e os limites. Com as ferramentas conectadas e as **rotinas opcionais do Codex**, os agentes podem trabalhar de forma **autônoma e persistente por dias ou semanas**. Podem conferir as vendas toda manhã, ajustar campanhas autorizadas e avaliar os resultados na sexta-feira. A memória do projeto registra decisões e próximos passos para a equipe continuar de onde parou, mesmo em outro chat.

[Baixar o plugin](https://github.com/zaip-ai/zaip-aios-plugin/releases/latest) · [Primeiros passos](#comece-pelo-projeto-aberto-no-codex) · [Retomar e conferir uma entrega](#fila-evidência-e-retomada) · [Orquestração](#modos-de-orquestração) · [Perfis](#qual-perfil-usar) · [Guias do projeto](./guide/README.md) · [Catálogo de skills](manual/CATALOGO.md) · [Kanban](#acompanhar-o-trabalho) · [Painel administrativo](#painel-administrativo-e-governança) · [Plugins da equipe](#preparar-os-plugins-da-equipe)

## Comece pelo projeto aberto no Codex

Para uso em um perfil isolado, escolha o pacote **Codex CLI** da tabela de instalação. Para instalar a distribuição publicada, abra a [release mais recente](https://github.com/zaip-ai/zaip-aios-plugin/releases/latest) e confira o pacote do Codex em **Assets**. Os arquivos **Source code** contêm o código do repositório.

Com o plugin habilitado, você já pode usar os métodos no chat. Para guardar decisões e retomar o trabalho em outras conversas, abra a pasta do projeto no Codex e siga os passos abaixo.

Comece pela prévia em leitura. A atualização preserva instruções personalizadas. Para começar do zero, confirme os itens que sairão de uso. O instalador arquiva `AGENTS.md`, `.agents/`, `.codex/`, `ZAIP-AIOS Dashboard.html`, `ZAIP-AIOS Brain.html`, `.local/dashboard/` e `.local/zaip-aios/` em `.local/zaip-aios-backups/ID/anterior/` antes de recriá-los. A troca abrange também perfis e regras de terceiros dessas pastas. Preserve o backup privado. Só aplique com Python 3.11 ou superior e permissão de escrita.

1. Peça **“Instale o ZAIP-AIOS neste projeto”**. A aplicação já confere a configuração, as instruções e ferramentas, o contexto e a memória, os 42 perfis e o painel. Cada grupo vale 20 pontos. O painel mostra **100/100** quando a instalação local está íntegra. A nota independe de plugins, rotinas e conversas de teste.

2. Ao receber o convite para configurar a empresa, conte o que ela faz e quem atende. Você pode pular essa etapa e pedir **“Continue a configuração da empresa”** depois.
3. Abra um novo chat na mesma pasta para carregar os perfis. Se o Codex solicitar, confirme a confiança na pasta que você reconhece.
4. Faça o primeiro pedido com uma fonte. Por exemplo, **“Use esta exportação do CRM para listar as contas que renovam este mês, com data de renovação e responsável.”**

**Pode personalizar os arquivos do projeto.** Edite os `README.md` e guarde escolhas em `.agents/decisions/<área>/`, evidências em `.agents/memories/` e conhecimento e regras em `.agents/context/<área>/`. A atualização preserva esses textos. O check-up verifica as pastas e a integridade dos arquivos técnicos. Personalizar o conteúdo mantém a nota da instalação.

**Já usa o ZAIP-AIOS?** Peça “Mostre a prévia da atualização deste projeto e aponte conflitos”. Preserve uma cópia privada e confira as personalizações antes de aplicar. A apresentação em `.agents/zaip-aios/README.md` é para a equipe. O agente só a consulta quando você pede explicitamente. As preferências de orquestração, perfil, velocidade, delegação e pausa ficam em `.agents/zaip-aios/setup.json`.

**Quer organizar o projeto em Work?** O instalador cria Work em projetos novos. Em projetos existentes, peça “Mostre como migrar o Brain para Work sem alterar os dados”. Confira o [inventário de migração](../../migrar-estrutura-zaip-aios/SKILL.md), as [regras de transição](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/propostas/6.2.0/contratos.md) e a [reversão](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/propostas/6.2.0/reversao.md). Se usar Brain Cloud, confirme a leitura de Work e Backlog antes de migrar. A conversão dos dados exige autorização separada.

[Guia de instalação](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/portal-v6.md#check-up-de-instalação) · [Configuração do projeto](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/portal-v6.md#velocidade-e-orquestração) · [Política de privacidade do ZAIP-AIOS](https://zaip.com.br/zaip-aios/privacidade/)

Sem uma pasta acessível, inclusive em chats no Dot, você pode continuar a conversa com os recursos disponíveis. A memória deste projeto exige uma pasta preparada e acesso de escrita. Para saber o que está disponível, peça **“Confira se posso guardar decisões neste projeto”**.

## Modos de orquestração

A orquestração define **quem recebe o pedido, quem executa e quem confere o resultado**. O modo padrão é **Executive**. A comparação abaixo vale quando você pede um resultado sem indicar um agente ou squad.

### O mesmo pedido nos três modos

> Use este CSV do Meta Ads para calcular o custo por lead de cada campanha. Ordene a tabela do menor para o maior.

| Modo | Quando escolher | Como a equipe atende esse pedido |
| --- | --- | --- |
| **Direct** | Prefere resolver no chat e delegar só quando necessário. | **Chat principal**. O próprio chat calcula os valores e entrega a tabela. |
| **Executive** (padrão) | Alterna entre tarefas simples e projetos complexos. | **Dave → Enzo → Dave**. Enzo, especialista em mídia paga, calcula os valores. Dave entrega a tabela. |
| **Hierarchical** | Quer validação da diretoria até em execuções simples. | **Dave → Ana → Enzo → Ana → Dave**. Ana, diretora de Growth, orienta Enzo e confere os cálculos antes da entrega. |

Em **Executive** e **Hierarchical**, o chat principal assume o papel de Dave, o CEO. Se você pedir uma investigação sobre por que o custo por lead dobrou, Dave envolve a diretoria responsável em ambos os modos. Uma dúvida como “O que é custo por lead?” pode ser respondida diretamente nos três modos.

**E se o pedido envolver várias áreas?** Para avaliar se vale aumentar a verba sem perder margem, Dave pode consultar Ana sobre o desempenho da campanha e John, diretor financeiro, sobre o orçamento. Cada diretor valida os dados da sua área. Dave reúne as conclusões em uma recomendação. Alterar a verba exige autorização específica.

### Como mudar de modo

- **No chat**, pergunte “Qual é a orquestração deste projeto?” ou peça “Mude a orquestração para Direct”. Para voltar ao padrão, peça “Use a orquestração Executive neste projeto”.
- **No painel**, abra `ZAIP-AIOS Dashboard.html` → **Configurar projeto** → **Orquestração**. Escolha o modo e clique em **Salvar proposta de configuração**. Revise o arquivo e peça ao Codex “Aplique o `zaip-setup.json` neste projeto”. Exportar a proposta ainda não altera o projeto.
- **No terminal**, execute na raiz do projeto preparado. O primeiro comando consulta o estado atual. O segundo muda o modo para `Hierarchical`.

```sh
python -B .agents/tools/project_config.py status
python -B .agents/tools/project_config.py Hierarchical
```

O campo `orchestration` em `.agents/zaip-aios/setup.json` guarda a escolha só para esse projeto. A atualização preserva o modo escolhido. Se o campo estiver ausente, vale `Executive`.

### Quando a rota muda

- **Agente ou squad indicado.** O pedido “Enzo, calcule o custo por lead deste CSV” vai direto a Enzo, mesmo em Hierarchical.
- **Sem delegação.** Diga “Faça sem delegar” para manter esse pedido no chat. Com `delegate: false` ou sem suporte a subagentes, o chat aplica os métodos da equipe sem revisão independente.
- **Projeto pausado.** Com `enabled: false`, o chat segue normalmente, sem acionar o fluxo do ZAIP-AIOS.

### Opções do instalador e simulação

Para escolher já na instalação, use `--orchestration Direct`, `--orchestration Executive` ou `--orchestration Hierarchical` na prévia e na aplicação. Para simular o exemplo de mídia paga com o modo ativo, use o planejador na raiz do projeto.

```sh
python -B .agents/tools/zaip.py orchestration --tipo simples --papel Enzo --host sequencial
```

O planejador simula o pedido sem chamar agentes. Use Python 3.11+ também após a instalação. Em uma delegação, confira `chamadas_planejadas` e o objeto `chamada` do calibrador. Para Rafa, o papel é `zaip-agent-builder` e o nome de tarefa é `rafa_diretor_de_tecnologia_zaip_agent`. O nome visível pode variar por cliente. O [guia de delegação](../../coordenar-trabalho/references/escolher-equipe.md) explica como tratar um papel ausente.

O check-up confere os 42 perfis, as identidades duplicadas e a correspondência entre o planejador e o organograma. A nota local não comprova que uma sessão já aberta recarregou os perfis. Confira as chamadas e os retornos em uma nova conversa na pasta do projeto. Leia `rotas` junto com `execucao`. Em Direct, por exemplo, Enzo aparece como referência de mídia paga, mas `execucao` indica `chat` para esse cálculo simples. [Modos de orquestração](#modos-de-orquestração) · [Quem decide](#quem-decide)

## Qual perfil usar

**Orquestração, perfil e velocidade são independentes.** `Executive` distribui o trabalho, `Balanced` ajusta o esforço e `allow-fast-mode-via-chat` permite escolher Fast.

**Na dúvida, comece com o Balanced.** Ele já vem ativo na primeira instalação. O perfil define como o ZAIP-AIOS escolhe o modelo e o esforço de raciocínio dos agentes que recebem tarefas. Os mesmos 42 especialistas e suas skills continuam disponíveis nos três perfis.

| Perfil | Quando escolher | Como funciona | O que dizer no chat |
| --- | --- | --- | --- |
| **Balanced** | Sua equipe alterna tarefas simples e decisões importantes. | A maioria dos agentes ajusta o esforço conforme o impacto da tarefa. Conferir uma lista exige menos análise que planejar uma migração de dados. | “Volte ao perfil Balanced neste projeto.” |
| **Economic** | Você faz muitas tarefas de rotina, como organizar registros ou resumir reuniões. | Reduz o esforço nas tarefas comuns e críticas dos agentes que se ajustam à tarefa. As leves já usam o nível baixo. A economia real depende do trabalho. | “Use o perfil Economic neste projeto.” |
| **Uniform** | Você já escolheu o modelo e o esforço no chat e quer que toda a equipe siga essa escolha. | Os agentes seguem a configuração da conversa quando o aplicativo permite. Em outro chat, acompanham a escolha daquele chat. | “Use o perfil Uniform neste projeto.” |

O Balanced e o Economic usam **GPT-6.3 Astra** por padrão e respeitam as preferências individuais dos agentes. O Uniform guarda essas preferências para quando você voltar a um dos outros dois perfis.

Para conferir, pergunte **“Qual perfil está ativo neste projeto?”** A escolha fica salva na pasta e é mantida nas atualizações. Depois de trocar, abra um novo chat na mesma pasta para carregar a configuração. [Níveis de esforço e exemplos de tarefas](guide/R02-agent-effort.md)

### Velocidade dos agentes

Em instalações novas, `allow-fast-mode-via-chat` começa em `true`. O ZAIP mantém a velocidade do chat. Peça “Ative o Fast” ou “Desligue o Fast” no Codex. A troca vale a partir do próximo turno. Sem controle pelo chat, escolha Fast ou Standard no seletor. A atualização preserva um bloqueio explícito. Para liberar a escolha em um projeto que já tinha `false`, use `python -B .agents/tools/zaip.py project_config permitir-fast`. Para bloquear, use `bloquear-fast` e volte a Standard. Reabra o projeto após mudar a permissão.

Com `true`, você escolhe [Fast ou Standard no chat](https://learn.chatgpt.com/docs/agent-configuration/speed). Fast pode consumir mais franquia. Os [subagentes nativos seguem o chat raiz](https://learn.chatgpt.com/docs/agent-configuration/subagents). Voltar a Standard mantém a permissão. Na atualização, o valor legado `fast` vira permissão e a linha `service_tier` do ZAIP é removida. Preferências manuais e regras da organização continuam valendo.

### Quando usar o modo persistente

O modo persistente vale só para o trabalho solicitado e mantém o perfil do projeto. Defina a meta, o critério de conclusão e um limite. Por exemplo, **“Use o modo persistente por até 30 minutos para descobrir por que os totais divergem. Termine quando conseguir explicar a diferença por pedido.”** O agente verifica se o aplicativo e o perfil permitem esse modo, testa hipóteses e relata o que conseguiu comprovar. [Modo persistente](../../coordenar-trabalho/references/persistencia.md)

## Como as camadas se complementam

| Tipo | Nome | Responsabilidade |
| --- | --- | --- |
| Modelo de IA (*AI model*) | Modelo selecionado no Codex | Interpreta o pedido, avalia as evidências e usa as ferramentas disponíveis. O [perfil do projeto](#qual-perfil-usar) orienta a escolha de modelo e esforço nas delegações. [Critérios técnicos](../../coordenar-trabalho/references/calibracao.md) |
| Ambiente de execução (*AI harness*) | Codex | Conecta o modelo ao projeto. Oferece acesso a arquivos, terminal, skills e subagentes conforme as permissões da sessão. Ao delegar uma tarefa ou agendar uma rotina, é o Codex que realiza a chamada ou mantém o agendamento. |
| Metodologia de trabalho | ZAIP-AIOS | Define como os agentes e squads usam o contexto da empresa, guardam decisões na memória e organizam entregas. A jornada define o resultado. Uma subjornada detalha uma frente quando necessário. A fila preserva dependências e aprovações de cada tarefa. Quem executa registra o resultado e as evidências na própria tarefa. |

## Como um pedido encontra a equipe certa

Uma *skill* descreve um método de trabalho. Um agente é um especialista, um *squad* reúne os papéis necessários a uma entrega e uma tribo agrupa squads da mesma área.

| Quando você conhece… | Exemplo de pedido | Como o Codex pode atender |
| --- | --- | --- |
| O resultado | “Paguei e continuo sem acesso. Descubra o que aconteceu.” | Usa o método que cruza checkout, pagamento, fatura, assinatura e direito de uso. [Diagnóstico de cobrança e acesso](../../diagnosticar-cobranca-e-acesso/SKILL.md) |
| O especialista | “Vera, confira a cobrança desta assinatura.” | Consulta a ficha de Vera e escolhe o método pela pergunta. Para delegar, confere se o perfil está disponível no chat. [Skill de Vera](../../especialista-vera-payments-billing/SKILL.md) |
| A equipe | “Acione Payments e Billing para investigar este chamado.” | Consulta a composição do squad e combina quem investiga, quem precisa ser consultado e quem assume a próxima ação. [Skill do squad](../../squad-gestao-payments-billing/SKILL.md) |

No caso **“paguei e continuo sem acesso”**, Nina mantém o ID do chamado. Vera verifica se os registros pertencem ao mesmo cliente, conta e ambiente. Dois avisos sobre o mesmo pagamento exigem conferir quantos lançamentos foram liquidados. Com fatura quitada e assinatura vigente, Danilo pode investigar o provisionamento. Se o cadastro de direitos estiver indisponível, o resultado identifica a última etapa comprovada e a consulta que falta. Nina encerra após confirmar o acesso ao produto correto. Maia acompanha o impacto na renovação quando houver risco para a conta.

Cada um dos 42 agentes e dos 20 squads tem uma skill própria. Se você conhece apenas o problema, descreva o resultado que espera. A skill de coordenação consulta o contexto e indica quem conduz o trabalho, quais especialistas precisam participar e que evidência encerra a entrega. Um chat pode aplicar um método em leitura. A participação de um especialista como executor ou revisor depende de atuação observada. [Catálogo de métodos](manual/CATALOGO.md) · [Coordenação do trabalho](../../coordenar-trabalho/SKILL.md)

Outros pedidos incluem analisar concorrentes, priorizar contas de prospecção e adaptar conteúdo aprovado para vários canais. Para revisar o próprio projeto, você pode pedir uma auditoria das automações ou verificar onde duas skills cobrem o mesmo trabalho.

## Acompanhar o trabalho

Peça **“Mostre o Kanban do projeto”** para ver as tarefas, seus estados e documentos vinculados. Em **Jornadas e curadoria**, confira vínculos sugeridos e confirmados. No terminal, execute `python .agents/tools/task_queue.py kanban --markdown` na raiz do projeto. Para consultar um total, peça **“Quantas tarefas concluímos nesta semana?”**. [Estados, vínculos e critérios de aceite](../../coordenar-trabalho/references/queue.md)

## Analisar áudio e vídeo

Anexe a gravação e peça o resultado que deseja. Por exemplo, **“Onde a negociação travou nesta ligação?”**, **“Quais cortes desta live funcionam como Reels?”** ou **“Compare esta execução com o procedimento da equipe.”** Os 15 métodos de análise de gravações indicam os trechos que sustentam cada conclusão. A cobertura depende do acesso do cliente ao som e à imagem. [Catálogo por tarefa](manual/CATALOGO.md)

## Construir um negócio com Alpa Canvas

Peça **“Monte comigo um Alpa Canvas para testar uma ideia de negócio.”** A oficina aplica o método de David Alpa em nove etapas. Começa pelo problema e pela jornada atual do cliente, passa pela proposta de valor e pelo MVP e acompanha os testes de preço, vendas e entrega. O agente redige a etapa com você e espera sua confirmação. O pitch deck final reúne 15 slides e identifica o que foi observado, o que é projeção e que teste falta para sustentar cada hipótese. [Oficina de Alpa Canvas](../../montar-alpa-canvas/SKILL.md)

## Instalar ou recuperar uma stack em VPS

Para adotar um servidor, comece por [instalar em uma VPS](../../instalar-stack-1-vps/SKILL.md) e [proteger os acessos](../../proteger-stack-1-vps/SKILL.md). O perfil de duas máquinas combina [instalação do par](../../instalar-stack-2-vps/SKILL.md), [segurança entre nós](../../proteger-stack-2-vps/SKILL.md) e [promoção da contingência](../../promover-vps-de-contingencia/SKILL.md).

Os dois perfis compartilham os procedimentos de [domínios e rotas](../../configurar-dominios-da-stack/SKILL.md), [Supabase por ambiente](../../configurar-supabase-por-ambiente/SKILL.md) e [ensaio de restauração](../../ensaiar-restauracao-da-stack/SKILL.md).

Nos templates, a homologação opera sob demanda no modelo de uma VPS, com limite agregado de recursos. No modelo de duas VPS, o nó ativo mantém a homologação disponível. Os templates incluem o [Bull Board para acompanhar filas BullMQ](../../configurar-bull-board/SKILL.md), frontend Cloudflare, banco e autenticação Supabase, monitoramento e recuperação.

## Monitorar a VPS e publicar um projeto Compose

Peça **“Mostre a CPU e a memória da VPS e abra o consumo por projeto no Grafana.”** O painel usa métricas do host e dos serviços Compose coletadas pelo Prometheus. Para atualizar um backend na Hostinger, o fluxo conecta o plano Terraform, quando necessário, ao deploy do projeto pelo GitHub Actions e à checagem da versão no destino. [Monitoramento com Grafana](../../monitorar-infraestrutura/SKILL.md) · [Implantação na Hostinger](../../planejar-infraestrutura/SKILL.md)

## Operar infraestrutura, APIs e MCPs

Para [resumir o consumo do servidor](../../resumir-consumo-servidor/SKILL.md), peça o uso de CPU, memória e disco. O padrão é de seis horas e o período pode ser ajustado.

Para verificar a cobertura do backend, peça **“Quais serviços estão sem logs, métricas ou painéis no Grafana?”**. A auditoria aponta as lacunas por serviço. [Auditoria de cobertura](../../auditar-cobertura-grafana/SKILL.md)

Peça **“checkup VPS1”**, **“checkup VPS2”** ou **“checkup de segurança”** conforme o ambiente que deseja avaliar. [Critérios e exemplos de uso](../../checkup-infra/references/aceite-vps.md)

Confira a instalação com o [check-up de infraestrutura](../../checkup-infra/SKILL.md). O agente pode [reconciliar Terraform](../../reconciliar-infra-terraform/SKILL.md), [checar disponibilidade](../../checar-disponibilidade-kuma/SKILL.md), [consultar dados no Grafana](../../consultar-metricas-grafana/SKILL.md) e [medir capacidade](../../testar-capacidade-servidor/SKILL.md). Documente APIs com [Swagger UI](../../documentar-api-swagger/SKILL.md). Para integrações de negócio, escolha [MCP remoto com tools próprias](../../criar-mcp-remoto/SKILL.md). Cada plugin ZAIP para OpenAI inclui o [MCP exclusivo de suporte](../../criar-mcp-plugin-openai/SKILL.md) desde o primeiro ZIP.

## Preparar um PDI para cada líder

Peça **“Monte um PDI para cada líder com o Nine Box, os feedbacks e as preferências de trabalho.”** Cada plano conecta uma prioridade a uma experiência real, ao apoio esperado do gestor e a uma meta verificável. Na revisão, traga as observações do período para comparar o resultado com a linha de base e decidir o próximo ajuste. [PDI de liderança](../../montar-pdi-de-lideranca/SKILL.md)

## Pesquisar perfis DISC e MBTI entre líderes

Peça **“Planeje uma pesquisa com os líderes de vendas e operações para melhorar a passagem de clientes.”** A oficina prepara o convite e as entrevistas, interpreta os relatórios que cada pessoa escolher compartilhar e cruza preferências com episódios reais. A devolutiva ajuda as áreas a combinar uma mudança e observar o resultado. [Oficina DISC e MBTI](../../pesquisar-perfis-disc-mbti/SKILL.md)

## Montar um sistema de avaliação Nine Box

Peça **“Monte um piloto Nine Box para a equipe de operações.”** A oficina define três níveis para cada eixo, entrega a matriz e uma ficha de evidências e ajuda a preparar a calibração entre gestores, a devolutiva e a revisão dos planos de desenvolvimento. [Avaliação Nine Box](../../montar-avaliacao-nine-box/SKILL.md)

## Preparar uma conversa de feedback

Peça **“Ajude-me a dar um feedback sobre a última entrega usando QOICA.”** Conte o episódio e o efeito observado. A skill ajuda a preparar uma fala, ouvir a perspectiva da pessoa e propor um acordo sobre o que melhorar ou repetir. Você também pode colar um rascunho para revisão ou ensaiar a conversa. [Feedback QOICA](../../preparar-feedback-qoica/SKILL.md)

## Investigar um problema recorrente

Peça **“Monte uma espinha de peixe para investigar por que os pedidos perdem o horário da coleta.”** Informe o efeito observado e traga exemplos com e sem a falha. A oficina desenha os ramos, procura evidências que diferenciem as causas possíveis e ajuda a verificar se a correção reduziu a recorrência. [Diagrama de Ishikawa](../../montar-diagrama-de-ishikawa/SKILL.md)

## Escolher um canvas para preencher

| Pedido | Oficina |
| --- | --- |
| Use as notas das entrevistas para separar o que os clientes dizem e fazem. | [Mapa da Empatia](../../montar-mapa-da-empatia/SKILL.md) |
| Qual hipótese pode derrubar a ideia e como podemos testá-la esta semana? | [Canvas da Validação](../../montar-canvas-da-validacao/SKILL.md) |
| Faça uma SWOT para decidirmos se vale atender uma segunda região. | [Análise SWOT (FOFA)](../../analisar-swot/SKILL.md) |
| Quero empreender com o que já sei fazer e com quem conheço. Ajude-me a chegar ao primeiro pedido. | [Effectuation](../../aplicar-effectuation/SKILL.md) |
| Preencha o Business Model Canvas da minha operação de serviços recorrentes. | [Business Model Canvas](../../montar-business-model-canvas/SKILL.md) |
| Monte um Canvas da Proposta de Valor a partir das entrevistas com compradores. | [Canvas da Proposta de Valor](../../montar-canvas-proposta-de-valor/SKILL.md) |
| Ajude a preencher o Lean Canvas da startup e a escolher a hipótese mais arriscada. | [Lean Canvas](../../montar-lean-canvas/SKILL.md) |
| Preencha um MVP Canvas que caiba em duas semanas de teste manual. | [MVP Canvas](../../montar-mvp-canvas/SKILL.md) |

Pode começar com uma ideia ou colar um quadro parcial. O agente propõe a redação dos blocos, identifica o que depende de evidência e ajuda a escolher a próxima pergunta ou teste.

## Planejar um projeto com PM Canvas

Peça **“Monte comigo um PM Canvas para reduzir o tempo de atendimento da nossa unidade.”** O agente começa pelas justificativas, pelo objetivo SMART e pelos benefícios. Ele propõe uma redação com os dados disponíveis, dá um exemplo e espera sua confirmação. As próximas rodadas tratam do produto, das pessoas, das entregas e, por fim, dos riscos, prazos e custos. Depois da quinta aprovação, você recebe os 13 blocos consolidados. Para retomar, indique o canvas e a última etapa aprovada. [Oficina de PM Canvas](../../montar-pm-canvas/SKILL.md)

## Escrever copy e montar ofertas

Para transformar uma oferta aprovada em material de campanha, peça **“Adapte este convite para e-mail e WhatsApp. Preserve as condições e escreva uma chamada para cada canal.”** O agente entrega as peças para revisão. [Escrever copy](../../escrever-copy/SKILL.md)

Para trabalhar a oferta em si, peça **“Avalie esta proposta pelos quatro pilares de Hormozi, mostre o que enfraquece a oferta e reescreva a mensagem de vendas.”** A avaliação mostra as evidências sobre resultado desejado, confiança, tempo e esforço. A rubrica ZAIP atribui até 100 pontos; quando faltam dados, informa a cobertura e o intervalo possível. A copy usa as condições confirmadas. [Criar oferta irresistível](../../criar-oferta-irresistivel/SKILL.md)

## Quem decide

Para alterar o conhecimento vigente, a pessoa responsável confirma o efeito exato em Context. A autorização de trabalho ou a aprovação de um recibo histórico tem outro alcance. Consulte `guia policies` para conferir escopo, exceções e vigência.

O responsável humano define o mandato em `.agents/rules/ceo-mandate.md`. O mandato começa vazio. Nele, a empresa pode delegar decisões com escopo, limites e vigência. O parecer, a decisão e a evidência ficam na task, e a fila indica quem precisa decidir.

| Tribo | Direção | Decisões dentro da alçada delegada |
| --- | --- | --- |
| Finance | John · CFO | Caixa, cobrança, conciliação, margem e prioridades financeiras dentro do orçamento autorizado. |
| Growth | Ana · CGO | Canais, aquisição, vendas, experimentos de campanha e distribuição da verba comercial. |
| Ops | Clara · COO | Capacidade de entrega, implantação, atendimento, pessoas, fornecedores e auditoria de entregas. |
| Produto | Manu · CPO | Portfólio, prioridades de produto, marca, experiência, ativação e instrumentação. |
| Tech | Rafa · CTO | Implementação, infraestrutura, segurança, integrações, manutenção e recuperação de serviços. |

**Dave é o CEO operacional.** Ele mantém a estratégia em `business/`. A lotação no squad Finance não muda o destino dos documentos nem as alçadas das cinco diretorias. Uma consulta entre áreas continua com o diretor de origem. Se uma campanha exigir adiar uma implantação contratada, Ana e Clara apresentam alternativas, impacto e prazo a Dave. Ele decide quando o conflito cabe no mandato executivo. Uma decisão reservada, uma assinatura pessoal ou uma ampliação das próprias alçadas volta ao responsável humano. Gastos, contatos externos, mudanças de acesso e deploys exigem autorização aplicável e permissão no sistema de destino. [Matriz de decisões e exemplos](guide/R05-decisions.md)

Em chamadas por nome atual, use o papel técnico da ficha. Se a pessoa usar um nome antigo, considere também a função que ela pediu. Dani qualifica leads, Dan mantém infraestrutura em nuvem e Danilo integra dados. “Paula de RH” chega a Marina e “Ana de auditoria” chega a Paula. Ana dirige Growth e Robert cuida de marca. John responde por finanças e Dave pela direção executiva. Pergunte qual entrega a pessoa deseja quando nome e cargo indicarem papéis incompatíveis.

## Os 42 agentes por tribo

As cinco tribos estão organizadas por squad principal. Clique no nome para abrir a ficha de atuação. Para delegar pelo identificador técnico, consulte o [índice de papéis nativos](manual/INDICE.md#nomes-completos-das-delegações).

No perfil Balanced, 38 agentes usam esforço dinâmico conforme a tarefa. Quatro têm esforço fixo por função. Lia em `low`, Elisa em `medium`, Luiz e Nanda em `high`. Dani, Gui, Nina e Sol passam a usar a escala dinâmica. A escala dinâmica usa `low` para tarefas leves, `medium` para normais e `high` para críticas. [Guia de esforço e exemplos por agente](guide/R02-agent-effort.md)

### Growth · 9 agentes

| Foto | # | Persona / função | Especialidade | Squad principal | Esforço no Balanced e motivo |
| :---: | ---: | --- | --- | --- | --- |
| <img src="https://zaip.com.br/organograma/retratos/lucia.webp" alt="Retrato de Lucia" width="180"> | 1 | [**Lucia**](manual/agentes/agent-marketing-analyst.md) / Estrategista de marketing | Transforma ofertas em campanhas com público, mensagem e canal definidos. | Marketing de Conteúdo e Comunidade | Dinâmico. Adaptar uma chamada aprovada é leve. Planejar uma campanha com resultados divergentes exige relacionar público, mensagem e canal. |
| <img src="https://zaip.com.br/organograma/retratos/sol.webp" alt="Retrato de Sol" width="180"> | 2 | [**Sol**](manual/agentes/agent-social-community.md) / Gestora de redes sociais e comunidade | Planeja a pauta das redes e encaminha as conversas da comunidade. | Marketing de Conteúdo e Comunidade | Dinâmico. Organizar pautas é leve. Adaptar a mensagem pede leitura de contexto. Responder publicamente pela marca produz efeito externo. |
| <img src="https://zaip.com.br/organograma/retratos/enzo.webp" alt="Retrato de Enzo" width="180"> | 3 | [**Enzo**](manual/agentes/agent-paid-media.md) / Especialista em mídia paga | Compara campanhas pagas pelo custo e pela qualidade das oportunidades. | Aquisição e Performance | Dinâmico. Conferir uma janela de atribuição é pontual. Redistribuir verba exige comparar volume e qualidade das conversões. |
| <img src="https://zaip.com.br/organograma/retratos/iris.webp" alt="Retrato de Iris" width="180"> | 4 | [**Iris**](manual/agentes/agent-cro-experimentation.md) / Especialista em otimização de conversão | Desenha testes de conversão e avalia quando há evidência para adotar uma variante. | Aquisição e Performance | Dinâmico. Registrar uma hipótese é leve. Interpretar um teste com mudança de público ou falha de medição exige rever seu desenho. |
| <img src="https://zaip.com.br/organograma/retratos/dani-sdr.webp" alt="Retrato de Dani" width="180"> | 5 | [**Dani**](manual/agentes/agent-sdr.md) / SDR de qualificação de leads | Qualifica leads no CRM e prepara a passagem para vendas. | Vendas e Parcerias | Dinâmico. Conferir uma origem no CRM é leve. Qualificar indícios contraditórios pede análise. Abordar o lead ou agendar a reunião produz efeito externo. |
| <img src="https://zaip.com.br/organograma/retratos/aaron.webp" alt="Retrato de Aaron" width="180"> | 6 | [**Aaron**](manual/agentes/agent-sales-specialist.md) / Especialista em vendas | Conduz a descoberta comercial e define o próximo passo da venda. | Vendas e Parcerias | Dinâmico. Revisar uma pergunta de descoberta é pontual. Mudar os critérios de passagem exige cruzar objeções e desempenho dos vendedores. |
| <img src="https://zaip.com.br/organograma/retratos/theo.webp" alt="Retrato de Theo" width="180"> | 7 | [**Theo**](manual/agentes/agent-business-development.md) / Executivo de desenvolvimento de negócios | Identifica parceiros e transforma oportunidades em propostas de colaboração. | Vendas e Parcerias | Dinâmico. Localizar um interlocutor é leve. Preparar uma abordagem de parceria exige entender interesses, histórico e o próximo passo. |
| <img src="https://zaip.com.br/organograma/retratos/gabi.webp" alt="Retrato de Gabi" width="180"> | 8 | [**Gabi**](manual/agentes/agent-data-analyst.md) / Analista de dados de receita | Analisa o funil de receita e compara canais e coortes. | Dados e RevOps | Dinâmico. Recalcular o CPL com entradas conhecidas é leve. Explicar uma divergência entre CRM e financeiro exige revisar coortes e denominadores. |
| <img src="https://zaip.com.br/organograma/retratos/sarah.webp" alt="Retrato de Ana" width="180"> | 9 | [**Ana**](manual/agentes/agent-growth-strategist.md) / Diretora de Growth | Prioriza canais e investimentos de aquisição pelo retorno observado. | Dados e RevOps | Dinâmico. Conferir um indicador é simples. Priorizar canais exige conciliar custo, qualidade das oportunidades e retorno. |

### Ops · 8 agentes

| Foto | # | Persona / função | Especialidade | Squad principal | Esforço no Balanced e motivo |
| :---: | ---: | --- | --- | --- | --- |
| <img src="https://zaip.com.br/organograma/retratos/paula.webp" alt="Retrato de Marina" width="180"> | 10 | [**Marina**](manual/agentes/agent-people-operations.md) / Analista de Recursos Humanos | Organiza a integração e a movimentação de pessoas na empresa. | Pessoas e Administração | Dinâmico. Organizar um roteiro genérico é delimitado. Uma comunicação individual com dados protegidos exige conferir conteúdo, acesso e destinatário. |
| <img src="https://zaip.com.br/organograma/retratos/caio.webp" alt="Retrato de Caio" width="180"> | 11 | [**Caio**](manual/agentes/agent-service-delivery.md) / Gerente de implantação | Coordena a implantação do escopo contratado até o aceite do cliente. | Implantação e Entrega de Serviços | Dinâmico. Conferir um entregável é delimitado. Alterar o escopo pode afetar o aceite do cliente e o faturamento. |
| <img src="https://zaip.com.br/organograma/retratos/lia.webp" alt="Retrato de Clara" width="180"> | 12 | [**Clara**](manual/agentes/agent-general-operations.md) / Diretora de Operações | Distribui a capacidade de entrega e resolve dependências entre equipes. | Implantação e Entrega de Serviços | Dinâmico. Atualizar um responsável é simples. Corrigir uma fila entre equipes exige entender o impacto na etapa seguinte. |
| <img src="https://zaip.com.br/organograma/retratos/clara.webp" alt="Retrato de Lia" width="180"> | 13 | [**Lia**](manual/agentes/agent-text-summarizer.md) / Redatora técnica | Transforma reuniões e procedimentos em instruções que a equipe pode seguir. | Implantação e Entrega de Serviços | Fixo `low`. Atas e notas de versão partem de fontes identificadas. Decisões, responsáveis e mudanças podem ser conferidos diretamente na origem. |
| <img src="https://zaip.com.br/organograma/retratos/maia.webp" alt="Retrato de Maia" width="180"> | 14 | [**Maia**](manual/agentes/agent-customer-success.md) / Gerente de sucesso do cliente | Acompanha os objetivos do cliente e identifica riscos de renovação. | Sucesso do Cliente e Atendimento | Dinâmico. Registrar o próximo contato é simples. Preparar um plano para uma conta em risco exige conciliar histórico, problemas e compromissos. |
| <img src="https://zaip.com.br/organograma/retratos/nina.webp" alt="Retrato de Nina" width="180"> | 15 | [**Nina**](manual/agentes/agent-customer-support.md) / Analista de suporte ao cliente | Faz a triagem de chamados e confirma a solução com o cliente. | Sucesso do Cliente e Atendimento | Dinâmico. Classificar um chamado conhecido é leve. Estimar impacto com relatos incompletos pede análise. Tratar dados protegidos ou responder ao cliente exige maior esforço. |
| <img src="https://zaip.com.br/organograma/retratos/gui.webp" alt="Retrato de Gui" width="180"> | 16 | [**Gui**](manual/agentes/agent-finalizer.md) / Especialista em qualidade de entrega | Define cenários de teste e reúne as evidências para o aceite. | Qualidade e Auditoria da Entrega | Dinâmico. Repetir um critério isolado é leve. Planejar cenários pede análise. Avaliar a liberação para produção exige examinar evidências e lacunas. |
| <img src="https://zaip.com.br/organograma/retratos/ana.webp" alt="Retrato de Paula" width="180"> | 17 | [**Paula**](manual/agentes/agent-auditor.md) / Auditora de qualidade | Reproduz os testes e documenta divergências na entrega. | Qualidade e Auditoria da Entrega | Dinâmico. Reproduzir um cenário conhecido é delimitado. Uma auditoria ampla exige encadear evidências e identificar o que ainda precisa de verificação. |

### Produto · 8 agentes

| Foto | # | Persona / função | Especialidade | Squad principal | Esforço no Balanced e motivo |
| :---: | ---: | --- | --- | --- | --- |
| <img src="https://zaip.com.br/organograma/retratos/manu.webp" alt="Retrato de Manu" width="180"> | 18 | [**Manu**](manual/agentes/agent-orchestrator.md) / Diretora de Produto | Prioriza o portfólio pelo valor esperado, pelas dependências e pelo custo de adiar. | Estratégia e Portfólio | Dinâmico. Atualizar um critério acordado é leve. Priorizar oportunidades exige comparar dependências, impacto e custo de adiamento. |
| <img src="https://zaip.com.br/organograma/retratos/bia.webp" alt="Retrato de Bia" width="180"> | 19 | [**Bia**](manual/agentes/agent-analyst.md) / Gerente de produto | Traduz problemas do usuário em escopo e critérios de aceite. | Estratégia e Portfólio | Dinâmico. Registrar um requisito acordado é leve. Resolver hipóteses conflitantes exige definir escopo e critérios de aceite. |
| <img src="https://zaip.com.br/organograma/retratos/robert.webp" alt="Retrato de Robert" width="180"> | 20 | [**Robert**](manual/agentes/agent-brand-strategist.md) / Estrategista de marca | Define o posicionamento e a voz da marca e os documenta no brandbook. | Branding e Design de Marca | Dinâmico. Conferir uma peça contra o brandbook é delimitado. Rever a plataforma de marca exige avaliar voz, identidade e usos futuros. |
| <img src="https://zaip.com.br/organograma/retratos/lara.webp" alt="Retrato de Lara" width="180"> | 21 | [**Lara**](manual/agentes/agent-brand-designer.md) / Designer de marca | Aplica cor, tipografia e fotografia a peças e modelos reutilizáveis. | Branding e Design de Marca | Dinâmico. Adaptar um template aprovado é delimitado. Definir aplicações para vários formatos exige resolver legibilidade, proporção e consistência. |
| <img src="https://zaip.com.br/organograma/retratos/elisa.webp" alt="Retrato de Elisa" width="180"> | 22 | [**Elisa**](manual/agentes/agent-designer.md) / Designer de produto | Desenha a navegação, os componentes e os estados de cada tela. | Pesquisa e Design de Experiência | Fixo `medium`. Mesmo um componente pequeno exige conciliar navegação, estados de interação e padrões existentes para orientar a engenharia. |
| <img src="https://zaip.com.br/organograma/retratos/ravi.webp" alt="Retrato de Ravi" width="180"> | 23 | [**Ravi**](manual/agentes/agent-ux-researcher.md) / Pesquisador de experiência do usuário | Conduz entrevistas e testes de usabilidade para orientar decisões de produto. | Pesquisa e Design de Experiência | Dinâmico. Organizar notas de uma sessão é simples. Interpretar relatos conflitantes exige considerar a amostra e a recorrência dos problemas. |
| <img src="https://zaip.com.br/organograma/retratos/hugo.webp" alt="Retrato de Hugo" width="180"> | 24 | [**Hugo**](manual/agentes/agent-tracking-specialist.md) / Especialista em mensuração digital | Verifica se cada evento chega ao destino com os parâmetros e o consentimento previstos. | Ativação e Retenção | Dinâmico. Conferir um parâmetro é pontual. Investigar um evento ausente no destino exige seguir consentimento, disparo e recebimento. |
| <img src="https://zaip.com.br/organograma/retratos/mel.webp" alt="Retrato de Mel" width="180"> | 25 | [**Mel**](manual/agentes/agent-product-retention.md) / Especialista em ativação e retenção de produto | Define o primeiro sinal de valor e mede o retorno dos usuários por coorte. | Ativação e Retenção | Dinâmico. Calcular uma coorte definida é repetível. Escolher o marco de ativação exige relacionar uso observado, relatos e retorno. |

### Tech · 10 agentes

| Foto | # | Persona / função | Especialidade | Squad principal | Esforço no Balanced e motivo |
| :---: | ---: | --- | --- | --- | --- |
| <img src="https://zaip.com.br/organograma/retratos/rafa.webp" alt="Retrato de Rafa" width="180"> | 26 | [**Rafa**](manual/agentes/agent-builder.md) / Diretor de Tecnologia | Orienta decisões de arquitetura e define os critérios técnicos da implementação. | Engenharia de Produto e Web | Dinâmico. Documentar uma interface acordada é leve. Planejar uma migração exige avaliar contratos, implantação, observabilidade e recuperação. |
| <img src="https://zaip.com.br/organograma/retratos/nanda.webp" alt="Retrato de Nanda" width="180"> | 27 | [**Nanda**](manual/agentes/agent-reviewer.md) / Engenheira principal de software | Revisa mudanças de software e identifica regressões e incompatibilidades. | Engenharia de Produto e Web | Fixo `high`. Mesmo uma alteração pequena pode quebrar contratos de outros componentes. A revisão exige procurar incompatibilidades e regressões. |
| <img src="https://zaip.com.br/organograma/retratos/doug.webp" alt="Retrato de Doug" width="180"> | 28 | [**Doug**](manual/agentes/agent-frontend.md) / Engenheiro de front-end | Implementa componentes de interface responsivos a partir do design. | Engenharia de Produto e Web | Dinâmico. Ajustar um componente isolado é reversível. Mudar um formulário compartilhado exige verificar validação, telas e estados de erro. |
| <img src="https://zaip.com.br/organograma/retratos/jonny.webp" alt="Retrato de Jonny" width="180"> | 29 | [**Jonny**](manual/agentes/agent-website-developer.md) / Desenvolvedor web | Desenvolve sites e landing pages com foco em carregamento e busca. | Engenharia de Produto e Web | Dinâmico. Corrigir um link é leve. Alterar uma página de conversão em produção exige conferir publicação, navegação e medição. |
| <img src="https://zaip.com.br/organograma/retratos/leo.webp" alt="Retrato de Leo" width="180"> | 30 | [**Leo**](manual/agentes/agent-task-executor.md) / Engenheiro de plataforma | Versiona contratos de integração e testa a compatibilidade com os sistemas consumidores. | Plataforma e Integrações | Dinâmico. Documentar um identificador é pontual. Mudar um contrato de integração exige verificar a compatibilidade de cada consumidor. |
| <img src="https://zaip.com.br/organograma/retratos/tati.webp" alt="Retrato de Tati" width="180"> | 31 | [**Tati**](manual/agentes/agent-refactoring-specialist.md) / Engenheira de refatoração | Refatora o código preservando contratos e comportamento. | Plataforma e Integrações | Dinâmico. Uma alteração local bem coberta é reversível. Uma migração com vários consumidores exige mapear contratos e planejar o retorno. |
| <img src="https://zaip.com.br/organograma/retratos/dan.webp" alt="Retrato de Dan" width="180"> | 32 | [**Dan**](manual/agentes/agent-cloud-engineer.md) / Engenheiro de infraestrutura em nuvem | Mantém os ambientes de nuvem e responde a incidentes de disponibilidade. | TI, Infraestrutura e Segurança | Dinâmico. Consultar disponibilidade é delimitado. Restaurar dados em produção exige avaliar dependências e recuperação. |
| <img src="https://zaip.com.br/organograma/retratos/luiz.webp" alt="Retrato de Luiz" width="180"> | 33 | [**Luiz**](manual/agentes/agent-security-auditor.md) / Auditor de segurança | Audita permissões, credenciais e isolamento de dados entre contas. | TI, Infraestrutura e Segurança | Fixo `high`. Revisar acesso, retenção ou isolamento entre contas exige rastrear controles relacionados, mesmo quando o pedido começa com uma única permissão. |
| <img src="https://zaip.com.br/organograma/retratos/dani.webp" alt="Retrato de Danilo" width="180"> | 34 | [**Danilo**](manual/agentes/agent-integrator.md) / Engenheiro de integração de dados | Integra eventos de produto, CRM e finanças e rastreia cada carga até a origem. | Engenharia de Dados | Dinâmico. Conferir o formato de um evento é pontual. Reprocessar cargas exige preservar a origem e evitar dupla contagem. |
| <img src="https://zaip.com.br/organograma/retratos/will.webp" alt="Retrato de Will" width="180"> | 35 | [**Will**](manual/agentes/agent-backend.md) / Engenheiro de dados | Modela tabelas de clientes, pedidos e receita no data warehouse. | Engenharia de Dados | Dinâmico. Documentar uma coluna é leve. Modelar receita com estornos exige definir o que cada linha representa e validar os totais na fonte. |

### Finance · 7 agentes

| Foto | # | Persona / função | Especialidade | Squad principal | Esforço no Balanced e motivo |
| :---: | ---: | --- | --- | --- | --- |
| <img src="https://zaip.com.br/organograma/retratos/dave.webp" alt="Retrato de John" width="180"> | 36 | [**John**](manual/agentes/agent-financial-strategist.md) / Diretor Financeiro | Compara orçamento, caixa e resultado para orientar a alocação de recursos. | Estratégia, Planejamento e Capital | Dinâmico. Atualizar o realizado em uma previsão é simples. Avaliar necessidade de capital exige relacionar compromissos, datas e cenários. |
| <img src="https://zaip.com.br/organograma/retratos/dave-ceo.webp" alt="Retrato de Dave" width="180"> | 37 | [**Dave**](manual/agentes/agent-chief-executive.md) / Diretor executivo | Arbitra prioridades entre tribos dentro do mandato executivo. | Estratégia, Planejamento e Capital | Dinâmico. Registrar uma decisão é leve. Comparar compromissos de capital e de execução entre áreas exige avaliar alternativas. |
| <img src="https://zaip.com.br/organograma/retratos/ivo.webp" alt="Retrato de Ivo" width="180"> | 38 | [**Ivo**](manual/agentes/agent-finance-operations.md) / Analista de tesouraria e faturamento | Concilia recebimentos, taxas e estornos e acompanha o faturamento. | Financeiro, Contábil e Fiscal | Dinâmico. Conferir uma taxa é delimitado. Explicar o líquido após estornos parciais exige reconciliar pagador, competência e movimentos. |
| <img src="https://zaip.com.br/organograma/retratos/cora.webp" alt="Retrato de Cora" width="180"> | 39 | [**Cora**](manual/agentes/agent-accounting-operations.md) / Analista contábil e fiscal | Confere competência, documentos fiscais e centros de custo no fechamento. | Financeiro, Contábil e Fiscal | Dinâmico. Conferir a competência de um lançamento é pontual. Explicar uma diferença no fechamento exige reconciliar documentos. |
| <img src="https://zaip.com.br/organograma/retratos/helena.webp" alt="Retrato de Helena" width="180"> | 40 | [**Helena**](manual/agentes/agent-legal-operations.md) / Analista de operações jurídicas | Revisa contratos à luz do escopo acordado e acompanha suas obrigações. | Jurídico, Compliance e Riscos | Dinâmico. Localizar um prazo é simples. Comparar obrigações entre minutas exige seguir cláusulas relacionadas e formular a questão para o jurídico. |
| <img src="https://zaip.com.br/organograma/retratos/renata.webp" alt="Retrato de Renata" width="180"> | 41 | [**Renata**](manual/agentes/agent-governance-compliance.md) / Especialista em governança e compliance | Define controles de governança e identifica as evidências exigidas para cada aprovação. | Jurídico, Compliance e Riscos | Dinâmico. Atualizar um aprovador definido é leve. Investigar um desvio entre áreas exige rastrear autoridade, registros e responsáveis pela correção. |
| <img src="https://zaip.com.br/organograma/retratos/vera.webp" alt="Retrato de Vera" width="180"> | 42 | [**Vera**](manual/agentes/agent-payments-billing.md) / Especialista em pagamentos e assinaturas | Concilia cobranças, assinaturas e direitos de acesso ao produto. | Payments e Billing | Dinâmico. Conferir dois identificadores é delimitado. Diagnosticar uma cobrança repetida exige reconstruir a sequência entre assinatura, cobrança e registros internos. |

## Método ZAIP em seis etapas

Você pode começar pelo pedido em linguagem comum. O agente lê o contexto do projeto e escolhe uma skill, como revisar uma oferta ou investigar uma falha de acesso. A skill orienta **como fazer** aquele trabalho. O método ZAIP orienta **como combinar o resultado, executar e conferir a entrega**.

Imagine o pedido “Clientes pagam e continuam sem acesso. Descubra onde isso acontece e prepare uma correção”. As seis etapas aparecem assim no plugin:

| Etapa | Como funciona neste exemplo |
| --- | --- |
| 1. Definição | Identifique quem foi afetado e o que deveria acontecer após o pagamento. Registre o que já se sabe e o que precisa ser investigado. |
| 2. Planejamento | Combine o escopo e o teste de aceite. Um critério da subjornada pode prever que uma conta de teste com pagamento confirmado consiga entrar no produto. Separe o diagnóstico da correção se a segunda entrega depender da primeira. |
| 3. Execução | O agente assume a tarefa autorizada antes de editar. Começa pelo diagnóstico e registra no mesmo ID onde o fluxo falhou. A correção aguarda o aceite do diagnóstico e autorização para o seu escopo. |
| 4. Decisões | Se o diagnóstico revelar que é preciso mudar a política de acesso, identifique quem pode aprovar a mudança. Registre a decisão quando ela ocorrer e atualize o contexto da área quando a nova política passar a valer. |
| 5. Verificação | Refaça o percurso com uma conta de teste autorizada. Confira se ela consegue entrar no produto depois da confirmação do pagamento. |
| 6. Evidências | Na tarefa, associe o resultado observado a cada critério. Se o acesso funcionou e os demais critérios foram atendidos, conclua. Se a conta continua bloqueada, registre o motivo e o próximo passo no mesmo ID. |

### Fluxos resumidos

A fila acompanha **cada tarefa** pelos estados abaixo. Planejamento e verificação são atividades do método. A verificação ocorre enquanto a tarefa está em execução.

```mermaid
flowchart LR
    R[Rascunho] -->|Refinamento humano| L[Backlog]
    L -->|Autorização de execução| P[Pronto]
    P -->|Dependências aceitas e tomada exclusiva| E[Em execução]
    E -->|Evidência por critério| C[Concluído]
    E -->|Motivo e próximo passo| B[Bloqueado]
    B -->|Inspeção e retomada pelo mesmo ID| E
```

O diagrama mostra Work. Em projetos sem Work, a fila mantém suas regras até a migração. No Kanban, Rascunho e Backlog aparecem em Planejamento. Para avaliar uma jornada, compare as evidências de cada entrega com os critérios do grupo e verifique o resultado esperado. Uma proposta aprovada em reunião ainda precisa de confirmação humana do efeito para alterar Context.

### Da conversa ao trabalho executável

Veja como escolher o documento adequado, vincular as tasks e registrar o aceite no [guia de workflow](guide/R01-workflow.md).

| Tipo de pedido | O que registrar | Exemplo |
| --- | --- | --- |
| Consulta pontual | Consulte as fontes em leitura. | “Qual foi o último marco aceito pelo cliente?” |
| Análise ou entrega durável no chat | Consolide o resultado no registro daquela conversa. | “Revise este e-mail de renovação e guarde a redação aprovada.” |
| Task avulsa | Abra um ID com escopo e critérios de aceite antes da primeira edição. | “Atualize a proposta com a cláusula já aprovada.” |
| Jornada com tarefas diretas | Reúna as entregas do mesmo objetivo e identifique as dependências. | “Investigue a queda de conversão. Valide o tracking antes de testar o formulário.” |
| Jornada com subjornadas | Defina público, problema e resultado na raiz. Detalhe escopo, testes e aceite de cada frente nas filhas. | “Reduza o tempo entre o primeiro pagamento e o primeiro acesso ao SaaS.” |

PRD e Spec são anexos opcionais. A aprovação de um documento existente deve ser preservada. Para implementar, confira a autorização de cada tarefa e a revisão da Spec vinculada.

<details>
<summary>Consultar o glossário do método</summary>

| Termo | Significado no plugin |
| --- | --- |
| Regra (*rule*) | Orienta como o agente trabalha. Por exemplo, assumir o card antes de editar. |
| Requisito (*requirement*) | Define uma condição verificável. Registre os requisitos na frente pertinente e na tarefa. Preserve as Specs vinculadas. |
| Critério de aceite | Diz o que alguém deve conseguir observar para aceitar a entrega. |
| Dependência | Identifica a tarefa anterior que precisa ser aceita para liberar a próxima. |
| Tentativa | Registra uma execução da tarefa. Após uma interrupção, o agente inspeciona o que já foi feito e retoma pelo mesmo ID. |
| Evidência | Mostra o que aconteceu na verificação, como o resultado de um teste ou a referência da entrega revisada. |

</details>

### Fila, evidência e retomada

Antes de criar um cartão, localize as jornadas por objetivo e entrega com `python -B .agents/tools/zaip.py jornadas listar --buscar TERMO`. Uma conversa exploratória fica fora da fila. Para trabalho concluído, confira o recibo com `python -B .agents/tools/zaip.py task_queue recibo T-12`, substituindo o ID pelo da tarefa. Compare o ambiente e a evidência de cada critério com o que foi solicitado.

| Quando precisar | O que pedir ao ZAIP-AIOS |
| --- | --- |
| Confirmar uma entrega | “Confira se os arquivos da tarefa T-12 continuam iguais aos que passaram nos testes.” |
| Retomar uma publicação interrompida | “Retome a T-12 e confira se a tag e o ZIP já chegaram ao GitHub. Não repita o envio.” |
| Recuperar um arquivo alterado | “Restaure o manifesto da versão aprovada e rode o teste de novo. Se falhar, desfaça a correção.” |
| Pedir uma segunda revisão | “Antes de começar, configure a tarefa para exigir a assinatura do revisor. Se algum arquivo mudar, peça uma nova revisão.” |
| Dividir um trabalho | “Separe os arquivos de conteúdo e de design. Revise as duas partes antes de integrar.” |
| Consultar uma regra | “Qual é o preço vigente? Mostre a fonte e avise se houver informação conflitante.” |

A recuperação automática exige um arquivo autorizado com o SHA-256 aprovado, que identifica o conteúdo esperado. A revisão assinada exige a chave pública do revisor cadastrada antes da aprovação da tarefa. Para conferir uma publicação, registre o destino na fila antes de enviar. Se o GitHub estiver indisponível ou o conteúdo divergir, a ação continua pendente.

O coordenador pode pedir a saída compacta com `--resumo`. O histórico completo permanece acessível em `python -B .agents/tools/zaip.py task_queue detalhes T-12`. Para usar verificações objetivas e registrar marcos, siga o [guia da fila](../../coordenar-trabalho/references/queue.md).

Uma rodada toma no máximo um card elegível. Os executores precisam compartilhar o mesmo checkout físico em disco local e manter aberto o processo que detém a trava. Uma tentativa em aberto exige inspeção antes da retomada pelo mesmo ID. Para executar a fila em outro chat, consulte os comandos e as condições de recuperação no [guia da fila](../../coordenar-trabalho/references/queue.md).

### Contexto e memória

Peça **“O que ficou pendente nesta conversa?”**. Se estiver em outro chat, informe o ID da conversa ou da tarefa.

| Onde consultar | O que encontrar | Exemplo |
| --- | --- | --- |
| `.agents/context/` | Informações confirmadas que a equipe usa em novos trabalhos, com fonte e vigência. | A definição aprovada de “conta em risco”. |
| `.agents/memories/` | Conversas, reuniões, análises e entregas. | Qual evidência motivou a discussão. |
| `.agents/decisions/<área>/` | Propostas, escolhas e histórico de aprovação ou rejeição. | Quem decidiu e com qual justificativa. |
| `.agents/work/` | Jornadas, subjornadas, tarefas e autorizações em `approvals/`. | Quem autorizou a tarefa e quais evidências faltam. |
| Sistema conectado | Dados atuais da conta autorizada. | Quais clientes se enquadram na definição hoje. |

Com o fluxo ativo e registro permitido, o agente inicia um resumo por chat e registra resultados úteis e pendências. A fila registra os próprios eventos. Para conferir o registro, execute `python -B .agents/tools/conversation.py status` na pasta do projeto. [Consulta e recuperação da memória](../references/conversations.md) · [Recibos da fila](../../coordenar-trabalho/references/queue.md)

**Quando duas fontes discordam**, peça **“Confira os prazos de entrega na área de vendas e mostre onde os textos divergem.”** A busca local sinaliza possíveis conflitos em português e aponta as linhas para conferir. Por exemplo, “48 horas” e “2 dias” são equivalentes. Se outra fonte disser “3 dias”, confirme a regra vigente antes de mudar o contexto.

Os caminhos gerenciados usam inglês. A atualização converte os antigos e sinaliza conflitos de destino. Guarde mídias no provedor configurado e apenas referências autorizadas em Memórias.

## Princípios de engenharia autônoma

No desenvolvimento de software, o agente parte do comportamento esperado e consulta a arquitetura vigente do projeto. Considere uma correção em que o provedor de pagamentos envia duas vezes a confirmação da mesma compra. O cliente deve receber acesso uma única vez. Os princípios abaixo orientam tanto a implementação quanto a revisão dessa mudança.

| Princípio | Aplicação no projeto |
| --- | --- |
| **Clean Architecture** | Mantenha a regra que concede acesso no domínio. Um adaptador traduz a mensagem do provedor e o caso de uso aplica a regra. Assim, um teste pode exercitá-la mesmo com o provedor desconectado. |
| **Separação de comandos e consultas (CQRS)** | Consultar o acesso apenas lê o estado. Conceder acesso é um comando que verifica a autorização e trata a repetição da mesma compra. Essa separação pode existir em um único processo e banco. |
| **Modularização** | Pagamentos confirma a compra e Acesso controla as permissões. Eles se comunicam por um contrato explícito. Cada módulo mantém suas regras e seus dados sob sua responsabilidade. |
| **Autonomia dentro do escopo** | Antes de editar, o agente assume a tarefa autorizada e confere suas dependências. Se descobrir que a correção exige mudar a política comercial ou publicar em produção, solicita autorização específica para essa ação. |
| **Contexto progressivo** | Comece pela política de acesso vigente, pelo contrato do evento e pelos testes do fluxo afetado. Consulte decisões anteriores pelo ID quando elas ajudarem a explicar o comportamento. |
| **Conclusão baseada em evidência** | Envie duas confirmações idênticas em um teste controlado. Verifique se a conta consegue entrar e se existe uma única concessão. Vincule o resultado observado ao critério de aceite da tarefa. |
| **Histórico recuperável** | Registre na mesma tarefa a decisão, os arquivos alterados, o teste e qualquer pendência. Após uma interrupção, o próximo executor usa o ID para inspecionar as mudanças e retomar a tentativa. |

### Arquitetura das aplicações

Em um projeto de software, comece pelo código que já existe e pelas decisões vigentes em `.agents/context/technology/knowledge/architecture/` ou na fonte indicada pelo mapa. O layout abaixo serve de referência para uma aplicação com interface, API e site público. O setup instala a estrutura de trabalho do ZAIP-AIOS. Criar ou reorganizar o código do produto é uma entrega com escopo próprio.

| Caminho de referência no produto | Responsabilidade |
| --- | --- |
| `apps/frontend/` | Interface usada pelo cliente, como a tela que informa se o acesso está liberado. |
| `apps/backend/` | APIs e processos em segundo plano, como o que recebe uma confirmação de pagamento. |
| `apps/site/` | Site público e páginas de aquisição, quando têm publicação própria. |
| `modules/<área>/` | Regras de negócio e contratos públicos de cada módulo, como Pagamentos e Acesso. |
| `packages/<biblioteca>/` | Bibliotecas técnicas reutilizadas por diferentes módulos. |
| `tests/e2e/` | Testes de jornadas que atravessam aplicações, como pagar e conseguir entrar no produto. |

A direção de dependência é `apps → modules → packages`. Aplicações compõem módulos pelos contratos públicos. Cada módulo mantém seus dados e detalhes internos. Em um projeto de marketing, a equipe pode usar contexto, memória e fila para entregar uma campanha sem criar qualquer uma dessas pastas de software.

### Como adequar o código ao padrão

Mantenha frontend e backend no mesmo repositório oficial por produto ou domínio, com entradas separadas. Preserve os limites de serviços estratégicos e as decisões do projeto. Se já houver vários repositórios, trate a consolidação como uma migração própria.

1. Para um projeto existente, [audite a arquitetura](../../auditar-arquitetura-projeto/SKILL.md) e [mapeie as dependências](../../mapear-dependencias-codigo/SKILL.md). Registre o comportamento antes de mover os arquivos.
2. [Modularize uma funcionalidade](../../modularizar-funcionalidade/SKILL.md) por vez. Em trabalho novo, [inicie o projeto](../../iniciar-projeto-software/SKILL.md) ou [crie um módulo](../../criar-modulo/SKILL.md) em uma estrutura existente.
3. [Valide o isolamento](../../validar-isolamento-modulo/SKILL.md) com contratos mínimos e simuladores. Para delegar só a interface, mantenha a API real no produto e compare a entrega com a base exportada e a versão interna atual antes de integrar.

## Como auditar agentes e dados

- “Os subagentes certos trabalharam nesta conversa?” Use [auditar a orquestração](../../auditar-orquestracao-agentes/SKILL.md) para confrontar o plano com nomes, chamadas, retornos e validação pela diretoria. O check-up de instalação cobre os arquivos locais. A participação depende de evidências do cliente.
- “Quem pode gravar no cadastro e quem realmente grava?” Use [auditar fronteiras de dados](../../auditar-fronteiras-dados/SKILL.md) para confrontar a política com permissões e operações observadas por conta, produto e ambiente.

As duas auditorias aceitam evidências sanitizadas em JSON e incluem exemplos e verificadores locais. Um resultado inconclusivo aponta as provas que faltam.

## Como validar uma mudança

Selecione as verificações pelo risco da alteração. O pedido de revisão, teste ou diagnóstico preserva a versão publicada.

- **Antes de publicar**, peça [revisão do código](../../revisar-entrega/SKILL.md), compare [regressões](../../testar-regressao/SKILL.md) e confira a [segurança do artefato](../../validar-seguranca-release/SKILL.md). Quando houver mudança de interface ou esquema, teste [contratos entre módulos](../../validar-contratos-modulos/SKILL.md) e [migração do banco](../../validar-migracao-banco/SKILL.md) em uma cópia descartável.
- **Para regras de produto**, teste [permissões](../../validar-permissoes-produto/SKILL.md) e [consumo e cobrança](../../validar-consumo-cobranca/SKILL.md) com duas contas fictícias. Ao trocar modelos ou instruções, [compare a qualidade da IA](../../avaliar-qualidade-ia/SKILL.md) nos mesmos casos.
- **Para operar a versão**, [planeje a reversão](../../planejar-reversao-release/SKILL.md) antes da mudança. Depois de uma publicação autorizada, [confira a versão](../../checar-deploy-producao/SKILL.md), [teste as jornadas](../../testar-pos-deploy/SKILL.md) e [analise incidentes](../../analisar-incidente-producao/SKILL.md) se houver degradação.

## Onde guardar e consultar

Use `python -B .agents/tools/zaip.py task_queue mapa` antes de ler ou escrever. Os caminhos lógicos apontam para a mesma fonte em todos os agentes. As seis áreas de `.agents/context/` organizam Conhecimento (`knowledge/`) e Regras (`rules/`). Escolhas ficam em `.agents/decisions/<área>/`. Crie subpastas só quando usadas.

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

## Onde encontrar os arquivos

<details>
<summary>Ver a árvore de um projeto novo após o setup</summary>

```text
AGENTS.md
.agents/
├── zaip-aios/
│   ├── README.md
│   ├── setup.json                    Perfil e preferências deste projeto
│   ├── assets/, plugin.json, mcp.json
│   ├── version.md
│   └── guide/README.md              Índice dos guias por assunto
├── skills/                          Métodos instalados no projeto
├── plugins/project-plugins.md        Recomendações e usos confirmados
├── context/
│   ├── business/
│   ├── finance/
│   ├── growth/
│   ├── operations/
│   ├── product/
│   └── technology/
├── decisions/<área>/                Escolhas, propostas e histórico por ID
├── memories/
│   ├── conversations/                Um Markdown por ID de chat, por ano/mês/dia
│   ├── meetings/                     Sínteses e vínculos
│   ├── historical/                   Resumos por ano, a pedido
│   ├── deliveries/                     Um recibo por entrega
│   ├── analyses/                     Análises e seus resultados opcionais
│   │   └── insights/, learnings/, questions/  Cada ficha exige analysis_id verificado
│   ├── prds/                         Anexos opcionais
│   └── specs/                        Especificações opcionais
├── work/
│   ├── approvals/                   Autorizações de tarefas
│   ├── layout.json                   Marcador do formato Work
│   ├── journeys/                     Índice de vínculos, detalhes e medições
│   ├── subjourneys/                  Detalhes das frentes
│   ├── tasks/                        Um JSON por tarefa em qualquer estado
│   └── historical/                   Resumos por ano, a pedido
├── routines/                        27 exemplos inativos. Nenhum agendamento
├── rules/
│   ├── zaip-workflow.md              Como trabalhar no projeto
│   └── ceo-mandate.md                Alçadas da direção
├── requirements/zaip-queue.md         Garantias verificáveis da fila
└── tools/                            task_queue.py, conversation.py e authority.py
.codex/
└── agents/                           Perfis dos subagentes
```

</details>

A árvore inclui arquivos criados sob demanda. Consulte o mapa em `context/<área>/knowledge/README.md`. Guarde fatos em `knowledge/<subárea>/` e condutas em `rules/<subárea>/`. Confira também as regras gerais da área. A presença de um arquivo não comprova aprovação nem vigência.

Consulte `.agents/zaip-aios/guide/` para os procedimentos e o [guia de stack](guide/R08-stack.md) para as dependências. Antes de atualizar a instalação, confira a prévia. Se houver arquivos diferentes com o mesmo destino, preserve as duas versões e resolva a divergência.

Em `.agents/context/`, `growth/knowledge/channels/` identifica os canais e as contas autorizadas, e `growth/knowledge/data/` registra definições de métricas e suas fontes. Uma entrega de área fica no caminho indicado pelo mapa. A tarefa guarda a referência, os testes e o resultado.

Antes de registrar uma referência, consulte `python -B .agents/tools/zaip.py guia drive`. Confira o provedor, a conta e a pasta privada autorizada. Google Drive é a sugestão inicial. O comando `curadoria referenciar` grava a ficha no armazenamento privado do projeto e mantém a leitura das referências antigas.

Na raiz do projeto preparado, estes comandos consultam o mapa efetivo e a fila. Use os caminhos exibidos pelo mapa para localizar as fontes da equipe.

```sh
python .agents/tools/task_queue.py mapa
python .agents/tools/task_queue.py kanban
```

## Grafos de trabalho e Obsidian

**Para saber o que pode começar, consulte a fila.** O grafo de dependências (*Graph Engineering*) descreve quais tarefas precisam ser aceitas antes de outras. Por exemplo, para corrigir o caso “paguei e continuo sem acesso”, a tarefa de testar a correção pode depender da tarefa que a implementa. Registre essa dependência pelo ID ao preparar o card. Na raiz do projeto, leia o Kanban com `python .agents/tools/task_queue.py kanban`. A cada rodada, a fila assume no máximo uma tarefa pronta com os pré-requisitos aceitos. O ciclo de trabalho (*Loop Engineering*) acontece nesse mesmo ID: executar, comparar o resultado com o critério e registrar a evidência ou o bloqueio.

**Para entender de onde veio uma entrega, abra as notas no Obsidian.** O grafo local mostra as ligações entre documentos. Ele ajuda, por exemplo, a voltar de uma spec ao PRD que explica o problema e à conversa em que surgiu a decisão.

1. No Obsidian, escolha **Abrir pasta como cofre** e selecione a pasta existente `.agents/memories/` do projeto. Use `python .agents/tools/task_queue.py mapa` para localizar as fontes antes de escolher a pasta. [Como abrir uma pasta existente](https://help.obsidian.md/Files+and+folders/Manage+vaults)
2. Ligue as notas que já existem. Por exemplo, se o PRD estiver em `prds/P-ACESSO.md`, escreva `[[prds/P-ACESSO]]` na spec. Na conversa, use `[[specs/S-ACESSO]]` se esse for o arquivo da spec. Substitua os nomes pelos IDs reais. Um ID escrito como texto simples não cria uma ligação visual.
3. Abra a spec e procure **Open local graph** na paleta de comandos. Com profundidade 1, você vê as notas que apontam para a spec e as que ela referencia. [Guia do grafo local](https://help.obsidian.md/plugins/graph)

As tarefas continuam em `tasks/<ID>.json`. Para conferir estado, tentativas e aceite, use a fila e o registro original. O Obsidian é opcional e funciona sobre os Markdown existentes, sem exigir uma cópia de cada tarefa ou um segundo histórico.

## Como agendar uma rotina

Crie um Markdown por rotina em `.agents/routines/`. Informe frequência, horário, fuso, fonte de entrada, ação autorizada, destino do resultado e condições de aviso e parada. Por exemplo, um resumo diário pode ler a caixa de atendimento às 9h de São Paulo, destacar mensagens urgentes e avisar se a conta estiver indisponível. O agendamento efetivo depende do agendador do Codex.

| Pedido no chat | Resultado esperado |
| --- | --- |
| “Quais rotinas tenho?” | Lista as definições em leitura. |
| “Instale as rotinas deste projeto.” | Cadastra as elegíveis que faltam como pausadas. |
| “Agende a rotina de e-mail.” | Ativa a definição correspondente e confere o cadastro no Codex. |
| “Agende todas as rotinas.” | Ativa cada definição elegível com seu horário e fuso. |
| “Atualize os agendamentos conforme os arquivos.” | Sincroniza diferenças nos cadastros existentes, preservando o estado ativo ou pausado. |

A instalação e o onboarding deixam **27 exemplos inativos** em `.agents/routines/`. Nenhum deles é cadastrado, nem mesmo pausado. Os exemplos também ficam de fora de “agende todas”. Para usar um deles, peça uma cópia com outro nome e confirme o que ela poderá fazer. Somente um pedido específico de agendamento autoriza a ativação. A atualização preserva os modelos personalizados. Consulte o [catálogo dos modelos](routines/README.md) e o [guia de rotinas](../../criar-automacao/references/routines.md).

| Frequência sugerida | Exemplo | Resultado esperado |
|---|---|---|
| Minutos | `MIN_process-tasks.md` | Revisar a fila e tratar no máximo uma tarefa autorizada |
| Horas | `HOUR_monitor-goals.md` | Projetar o resultado da semana |
| Dias | `DAY_produce-content.md` | Preparar conteúdo para revisão |
| Dias | `DAY_review-meetings.md` | Conferir reuniões novas ou alteradas e preparar sínteses no escopo autorizado |
| Semanas | `WEEK_review-pending.md` | Apresentar propostas e tarefas priorizadas ao responsável, sem decidir por ele |
| Semanas | `WEEK_improve-scripts.md` | Propor uma melhoria para o roteiro comercial |

### Instruções em português

Para simplificar um guia, peça **“Encurte estas instruções em português sem mudar as permissões”**. Para comparar versões, peça **“Meça os tokens destas skills sem editar os arquivos”**. A revisão preserva as exceções, os comandos e o idioma pedido para a entrega. A auditoria separa os textos carregados no início das referências consultadas só quando necessário.

### Painel administrativo e governança

Após instalar o projeto, dê dois cliques em **ZAIP-AIOS Dashboard.html** na raiz. O atalho abre `.agents/dashboard/index.html` no navegador, inclusive sem internet ou chat. Se já existir um arquivo pessoal com o mesmo nome, o instalador o preserva. Nesse caso, abra o `index.html` diretamente.

O botão abaixo do logo da Zaip recolhe ou expande o menu lateral. Com o menu recolhido, o ícone Z fica acima do botão para expandir. A **Visão Geral** destaca receita-alvo, prazo, rotinas configuradas, conversas, tarefas e entregas. Clique nos três últimos cartões para abrir a lista do período. O estado da conversa prioriza bloqueios, falhas e trabalho em curso. “Registrado” indica um registro sem resultado comprovado. “Indefinido” sinaliza que faltam dados para identificar o estado. Agentes, ações e decisões continuam no menu lateral. O realizado soma os fechamentos confirmados da campanha selecionada no período. Um traço indica dado ausente. Os 42 agentes são os perfis disponíveis. Confira no Codex quais rotinas estão agendadas. A operação autônoma continua opcional.

- **Gráficos** abrem listas com busca. Clique em um estado para abrir tarefas, em uma fatia para consultar memórias ou em uma barra para conferir o dia. No título da rosca, escolha memórias, tipo de tarefa (Task, SPEC e PRD) ou receita por canal ou produto. Nas barras, escolha entregas, receita, tarefas, conversas, análises, SPECs ou PRDs por dia. Cada tarefa conta uma vez na última movimentação. Sem histórico, vale o fim ou início da última tentativa ou a criação. SPECs, PRDs, entregas e análises usam a última edição. Conversas usam a data de registro quando disponível. As barras mostram as últimas sete datas com registros. A rosca considera o período filtrado. A parcela sem atribuição aparece como **Não informado**. Veja [como registrar canais e produtos](../../ativar-operacao-autonoma/references/continuity.md).
- **Kanban** reúne quadro, lista, busca e exportação CSV para Excel. Clique no título de uma coluna para recolhê-la ou expandi-la. O quadro abre com Pronto para Executar, Execução, Verificação e Concluído. Ao filtrar, volta à esquerda. Se escolher um único estado, a coluna selecionada abre mesmo que estivesse recolhida. Clique numa tarefa para ver definição, planejamento, execução, decisões, verificação e evidências. Navegue entre o PRD (objetivo), as SPECs (planos) e as tarefas. Uma tarefa avulsa também tem histórico.
- **Memórias** mostra resumos e caminhos de entregas, análises e conversas. Para vincular uma análise manual, inclua uma linha como `Tarefa: TASK-01` com o ID exato. A conversa mostra o assunto salvo.
- **Contexto** mostra a árvore de `.agents/context/`. Filtre pela pasta, busque por nome ou caminho e use o período para ver arquivos pela última edição. Clique no nome para abrir o original nos formatos compatíveis ou copie o caminho. O painel guarda só nomes, datas e tamanhos desse acervo. Arquivos ocultos por ponto, chaves privadas em formatos comuns e links indiretos ficam de fora.
- **Filtros** oferece períodos prontos ou datas personalizadas. A janela seleciona movimentações e registros. Abrir uma tarefa preserva o histórico completo. O painel funciona offline, sem telemetria ou monitor de custos de IA.
- **Configurações** reúne a Central de ajuda, câmbio e configuração do projeto. Escolha português ou inglês no topo. Para trocar a moeda entre BRL, USD e EUR, informe a cotação. Sem ela, os valores ficam na moeda original. A preferência é local ao navegador.
- **Configurar projeto** mostra arquivos e versões declaradas. Revise perfil, delegação, ativação e tecnologias. Clique em **Salvar proposta de configuração** e, após conferir o arquivo, peça ao Codex “Aplique o zaip-setup.json neste projeto”. O download não altera o projeto, as metas ou o orçamento.

- **Busca global** (Ctrl+K) consulta o período atual. Digite `#T-2281` para buscar um ID exato, respeitando maiúsculas e minúsculas. Consultas por trecho podem ler muitas páginas. Reduza o período para acelerar.
- **Visão Geral** concentra os seis indicadores de receita, prazo, rotinas, conversas, tarefas e entregas. Nas outras páginas, use a ajuda contextual para configurar os primeiros registros.
- **Pendências** reúne bloqueios, falhas, verificações e recibos pendentes. Abra as seções para consultar atrasos, conclusões sem prova ou entregas sem tarefa. O **Mapa de vínculos** mostra a sequência de movimentações, tentativas e memórias da tarefa.
- **Configurar projeto** permite verificar páginas locais e localizar resumos repetidos ou arquivos antigos. A revisão é consultiva e preserva os originais.

Com a aba visível, o navegador procura mudanças a cada 10 segundos. A fila, os registros de memória e os comandos de operação atualizam os arquivos locais. Após editar documentos à mão, peça “Atualize o painel” ou execute `python -B .agents/tools/dashboard.py` na raiz para reler o quadro e as memórias. A leitura de saldo e pausas tem horário próprio.

Para **pausar ou retomar**, escolha o escopo em Governança e confirme a geração do pedido. Só a assinatura do titular no executor protegido aplica a mudança. Confira a [confirmação e os limites](../../ativar-operacao-autonoma/references/governance.md) e o agendamento no Codex. Versione o atalho HTML e `.agents/dashboard/index.html`. Mantenha os dados descartáveis de `.local/` fora do Git e de sites públicos.

- **A equipe decide** como perseguir a meta dentro dos limites já aprovados. Ao atingir o teto, pode continuar com alternativas autorizadas sem custo adicional.
- **Você acompanha e intervém** por agente, campanha, canal, diretoria ou rotina. Em Governança, prepare uma pausa ou um aumento de orçamento. A ordem só vale após assinatura e confirmação. A pausa de uma campanha em andamento precisa de comprovação no canal.
- **Só o titular altera os limites ou a meta central.** Antes de mudar uma definição em uso, pause os agendamentos afetados, concilie as reservas e revise a meta completa. Preserve os registros e confirme os novos hashes antes de retomar.

Para efeitos externos use o [guia de governança e isolamento](../../ativar-operacao-autonoma/references/governance.md). O executor exige separação de acesso, assinatura do proprietário e um adaptador confiável por canal. O pacote inclui um adaptador local para entrega de material aprovado. Canais pagos sem limite garantido ficam em análise e preparo.

### Operação autônoma opcional

Para começar, peça **“Mostre as rotinas que podem ajudar minha empresa, sem agendar nada.”** Se depois quiser configurar o trabalho recorrente, peça **“Ative a operação autônoma para acompanhar minhas metas. Primeiro mostre o plano.”** A [skill opcional](../../ativar-operacao-autonoma/SKILL.md) orienta a escolha das rotinas e usa o agendador do Codex. O cliente, a pasta e os conectores necessários precisam estar disponíveis. Cadastro e execução confirmada são etapas separadas.

Em campanhas, a função de cada rotina determina o que ela pode registrar. Gabi valida os dados e John fecha o dia, inclusive depois de vencer a meta. Uma retificação pede novo planejamento. Os custos comprovados substituem as estimativas. Envios comerciais e promoção de testes exigem evidências verificadas antes da reserva.

Ao atualizar, pause as rotinas, guarde uma cópia da pasta e revise as permissões. O histórico e o marco de recuperação precisam permanecer juntos. A [continuidade operacional](../../ativar-operacao-autonoma/references/continuity.md) explica limites de leitura, fusos e recuperação.

Os dez modelos de [execução por objetivo](../../ativar-operacao-autonoma/references/campaign.md) cobrem gestão de campanha, recuperação de vendas, atendimento, follow-up, mídia, publicação, testes de conversão, descoberta de receita, vídeos e integridade do funil. Por exemplo, se o checkout cair, a equipe pode pausar a mídia afetada quando houver autorização específica. Ela confere a pausa no canal e registra o que precisa acontecer antes da retomada. Os modelos de análise continuam sem permissão de executar ações externas em qualquer modo.

Para retomar em outro chat, abra a mesma pasta. A [continuidade entre rodadas](../../ativar-operacao-autonoma/references/continuity.md) traz só mudanças, alertas e próximos passos. John fecha o dia no fuso do negócio, Gabi confere os dados e Dave ajusta prioridades. Se faltar uma fonte, o valor fica pendente. O histórico e as correções permanecem disponíveis por ID.

As 114 novas skills cobrem gestão, mídia paga, redes sociais, audiovisual, e-mail, WhatsApp, atendimento, pagamentos, finanças e experimentos. Você pode usá-las individualmente. Criar uma meta com `definir-metas-empresariais` também independe da ativação de rotinas. Cada rodada lê a meta vigente pelo ID aprovado. Uma meta nova não concede autorização para enviar mensagens ou gastar dinheiro.

[Guia de rotinas](../../criar-automacao/references/routines.md)

## Preparar os plugins da equipe

A lista opcional em `.agents/plugins/project-plugins.md` reúne recomendações e usos confirmados. O setup preserva a lista nas atualizações. Peça **“Atualize a lista de plugins usados neste projeto”** para registrar usos com evidência.

Peça **“Instale os plugins salvos deste projeto”** para ver o que está disponível, o que falta instalar e quais contas ainda precisam de conexão. O agente oferece a instalação pelo cliente quando possível. Login e permissões ficam com cada pessoa.

Para compartilhar uma indicação, diga **“Registre o Canva como plugin recomendado para a equipe”**. A lista orienta o onboarding. Todos os plugins disponíveis e autorizados podem ser usados, mesmo com a lista vazia ou ausente. [Instalar plugins do projeto](../../instalar-plugins-do-projeto/SKILL.md) · [Registrar recomendações e usos](../../atualizar-plugins-usados/SKILL.md)

## Usar os plugins conectados

O índice reúne as 590 skills distribuídas, incluindo 20 para aplicativos conectados, criação de plugins ZAIP e suporte. Habilite no mesmo chat o aplicativo que tem acesso à fonte. Confira conta, período, ambiente e permissões. Quando faltar acesso, um documento ou uma exportação pode permitir continuar a análise.

| Plugin | Exemplo de pedido |
| --- | --- |
| [Brevo](../../analisar-campanha-brevo/SKILL.md) | Qual link recebeu mais cliques no último e-mail de lançamento? |
| [Canva](../../revisar-apresentacao-canva/SKILL.md) | Revise este deck comercial e mostre onde a proposta perde clareza. |
| [ChatGPT Ads Manager](../../comparar-campanhas-chatgpt-ads/SKILL.md) | Quais campanhas do ChatGPT Ads concentraram gasto com poucos cliques na última semana? |
| [Cloudflare](../../conferir-rota-worker-cloudflare/SKILL.md) | Qual Worker deveria atender esta URL e qual rota explica a escolha? |
| [Data](../../investigar-qualidade-com-data/SKILL.md) | Posso usar este CSV para medir a conversão semanal de leads em vendas? |
| [Daybreak](../../triar-achados-daybreak/SKILL.md) | No Daybreak, quais achados abertos deste repositório devemos corrigir primeiro? |
| [ElevenCreative](../../produzir-locucao-elevencreative/SKILL.md) | Gere a narração em português desta abertura, com tom calmo e pausas curtas. |
| [ElevenLabs](../../revisar-testes-agente-elevenlabs/SKILL.md) | Quais cenários falharam no último teste do nosso agente de atendimento? |
| [Figma](../../especificar-tela-figma/SKILL.md) | A partir deste frame, prepare o handoff da tela de cadastro para o time de frontend. |
| [GitHub](../../revisar-pr-github/SKILL.md) | Revise este PR e me diga qual falha impede o merge. |
| [Gmail](../../preparar-resposta-gmail/SKILL.md) | Prepare um rascunho respondendo à última pergunta do fornecedor sobre o prazo. |
| [Google Calendar](../../encontrar-horarios-google-calendar/SKILL.md) | Ache duas opções de 45 minutos na próxima terça para mim e para a Paula. |
| [Google Contacts](../../localizar-contato-google-contacts/SKILL.md) | Qual é o e-mail profissional da Paula da empresa do briefing? |
| [Google Drive](../../localizar-briefing-google-drive/SKILL.md) | Ache o briefing vigente da campanha de lançamento e resuma os entregáveis. |
| [HeyGen Video, Voice & Avatar](../../gerar-video-avatar-heygen/SKILL.md) | Use meu avatar do HeyGen e este roteiro para gravar a abertura do onboarding. |
| [Higgsfield](../../criar-imagem-produto-higgsfield/SKILL.md) | Gere uma imagem vertical deste produto sobre uma bancada clara para um anúncio. |
| [Stripe](../../conciliar-faturas-stripe/SKILL.md) | Quanto temos em faturas vencidas no Stripe e quais clientes explicam o saldo? |
| [Suno](../../compor-musica-suno/SKILL.md) | Crie uma música alegre em português para a abertura da campanha, com este refrão. |
| [Supabase](../../diagnosticar-saude-supabase/SKILL.md) | O que explica o aumento de erros da Edge Function de leads ontem? |
| [Tactiq](../../extrair-acoes-reuniao-tactiq/SKILL.md) | Na última reunião de lançamento, quem ficou com cada entrega e para quando? |

## Comparação com os principais frameworks concorrentes

O ZAIP-AIOS organiza trabalho de produto, tecnologia e operação no mesmo projeto do Codex. Por exemplo, em “paguei e continuo sem acesso”, suporte, pagamentos e engenharia podem acompanhar o mesmo chamado até o reteste. Para escolher uma ferramenta, vale distinguir esse fluxo entre áreas de outros objetivos, como programar no terminal ou verificar a implementação de uma spec.

**ZAIP-AIOS · 96/100 na avaliação interna de engenharia de software de 13 de dezembro de 2026.** A [avaliação interna](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/operacao.md) soma dez critérios de até dez pontos cada, incluindo governança e alçadas de decisão. Para saber se a sua pasta está pronta, use o [check-up de instalação](#comece-pelo-projeto-aberto-no-codex).

Cada produto pode somar **100 pontos em dez critérios**. Para os concorrentes, mantivemos as nove notas da [matriz de 6 de agosto de 2026](https://github.com/zaip-ai/zaip-aios-builder/blob/6ec7173dbe2bdf5365007ca5d4dc6cdaabb5c7cc/README.md#compara%C3%A7%C3%A3o-com-os-principais-frameworks-concorrentes) e avaliamos governança e alçadas de decisão em 13 de dezembro de 2026. Essa revisão se baseia na documentação de cada produto, sem testes práticos dos concorrentes.

| Produto | Nota obtida / máxima | Capacidade em destaque | Quando considerar |
| --- | ---: | --- | --- |
| **ZAIP-AIOS** | **96/100** | Coordenação entre 42 agentes, 20 squads e 5 setores, com critérios de aceite e controle de permissões. | Acompanhar entregas entre áreas e retomar uma tarefa pela evidência registrada. |
| [Traycer](https://docs.traycer.ai/) | 86/100 | Planejamento e coordenação da implementação por agentes de código. | Dividir uma mudança de software em etapas e acompanhar a execução. |
| [AIOX Core](https://github.com/SynkraAI/aiox-core) | 84/100 | Framework com papéis de produto, desenvolvimento e qualidade. | Coordenar uma equipe de agentes ao longo da entrega de software. |
| [TLC Spec-Driven](https://github.com/tech-leads-club/agent-skills/blob/main/packages/skills-catalog/skills/%28development%29/tlc-spec-driven/SKILL.md) | 83/100 | Skill que liga requisitos a tarefas, testes e verificação independente. | Demonstrar quais critérios de uma spec foram cobertos antes do aceite. |
| [Kilo Code](https://github.com/Kilo-Org/kilocode) | 81/100 | Agente de programação com integração a editores e CLI. | Editar, depurar e revisar código no ambiente de desenvolvimento. |
| [Superpowers](https://github.com/obra/superpowers) | 80/100 | Método de programação com skills para planejamento, TDD e revisão. | Orientar um agente a testar e revisar a implementação em etapas pequenas. |
| [Roo Code](https://github.com/RooCodeInc/Roo-Code) | 80/100 | Extensão com modos para arquitetura, código e depuração. | Referência histórica de trabalho no editor. O mantenedor informa que a extensão foi encerrada. |
| [OpenClaw](https://github.com/openclaw/openclaw) | 76/100 | Assistente pessoal com sessões, ferramentas e canais de mensagens. | Atender pedidos de uma mesma pessoa em vários canais. |
| [Hermes Agent](https://github.com/NousResearch/hermes-agent) | 73/100 | Assistente com memória persistente, skills e agendamento. | Retomar preferências de um usuário e executar rotinas recorrentes. |
| [OpenSpec](https://github.com/Fission-AI/OpenSpec) | 71/100 | Fluxo de propostas de mudança e especificações versionadas. | Revisar o comportamento esperado antes de incorporá-lo à especificação do projeto. |
| [OpenCode](https://github.com/anomalyco/opencode) | 63/100 | Agente de programação de código aberto com interface de terminal. | Trabalhar diretamente no repositório e escolher o provedor de modelo. |

<details open>
<summary>Como o ZAIP-AIOS chegou a 96/100</summary>

| Critério | Pontos /10 | Evidências e limites |
| --- | ---: | --- |
| Especificação e rastreabilidade | 10 | A aprovação vincula tarefa, revisão da spec, dependências, critérios, regras objetivas e partições. A entrega registra referências, hashes e o recibo. |
| Planejar, editar, testar e corrigir | 10 | O autorreparo recupera arquivos com hash aprovado, repete o teste e reverte em caso de falha. A validação usou o manifesto e o inventário assinado de uma distribuição. Mudanças de lógica exigem outra estratégia. |
| Multiagentes e isolamento | 9 | A tarefa delimita os arquivos por especialista. O coordenador revisa e integra cópias, recusando sobreposição e alterações concorrentes. O isolamento de permissões depende do cliente. |
| Arquitetura e repositório | 9 | O índice local seleciona fontes, módulos e dependências. As referências exigem revisão quando o destino muda. A análise de importações é parcial. |
| Testes, revisão e evidência | 10 | A fila permite exigir revisão assinada. A assinatura vincula observações, critérios, arquivos, execução e teste. A equipe administra as chaves e avalia a qualidade do parecer. |
| Retomada e idempotência | 10 | O executor reconcilia branches, tags e anexos do GitHub com o hash esperado. Falha ou divergência mantém o efeito pendente. Outros serviços exigem conferência manual. |
| Integridade da distribuição | 10 | O pacote reproduzível e seu inventário têm assinaturas Ed25519 separadas. O verificador confere a chave, o ZIP e os componentes. A confiança inicial na chave deve ser verificada fora do pacote. |
| Memória do projeto | 10 | A busca cruza fatos vigentes e sinaliza possíveis contradições em português sobre valores, prazos e regras. A revisão humana resolve ambiguidades e confirma a fonte. |
| [Governança e alçadas de decisão](guide/R05-decisions.md) | 9 | A fila confere o responsável, o escopo e a validade da autorização. Revalida o mandato na conclusão e reserva decisões sensíveis à aprovação humana. A identidade declarada depende do controle de acesso ao projeto. |
| Uso em CLI, IDE e Codex | 9 | O diagnóstico identifica pasta ausente, instalação parcial, pausa e leitura restrita. A validação automatizada usa Codex e Python. O funcionamento no Dot depende dos recursos da sessão. |
| **Total** | **96/100** | |

A avaliação considera os recursos desta distribuição, os [testes de instalação e atualização](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/operacao.md) e os registros da fila. A verificação de perfis usou o Codex com respostas simuladas localmente.

</details>

<details open>
<summary>Comparar as notas por critério</summary>

Notas de 9 a 10 indicam capacidade de referência, de 7 a 8 indicam capacidade forte, de 5 a 6 indicam cobertura parcial e de 0 a 4 indicam pouca evidência no critério.

| Critério | ZAIP-AIOS | OpenClaw | Traycer | Kilo Code | Hermes Agent | AIOX Core | Roo Code | OpenCode | TLC Spec-Driven | Superpowers | OpenSpec |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Especificação e rastreabilidade | 10 | 6 | 7 | 6 | 6 | 9 | 6 | 3 | 9 | 8 | 9 |
| Planejar, editar, testar e corrigir | 10 | 7 | 9 | 10 | 7 | 9 | 9 | 8 | 9 | 9 | 6 |
| Multiagentes e isolamento | 9 | 9 | 9 | 8 | 7 | 9 | 8 | 4 | 8 | 9 | 5 |
| Arquitetura e repositório | 9 | 8 | 9 | 8 | 7 | 8 | 8 | 8 | 7 | 7 | 8 |
| Testes, revisão e evidência | 10 | 9 | 9 | 9 | 8 | 9 | 9 | 5 | 9 | 9 | 8 |
| Retomada e idempotência | 10 | 7 | 9 | 7 | 7 | 8 | 7 | 6 | 8 | 8 | 7 |
| Integridade da distribuição | 10 | 8 | 8 | 8 | 8 | 7 | 8 | 6 | 7 | 7 | 6 |
| Memória do projeto | 10 | 8 | 9 | 8 | 9 | 9 | 8 | 7 | 9 | 8 | 8 |
| Uso em CLI, IDE e Codex | 9 | 5 | 9 | 10 | 6 | 8 | 10 | 9 | 9 | 9 | 9 |
| Governança e alçadas de decisão | 9 | 9 | 8 | 7 | 8 | 8 | 7 | 7 | 8 | 6 | 5 |
| **Total** | **96/100** | **76/100** | **86/100** | **81/100** | **73/100** | **84/100** | **80/100** | **63/100** | **83/100** | **80/100** | **71/100** |

Os comandos e os limites do fluxo local estão no [guia da fila](../../coordenar-trabalho/references/queue.md). A [matriz de decisões](guide/R05-decisions.md) explica quais ações cabem ao diretor, ao CEO e ao responsável humano.

</details>

<details>
<summary>Como avaliamos governança e alçadas de decisão</summary>

A nota considera quem pode decidir, quais ações dependem de aprovação e como o sistema confere se a autorização continua válida. A escala abaixo explica as notas atribuídas nesta revisão.

| Nota | O que sustenta a nota |
| ---: | --- |
| 9 | O sistema vincula a autorização ao escopo e volta a conferir sua validade antes de executar ou concluir a tarefa. |
| 8 | O fluxo separa responsabilidades por função ou verifica e registra decisões de aprovação. |
| 7 | Regras por ação ou ferramenta definem quando o agente precisa pedir permissão. |
| 6 | O método exige aprovação humana em uma etapa definida do trabalho. |
| 5 | O método orienta a revisão e deixa a decisão de avançar com o usuário. |

| Produto e fonte | Nota /10 | Evidência considerada |
| --- | ---: | --- |
| [ZAIP-AIOS](guide/R05-decisions.md) | 9 | A fila confere o responsável, o escopo e a vigência do mandato ao assumir e ao concluir a tarefa. |
| [OpenClaw](https://docs.openclaw.ai/tools/exec-approvals) | 9 | A cada execução de uma automação, confere a aprovação original, o comando e o ambiente. Mudanças de escopo, expiração ou revogação exigem nova aprovação. |
| [Traycer](https://docs.traycer.ai/settings/permissions) | 8 | No modo Auto, o sistema encaminha comandos de risco ao usuário e registra o motivo das decisões. O [proprietário da tarefa](https://docs.traycer.ai/panels/sharing) controla a remoção de colaboradores. |
| [AIOX Core](https://github.com/SynkraAI/aiox-core/blob/main/docs/getting-started.md) | 8 | O agente de produto valida a demanda, o de qualidade revisa a entrega e só o agente de DevOps pode enviar alterações ao repositório remoto. |
| [TLC Spec-Driven](https://github.com/tech-leads-club/agent-skills/blob/main/packages/skills-catalog/skills/%28development%29/tlc-spec-driven/SKILL.md) | 8 | Antes da implementação, um script verifica se a especificação e as tarefas registram as aprovações nas palavras do usuário. |
| [Hermes Agent](https://hermes-agent.nousresearch.com/docs/user-guide/security/) | 8 | Em conversas compartilhadas, a configuração permite restringir quem aprova comandos sensíveis e exigir aprovação independente de quem solicitou a ação. |
| [Kilo Code](https://kilo.ai/docs/customize/agent-permissions) | 7 | O projeto pode permitir, bloquear ou exigir confirmação por agente, ferramenta e padrão de comando. |
| [Roo Code](https://github.com/RooCodeInc/Roo-Code/blob/main/apps/docs/docs/features/auto-approving-actions.mdx) | 7 | A extensão permitia configurar a aprovação automática por tipo de ação e definir quais comandos exigiam confirmação. |
| [OpenCode](https://opencode.ai/docs/permissions/) | 7 | Regras por agente e recurso permitem bloquear ações, aprovar um pedido específico ou salvar uma permissão para o projeto. |
| [Superpowers](https://github.com/obra/superpowers/blob/main/skills/brainstorming/SKILL.md) | 6 | No fluxo de planejamento, o agente deve obter aprovação humana para a solução antes de implementá-la. O usuário pode dispensar essa etapa. |
| [OpenSpec](https://github.com/Fission-AI/OpenSpec/blob/main/docs/reviewing-changes.md) | 5 | O método orienta a revisão do plano e do código. Mesmo com pendências na verificação, o usuário decide se arquiva a mudança. |

</details>

## Preparar o ZIP de envio

No Creator, use Python 3.11 ou superior e o [guia de distribuição](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/portal-v6.md). O comando `preparar-v630` monta os três pacotes locais em `dist/6.3.0/`. Se alterar o frontend, recompile-o antes de montar os ZIPs, com `python -B tools/frontends_v590.py`.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r tests/requirements54.txt
.\.venv\Scripts\python.exe tools/pacote.py inventario
.\.venv\Scripts\python.exe tools/pacote.py preparar-v630
.\.venv\Scripts\python.exe tools/pacote.py verificar "dist/6.3.0/ZAIP-AIOS v6.3.zip" --offline
.\.venv\Scripts\python.exe tools/pacote.py verificar "dist/6.3.0/ZAIP-AIOS v6.3 - cadastro original.zip" --offline
.\.venv\Scripts\python.exe tools/pacote.py verificar "dist/6.3.0/ZAIP-AIOS v6.3 - Codex CLI.zip" --codex --offline
.\.venv\Scripts\python.exe -B -m unittest tests.test_upgrade590 tests.test_cli_orquestracao59 tests.test_atribuicoes590
```

O [guia de operação](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/operacao.md) descreve a instalação offline, os ensaios de módulos e a verificação dos pacotes. A assinatura e a publicação exigem etapas separadas.

Para uma versão publicada, na [Release do GitHub](https://github.com/zaip-ai/zaip-aios-plugin-creator/releases), baixe o ZIP versionado, o inventário `.components.json` e as duas assinaturas `.sig` na mesma pasta. Confira a chave de confiança e execute `python tools/release_integrity.py CAMINHO_DO_ZIP` com OpenSSH instalado.

A verificação offline compara o conteúdo extraído com o inventário. O ensaio opcional `tests/ensaio_negocio.py` usa uma sessão autenticada do Codex para avaliar decisões com dados fictícios. Para reproduzir os testes de instalação e descoberta dos perfis, consulte o guia de operação. [Pacotes disponíveis](https://github.com/zaip-ai/zaip-aios-plugin-mcp/tree/main/dist/) · [Inventário](../../../assets/inventory.json) · [Guia de operação e testes](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/operacao.md)

Para publicar a entrega atual no GitHub, peça **“faça deploy”**. Esse pedido autoriza a publicação no destino definido. Para uma versão fechada do plugin, o agente confere o ZIP com o recibo de distribuição. Confira o [registro da revisão 3 da v6.3.0](https://github.com/zaip-ai/zaip-aios-plugin-mcp/blob/main/docs/propostas/6.3.0/revisao-3.md) e os recibos dos dois canais. [Deploy no GitHub](../../deploy-github/SKILL.md)
