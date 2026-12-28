## Instalar, atualizar ou começar de novo

A consulta fica em leitura. Use Python 3.11+ na pasta desta skill e a raiz do projeto aberto indicada pela pessoa. Sem acesso, mantenha o trabalho no chat. A instalação do plugin no cliente só disponibiliza os métodos.

1. Para preparar o projeto, mostre a prévia do [instalador](../scripts/preparar_projeto.py) com `python -B scripts/preparar_projeto.py --projeto "RAIZ"`. Confira a raiz e explique o efeito de cada opção. Para atualizar, inclua `--atualizar` já na prévia.
2. Só use `--aplicar` quando a pessoa solicitar a operação correspondente. Na primeira instalação, use essa opção sem `--atualizar` se não houver destinos existentes ou se a prévia indicar `preservar_agents: true`. Nesse caso, o instalador mantém o AGENTS.md da equipe e acrescenta um único bloco do ZAIP-AIOS. Para outros conflitos, pare e informe os caminhos. Nunca recorra a `--limpa` para resolver uma instalação comum. A instalação cria instruções, contexto, memória, modelos inativos, controles, painel e 42 perfis dos 20 squads. A pasta privada recebe uma regra de exclusão do Git se ausente. A equipe com acesso ao repositório pode ler as fontes compartilhadas.
3. Para atualizar ou reparar uma instalação registrada, use `--atualizar --aplicar`. Preserve regras, preferências, dados e perfis personalizados. Confira as versões, os arquivos alterados, os preservados e as pendências. Se faltar o registro ou houver conflito, pare para revisão. Nunca troque uma atualização por uma instalação limpa.
4. Somente se a pessoa quiser começar de novo, apresente a lista exata de itens existentes, a raiz e o destino do backup. Mostre que serão arquivados por inteiro, inclusive instruções, dados, políticas, hooks e perfis de terceiros dentro deles. Eles deixarão de valer no projeto ativo. A instalação começa sem essas configurações. Confira proteções da equipe e interrompa se a mudança puder relaxar controles ou se houver trabalho ativo. Mudanças de arquivos rastreados ficam visíveis no Git. Não faça commit nem publique o backup.
5. Aguarde a confirmação específica da pessoa para arquivar os itens mostrados e criar uma instalação limpa. Uma sugestão de documento, uma proposta do painel, o código da prévia e acesso de escrita não concedem essa autorização. Depois da confirmação, repita a prévia com as mesmas opções e acrescente `--limpa CÓDIGO --aplicar`, usando o valor de `confirmacao`. Uma divergência exige nova revisão. Informe o caminho retornado em `backup`. Nunca exclua os originais ou backups.
6. A aplicação já executa o [check-up local](../../validar-instalacao-zaip-aios/SKILL.md). Leia `checkup`, `nota`, `pendencias` e `painel` no resultado. Com 100/100, informe a versão, a nota local e o caminho do painel e encerre a verificação. Se houver falha, indique o arquivo e a correção. Não busque plugins, agendamentos ou provas no cliente. Nenhuma conversa de teste é necessária.

### Cópia do pacote em .agents

Quando já houver uma cópia do pacote em `.agents/`, use uma distribuição verificada da mesma edição em outra pasta. Confira `espelho` na prévia de atualização. O instalador compara o manifesto, MCP, ícone, catálogo e inventário com os conjuntos oficiais reconhecidos. Verifica os arquivos das skills por SHA-256 e completa os ausentes. Uma instalação comum continua sem cópia extra. Arquivos alheios ao inventário ficam fora da sincronização.

No espelho local, a atualização reúne `plugin.json`, `mcp.json` e os arquivos oficiais de `assets/` em `.agents/zaip-aios/`. O inventário continua relativo a `.agents/`. As skills permanecem em `.agents/skills/` e o registro de plugins em `.agents/plugins/`. Se houver metadados nas duas posições, confira as cópias antes de continuar. Os pacotes distribuídos mantêm os manifestos e `assets/` na raiz.

Se a cópia estiver incompleta, houver uma edição diferente ou um arquivo personalizado, preserve o original e revise o conflito antes de atualizar. Não edite o inventário para contornar a conferência. O check-up local também verifica a cópia. Em caso de interrupção, compare os metadados e os arquivos indicados com a distribuição verificada antes de repetir a prévia.

### Escopo e recuperação

A lista fechada é `AGENTS.md`, `.agents/`, `.codex/`, `ZAIP-AIOS Dashboard.html`, `ZAIP-AIOS Brain.html`, `.local/dashboard/` e `.local/zaip-aios/`. O restante de `.local/`, o perfil global, o Git e os demais arquivos ficam fora da troca. A pasta `.local/zaip-aios-backups/ID/anterior/` conserva a estrutura original. A troca tenta reverter falhas. Em caso de interrupção, confira `plano.json`, `anterior/`, `nova/` e a raiz. Pare os escritores. Com autorização de recuperação, guarde a instalação nova em outro destino exclusivo e devolva cada original ao caminho relativo livre. Pare se algum item for ambíguo. Confira a versão e os dados antes de retomar.

### Configuração opcional

O padrão é `--orchestration Executive`. Instale sem perguntar pelo modo. Se a pessoa escolher outra rota, use `--orchestration Direct` ou `--orchestration Hierarchical` na prévia e ao aplicar. Uma atualização sem escolha mantém o modo atual. Para mudanças posteriores, consulte [Configuração do projeto](./setup-projeto.md). Ao aplicar uma proposta do painel, revise também a orquestração e o uso de Fast com a pessoa.

Em instalações novas, `allow-fast-mode-via-chat` começa em `true`. O ZAIP mantém a velocidade do chat. Peça “Ative o Fast” ou “Desligue o Fast” no Codex. A troca vale a partir do próximo turno. Sem controle pelo chat, escolha Fast ou Standard no seletor. A atualização preserva um bloqueio explícito. Para liberar a escolha em um projeto que já tinha `false`, use `python -B .agents/tools/zaip.py project_config permitir-fast`. Para bloquear, use `bloquear-fast` e volte a Standard. Reabra o projeto após mudar a permissão.

Com `true`, você escolhe [Fast ou Standard no chat](https://learn.chatgpt.com/docs/agent-configuration/speed). Fast pode consumir mais franquia. Os [subagentes nativos seguem o chat raiz](https://learn.chatgpt.com/docs/agent-configuration/subagents). Ao voltar a Standard, o próximo turno de cada subagente, inclusive um já usado nesse chat, segue a mudança. Outros chats conservam sua seleção. A permissão continua ativa. Na atualização, o valor legado `fast` vira permissão e a linha `service_tier` do ZAIP é removida. Preferências manuais e regras da organização continuam valendo.

Na primeira instalação o perfil é Balanced. Para uma escolha expressa, use `--perfil Economic`, `--perfil Balanced` ou `--perfil Uniform`, e `--preferencias` para escolhas por papel. Uma atualização sem essas opções conserva o perfil. Confira [calibração](../../coordenar-trabalho/references/calibracao.md) e [configuração do projeto](./setup-projeto.md). Para uma proposta do painel, revise raiz, ativação, delegação, perfil e tecnologias com a pessoa. Só após autorização específica use `--atualizar --painel CAMINHO_DO_JSON --aplicar`. A proposta não concede poderes, gastos ou agendamentos.

Para entender a empresa, leia as fontes indicadas pelo mapa. Registre apenas dados autorizados. Consulte o [organograma](../assets/manual/TRIBOS.md), as [alçadas](../assets/guide/R05-decisions.md) e o [guia de manutenção](./conversations.md) quando necessário. Para plugins adicionais, siga [Instalar plugins do projeto](../../instalar-plugins-do-projeto/SKILL.md) só a pedido.

### Atualização para a v6.3.1

O instalador reconhece as três edições oficiais da v6.3.0 R3. Ao atualizar, confira a prévia e mantenha a mesma edição. O Brain preserva o modo local ou demonstração e os registros da cópia. Uma interface personalizada exige revisão antes de substituir seus arquivos.

### Revisão 2 da v6.3.0

Em uma atualização autorizada, o setup sincroniza Brain e Dashboard quando o Brain já usa dados locais. Preserve a cópia privada antes de atualizar. Projetos em demonstração continuam com dados de exemplo no Brain. Para sincronizar os painéis depois de alterar registros, use `python -B .agents/tools/zaip.py paineis` no projeto com Brain local.


### Visualizações offline

Abra `ZAIP-AIOS Dashboard.html` ou `ZAIP-AIOS Brain.html` na raiz. Os visualizadores ficam em `.agents/brain/index.html` e `.agents/mundi/index.html`. Abra o Mundi pelo caminho interno para importar CSV ou XLSX. A planilha fica só na página.

O Brain começa em demonstração. Somente a pedido, execute `python -B .agents/brain/build.py --local` para incorporar documentos deste projeto. Mantenha essa cópia privada. A atualização renova os dois atalhos oficiais e a interface do Brain 6.3.1 e sincroniza os painéis se o Brain já usa dados locais.  HTMLs personalizados são preservados. A instalação limpa arquiva os anteriores no backup da prévia.
