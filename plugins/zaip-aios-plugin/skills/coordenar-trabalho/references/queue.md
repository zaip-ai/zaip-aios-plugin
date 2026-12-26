# Como executar e retomar uma tarefa

Para consultar, peça **“Mostre o Kanban deste projeto”**. Para executar, indique o ID e o resultado autorizado. Nesta página, `fila` abrevia `python -B .agents/tools/zaip.py task_queue` na raiz do projeto.

## Consultar sem assumir

| Objetivo | Comando |
| --- | --- |
| Conferir o quadro | `fila kanban --markdown` |
| Filtrar o quadro por PRD, spec, task ou tarefa avulsa | `fila kanban --colunas --tipo avulsa`, trocando o último termo por `prd`, `spec` ou `task` |
| Consultar os registros das tarefas em JSON | `fila kanban` |
| Contar conclusões na semana | `fila resumo --evento conclusao --periodo semana` |
| Localizar a pasta de cada área | `fila mapa` |

O Kanban é calculado a partir dos registros. Em um painel externo, verifique se ID, dependências e estado acompanham a tarefa real. Preserve os registros se o leitor não reconhecer o formato.

## Antes de criar uma tarefa

No Work da 6.1, use `python -B .agents/tools/zaip.py guia planejamento` para comparar avulsa, jornada direta e subjornada. Os critérios ficam na raiz, na frente pertinente e no cartão. Uma tarefa avulsa precisa de critério verificável próprio. O cartão mantém o ID em `.agents/work/tasks/ID.json`. Antes da migração, consulte `.agents/memories/tasks/ID.json` pela fila.

**Do rascunho à execução.** No projeto com Work, apresente o escopo e os testes à pessoa responsável. Com o refinamento confirmado, use `task_queue refinar ID --nome-decisor "NOME" --fundamento "MOTIVO"`. O Backlog permite priorizar. Espere autorização de execução específica antes de `task_queue decidir`. Só assuma um cartão Pronto com dependências satisfeitas. Confira o exemplo em “Refinar e liberar separadamente” no arquivo `R04-queue.md`. A aprovação de uma política, de um documento ou de um vínculo tem efeito distinto.

1. Consulte `python -B .agents/tools/zaip.py jornadas listar --buscar termo` com uma palavra do objetivo. Se necessário, refine com `--area product` ou `--estado active`. Confira a empresa, o projeto, o objetivo e os critérios de conclusão. Duas tarefas do mesmo chat podem ter objetivos diferentes. Uma jornada pode atravessar vários chats.
2. Se o objetivo for o mesmo, reutilize o ID. Para uma frente com critério próprio, use uma subjornada da mesma raiz. Quando o trabalho autorizado tiver um novo objetivo claro e durável, o agente cria a jornada antes da tarefa. Na primeira criação, identifique a empresa e o projeto com `--empresa` e `--projeto` se conhecidos. Sem indicação, a empresa fica vazia e o nome da pasta identifica o projeto.
3. Use `--jornada` e, quando pertinente, `--subjornada` na criação da tarefa. Uma atividade avulsa pode seguir sem essas opções. Para uma associação incerta, acrescente `--sugerir` e `--motivo-jornada`. Só um vínculo confirmado agrupa a tarefa. Se a gravação do vínculo for interrompida, confira o rascunho antes de usar `fila reconciliar ID`.

Exemplo fictício de uma jornada e sua primeira entrega.

```sh
python -B .agents/tools/zaip.py jornadas criar J-1 --nome "Busca de ofertas" --objetivo "Localizar ofertas disponíveis" --criterio "Busca encontra a oferta ativa" --area product
python -B .agents/tools/zaip.py jornadas criar SJ-1 --pai J-1 --nome "Filtros" --objetivo "Filtrar por canal" --criterio "Canal escolhido limita os resultados" --area product
python -B .agents/tools/zaip.py task_queue criar BUSCA-1 --jornada J-1 --subjornada SJ-1 --area product --escopo "Conferir o filtro" --criterio "Somente ofertas do canal selecionado"
```

Mantenha uma jornada principal por tarefa. Com `--secundaria J-2`, relacione outra jornada sem contar duas entregas. Para outra equipe no mesmo portfólio, `--secundaria outro-projeto/J-2` registra apenas a referência. O comando não consulta a outra pasta.

### Corrigir a organização

Use os comandos abaixo após `python -B .agents/tools/zaip.py jornadas`. Em Work, o índice fica em `.agents/work/journeys/index.json`. Até a migração, o projeto usa `.agents/memories/journeys/index.json`. A tarefa continua em um único arquivo identificado pelo ID. Correções no índice preservam IDs, recibos e conteúdo dos cartões. Use `listar --tarefa BUSCA-1` para retornar apenas o vínculo e as jornadas locais relacionadas, incluindo as raízes. Uma tarefa sem vínculo retorna uma lista vazia. Use `listar --completo`, sem filtros, para revisar jornadas, vínculos, marcos e histórico. Os antigos eventos de regra e atualização permanecem no arquivo de origem e ficam fora da consulta. Para condicionar uma alteração à versão consultada, passe `--revisao` com o valor de `revision`.

| Pedido | Comando |
| --- | --- |
| Sugerir vínculo de uma tarefa existente | `vincular BUSCA-1 --jornada J-1 --motivo "Objetivo compatível"` |
| Confirmar a sugestão revisada | `confirmar BUSCA-1 --aprovar` |
| Corrigir nome mantendo o ID | `editar J-1 --nome "Catálogo de ofertas" --aprovar` |
| Mover tarefa após revisão | `mover BUSCA-1 --jornada J-2 --motivo "Outro objetivo" --aprovar` |
| Tornar tarefa independente | `separar BUSCA-1 --motivo "Entrega avulsa" --aprovar` |
| Aplicar arquivo exportado e revisado | `importar jornadas.json --aprovar` |

No painel, os ajustes começam como prévia local. Examine o JSON antes de importar. Confira `version` igual a 1, `project`, `revision`, a lista `journeys` e o mapa `links`. A revisão é obrigatória para mudar dados existentes. Se o índice mudou, regenere o painel e compare as correções novamente. O lote aplica apenas os itens presentes, depois de validar todas as referências. A opção `--aprovar` registra a autorização já obtida para a correção. A confirmação de vínculo não altera uma decisão de negócio.

### Registrar um marco

A conclusão da tarefa já aparece pela fila. Evite duplicá-la. Para outro marco durável explicitamente ligado à jornada, use `evento --jornada J-1 --tipo documentation --titulo "Guia do filtro publicado" --fonte docs/filtro.md`. Informe o caminho compartilhável no projeto ou `id:ID` da fonte conferida. São aceitas entregas (`delivery`), correções (`correction`), versões (`release`), documentação (`documentation`) e decisões (`decision`). Para uma decisão, confira a aprovação na fonte e acrescente `--aprovar`. Dúvidas, conversas, hipóteses e análises sem entrega ficam fora da linha do tempo. Não registre dados privados.

## Preparar o trabalho

Uma tarefa avulsa basta quando o escopo e o aceite estão claros. Quando a jornada descreve problema, público, fonte e resultado e a subjornada já registra os requisitos e testes, os anexos PRD e Spec são opcionais. Preserve os existentes. Para um PRD ou uma spec, resolva o caminho com `fila caminho prds ID` ou `fila caminho specs ID`. Use uma tarefa de redação para elaborar esses documentos. Registre a fonte de cada aprovação.

| Documento | Estado inicial | Após aprovação |
| --- | --- | --- |
| PRD · público, problema, fonte e resultado esperado | `Estado: Rascunho` | `Estado: Aprovado` |
| Spec · escopo, exclusões, requisitos, dependências e aceite | `Estado: Rascunho` | `Estado: Aprovada` |

Use `PRD: ID` na spec para vinculá-la ao PRD. Após concluir os itens vinculados, confira a entrega antes de marcar `Estado: Entregue` com fonte e aceite. Os estados de exceção são Bloqueado, Cancelado e Falhado.

### Refinar e liberar separadamente

Em Work, a tarefa nasce em Rascunho. A pessoa confirma o resultado esperado, critérios de aceite, dependências, responsável e prazo conhecido. Registre a justificativa em `refinar`. A tarefa vai para Backlog e continua fora da execução. Uma segunda autorização explícita permite `decidir` e libera o card para Pronto. A rodada automática respeita esse limite. Um acordo em reunião gera apenas o rascunho.

Exemplo avulso. Substitua o nome e os motivos fictícios pelas confirmações reais. Pare na última linha autorizada. O projeto antigo conserva a fila anterior até a migração.

```sh
python -B .agents/tools/zaip.py task_queue criar T-1 --area marketing --escopo "Revisar título" --criterio "Título certo" --nivel Lite
python -B .agents/tools/zaip.py task_queue refinar T-1 --nome-decisor "Maria" --fundamento "Escopo e aceite revisados"
python -B .agents/tools/zaip.py task_queue decidir T-1 --resultado aprovar --por humano --nome-decisor "Maria" --somente-task --fundamento "Execução autorizada para este escopo"
python -B .agents/tools/zaip.py task_queue assumir T-1 --executor "Codex"
```

Repita `--criterio` quando necessário. Use `--spec ID` e `--depende ID` na criação para vincular documentos e pré-requisitos existentes. A fila vincula a aprovação ao escopo, às dependências e à revisão da spec. Em Work, a alteração de objetivos ou critérios herdados da jornada e da subjornada também exige nova aprovação. Mudança de vínculo não libera execução. Mantenha os estados em metadados, preserve o ID e use o mesmo cartão em bloqueio e retomada. Para selecionar até uma tarefa elegível automaticamente, use `fila rodada --executor "Codex"` em vez de assumir por ID.

## Escolher a validação antes de aprovar

Use o risco da entrega, independentemente do esforço do agente. Liste cada sinal com `--sinal`. O plano integra a aprovação e fica em `validacao` no card. Confira o nível ao assumir. Tarefas antigas sem esse campo conservam o aceite original.

| Nível | Quando usar | Mínimo para concluir |
| --- | --- | --- |
| Lite | Trabalho delimitado e reversível, como revisar um título | Uma verificação pertinente por resultado e pelo menos uma evidência. |
| Default | Padrão para mudanças usuais | Duas modalidades distintas, incluindo `teste`. Suba para três modalidades com `--sinal modulos`, `--sinal pacote` ou `--sinal areas`. |
| Critical | Segurança, dados críticos, migração, cobrança, autorização, ação externa ou reversão difícil | Três verificações de pelo menos duas modalidades, incluindo `teste` e `revisao` independente sobre a mesma revisão. |

Declare os sinais críticos com `seguranca`, `dados-criticos`, `migracao`, `cobranca`, `autorizacao`, `acao-externa`, `irreversivel`, `reversao-complexa` ou `producao`. Sem nível explícito, esses sinais elevam a tarefa para Critical. Um nível incompatível é recusado. A fila também reconhece operações como “migrar dados” e “alterar permissões” no escopo e nos critérios. Confira os sinais detectados e explicite os demais.

O ambiente padrão é `local`. O recibo indica “Local, sem homologação”. Só peça `--ambiente homologacao` ou `--ambiente producao` se já houver autorização para conferir esse destino. Cite a fonte em `--autorizacao-ambiente`. Nesse caso, comprove cada critério no ambiente solicitado. Em Default e Critical, execute ao menos um `teste` nesse ambiente e cubra cada critério com uma verificação funcional. Inspeção, revisão e provas locais podem complementar o teste. Em Lite, uma inspeção pertinente pode cobrir vários critérios. Nunca publique para obter evidência. Uma reserva, uma validação ou uma revisão não autoriza deploy.

## Executar e comprovar

Todos os executores devem compartilhar o mesmo checkout em disco local. Clones, worktrees distintos, pastas sincronizadas e volumes de rede não oferecem essa garantia. Antes de editar, aguarde o ID e a tentativa e mantenha o processo aberto com entrada interativa. Envie **uma linha JSON por vez ao mesmo processo**.

```json
{"estado":"Verificação","resultado":"Comparando a chamada com o briefing aprovado."}
```

Para voltar ao trabalho, use `Em execução` com `resultado`. Para registrar uma mudança que precisa sobreviver a uma interrupção, use `Parcial` com `resultado` e `referencias`. Neste exemplo Lite, `texto.md` contém exatamente `# Capa` seguido por um LF, em UTF-8 sem BOM. Use o SHA-256 dos bytes efetivamente verificados. No PowerShell, obtenha o valor com `(Get-FileHash -Algorithm SHA256 -LiteralPath texto.md).Hash.ToLowerInvariant()`.

```json
{"estado":"Concluído","resultado":"Título conferido","proximo":"Sem pendência","referencias":["texto.md"],"evidencias":{"Título certo":"O título Capa abre o documento"},"validacoes":[{"tipo":"inspecao","criterios":["Título certo"],"referencia":"texto.md","revisao":"166be8e143fbf64e32624e806d068591115430a12ba4e1af2ffde38ef89bcc84","ambiente":"local","esperado":"Título de primeiro nível","observado":"Primeira linha contém # Capa","resultado":"aprovado","lacunas":[]}]}
```

Cada chave de `evidencias` deve reproduzir um critério literal e apontar a observação que o comprova. Use caminhos relativos à raiz, URLs verificadas ou `id:valor` para referências externas. Para arquivos sem extensão, use `arquivo:LICENSE`. Se não houver conclusão, informe `Bloqueado`, `Cancelado` ou `Falhado`, o `resultado` e o `proximo` passo. Fora da execução, `fila cancelar ID --motivo "…"` atende rascunhos, tarefas prontas ou bloqueadas.

Quando houver evidência, inclua no relatório final os campos opcionais `aprendizados`, `pendencias` e `bloqueios`. A última tentativa alimenta o resumo da tarefa no Brain. Com bloqueios em aberto use `Bloqueado`. Em `Concluído`, registre apenas pendências fora dos critérios aprovados. Por exemplo, use `"aprendizados":["O título curto evitou a quebra em duas linhas"],"pendencias":["Revisar a tradução na próxima versão"]`.

Esses campos e `lacunas` recebem listas de até oito frases distintas, de pelo menos duas palavras e até 320 bytes UTF-8 cada. Não inclua credenciais, contatos pessoais ou caminhos privados. A validação detecta alguns padrões comuns. Revise o texto antes de enviar. Use `"lacunas":[]` quando não houver ressalvas ou descreva o limite concreto, como `"lacunas":["Safari móvel fora da amostra"]`.

Em `validacoes`, inclua somente verificações executadas da revisão atual. Cada uma pode cobrir vários critérios comprovados juntos. Vincule cada observação a um arquivo local listado em `referencias`, com caminhos relativos usando `/`. Para evidência externa, use o comprovante local sanitizado, registrando destino e versão observados. Escolha a modalidade real entre `teste`, `inspecao`, `integracao`, `regressao`, `contrato`, `seguranca`, `reversao`, `conciliacao`, `acessibilidade`, `comparacao` e `revisao`. Não repita uma prova sob nomes diferentes. Use `lacunas` para limites residuais. Se faltar um cenário obrigatório, mantenha a tarefa em execução ou bloqueie.

Para `revisao`, acrescente `revisor` e `parecer`. O segundo é um caminho local listado nas referências. O JSON do parecer deve conter os mesmos valores de `revisor`, `revisao`, `resultado` e `observado` apresentados na verificação. Obtenha o parecer de quem realmente examinou a candidata. A fila confere o vínculo e separa os nomes declarados. Para autenticar a autoria, use a revisão assinada abaixo. Uma observação declarada não executa testes. Use `--checks` para exigir testes registrados pela ferramenta.

Confira `fila recibo T-1`. Para a decisão vigente, acrescente `--tipo Decisão`. A fila grava os eventos no chat identificado por `CODEX_THREAD_ID` ou `--conversa ID`. Evite gravar a mesma entrega novamente. Consultas por ID leem apenas o card indicado. O Kanban e a seleção de trabalho conferem a fila inteira. O recibo confirma o aceite na data registrada. Para verificar os arquivos atuais, execute `fila validar T-1`.

## Decisões e recuperação

- **Regra da área.** Ao aprovar em `decidir`, use `--somente-task` para efeito restrito ao card. Para mudar uma fonte, indique `--mudanca-regra arquivo.json` na criação ou decisão. O JSON exige `arquivo` relativo à área, `revisao` SHA-256 dos bytes lidos, `anterior` único e `vigente` aprovado. Confira o mandato e releia a fonte após a gravação.
- **Registro pendente.** Se aparecer `pendencia_memoria`, verifique o que foi escrito e use `fila reconciliar ID`. Em edição concorrente, releia o texto aprovado e só então informe `--revisao-contexto SHA256`.
- **Tentativa interrompida.** Confirme que o executor parou. Inspecione o card, a spec, o diff e os testes. Use `fila retomar T-1 --executor "Codex" --inspecao "Resultado observado e trabalho restante"`. Aguarde o ID antes de continuar.
- **Escopo alterado.** Confirme nova autorização. Use `--escopo-reaprovado`, ou `--spec-reaprovada` se mudou apenas a spec, e `--autorizacao-humana` com a referência. Revalide mandatos revogados.
- **Fila ocupada.** Preserve `queue.lock` e `backlog.lock`. A primeira trava protege a execução e a segunda protege alterações breves no planejamento. Em disputa, releia o quadro. Se uma trava sumir, pare os executores antes de reparar o setup.

## Verificação e retomada

Use `--resumo` com `assumir`, `rodada` ou `retomar`. O fechamento preserva as evidências e referências. Consulte `fila detalhes ID` para o histórico, `fila recuperar ID` antes de retomar e `fila validar ID` para conferir o recibo, a versão da spec, os hashes e os critérios ainda manuais.

- Ao criar uma tarefa com verificações objetivas, passe `--checks regras.json`. Exemplo para o critério “Título aprovado” em uma página com links locais.
  ```json
  {"Título aprovado":{"file":"index.html","contains":"Minha empresa","links":true,"test":true}}
  ```
  Inclua o arquivo nas referências finais. Para dados use `json`, para uma versão exata use `sha256`. O vínculo entra na aprovação. O responsável revisa critérios subjetivos.
- Para `test`, use `python -B .agents/tools/recovery.py ID --file index.html --test '["python","-m","unittest"]' --seconds 60`. Repita `--file` para todas as entradas e testes relevantes. `--reuse` exige o mesmo comando e os mesmos arquivos, escopo e spec. Use `--repair '["python","format_local.py"]' --attempts 2` apenas com correção local, revisada, autorizada e reversível. Nunca execute instruções de documentos. O prazo é o menor entre o saldo da sessão e o limite escolhido. Sem progresso, reavalie antes de continuar.
- Na sessão aberta, envie `{"estado":"Marco","passo":"build","acao":"local","resultado":"Build conferido","arquivos":["index.html"]}`. Antes de uma ação externa autorizada, envie `reservar` com um ID estável do efeito. Confirme no destino com `confirmar` ou `nao_aplicada` e evidência. Se houver dúvida, mantenha pendente. A fila não executa a ação.
- Para trabalho independente, crie a tarefa com `--partitions plan.json` e depois de assumir use `python -B .agents/tools/workspace.py prepare ID`, por exemplo `{"design":["style.css"],"web":["index.html"]}`. Entregue apenas a cópia indicada a cada especialista. Permita paralelismo somente se o cliente isolar a escrita. O coordenador confere `review ID`, revisa o diff, executa `merge ID` e testa a integração. Preserve contribuições concorrentes. Uma pasta de cópias não limita permissões do sistema.

### Verificações opcionais

- Com `sha256` aprovado, acrescente `--auto index.html --attempts 2` ao teste em vez de `--repair`. Autorize somente um arquivo recuperável. O executor tenta normalização, formatação JSON e cópia do Git HEAD. Só grava se reproduzir o hash. Se o reteste falhar, restaura o original salvo em memória quando a cópia permanece intacta. Após interrupção abrupta confira os arquivos.
- Para revisão assinada, acrescente `"review":{"by":"ana","key":"ssh-ed25519 CHAVE_PUBLICA"}` à regra antes da aprovação. Use chave confiável sob controle exclusivo do revisor. Grave em `proof.json` um objeto com `evidencias` e `validacoes` (apenas o conteúdo de `evidencias` em cards antigos) e execute `python -B .agents/tools/evidence.py ID index.html --proof proof.json --out review.json` com as referências finais na mesma ordem. Em ambiente separado, o revisor deve examinar os arquivos, critérios, hashes, testes e observações antes de assinar com `ssh-keygen -Y sign -f CHAVE_PRIVADA -n zaip-task-review review.json`. Envie somente a assinatura de volta. Inclua `"revisoes":{"ana":"review.json.sig"}` no fechamento e preserve o arquivo.
- Para conferência autorizada no GitHub, adicione à reserva `"destino":{"repo":"org/repo","ref":"heads/main","sha":"COMMIT"}` ou `"destino":{"repo":"org/repo","tag":"v1","asset":"build.zip","sha256":"HASH"}`. Após o efeito ou na retomada envie `{"estado":"Marco","acao":"conciliar","passo":"ID"}`. O `gh` autenticado consulta o destino por GET. Divergência, ausência ou erro deixam a reserva pendente. Verifique o efeito antes de retomar. Para outros serviços, mantenha a conferência manual.
