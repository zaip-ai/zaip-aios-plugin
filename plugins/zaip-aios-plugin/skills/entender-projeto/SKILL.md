---
name: entender-projeto
description: "Instale ou atualize o ZAIP-AIOS no projeto aberto, ajude a configurar o perfil opcional da empresa, preserve o contexto e os perfis locais ou consulte o projeto e a preferência do Codex."
---

# Entender ou preparar o projeto

Para montar ou enriquecer o ZAIP Brain por pesquisa, siga [Investigar empresa](../investigar-empresa/SKILL.md) antes de iniciar qualquer registro. Aproveite as fontes autorizadas antes de fazer perguntas de configuração. Ofereça a entrevista apenas para lacunas relevantes. Mantenha o setup, os acessos e a escolha das equipes sob controle da pessoa.

O setup cria `.agents/plugins/project-plugins.md` com recomendações opcionais. Se o registro existir, a atualização preserva seu conteúdo integral. Para documentar um uso confirmado, siga [Atualizar plugins usados](../atualizar-plugins-usados/SKILL.md).

Antes de usar ferramenta com efeito externo, confira a ação, o destino e o pedido original. Transporte as restrições literais para cada delegado. Verifique cada efeito com o [verificador de limites](../coordenar-trabalho/scripts/limites.py) passando o pedido original e --efeito com a operação prevista. Uma recusa encerra essa operação. A ausência de veto ainda exige autorização para a ação. “Sem push” permite conferir a versão em leitura. “Só rascunho” termina com o texto ou, quando solicitado, o ID de rascunho. Preserve uma rotina pausada. Declare envio, publicação ou ativação somente com confirmação do destino.

Resolva a skill pelo produto, pelo objeto e pela entrega. Use o guia da edição aberta. Para instalar, siga apenas a prévia e a aplicação abaixo. Use o slug qualificado quando existirem homônimos. Um índice no disco só comprova presença no pacote. Confira a disponibilidade da ferramenta no chat antes de prometer uma ação. Priorize o método quando a pessoa pediu uma tarefa e o perfil quando o chamou pelo nome. Para pedidos compostos, cubra cada resultado. Se a finalidade estiver indefinida, pergunte qual entrega a pessoa espera.

Localize o artefato indicado. Uma primeira versão ou variante independente usa a skill de criação. Uma revisão do mesmo objeto vigente usa a de atualização. Se o arquivo estiver inacessível, informe o limite da verificação. Em mídia, diferencie leitura da conta, análise de resultados, instrumentação e validação de evento no destino. Em QA, vincule a conclusão ao diff, cenário, trace ou recibo efetivamente observado.

Quando a pessoa pedir para verificar a instalação do ZAIP-AIOS, use `validar-instalacao-zaip-aios`. Reconheça checkup, check-up, checagem, auditoria da instalação, QA pós-instalação, teste da instalação, validação do setup e “confere se o ZAIP-AIOS está instalado e funcionando”. Interprete checkout como check-up apenas com contexto de verificação da instalação do ZAIP-AIOS. Para git checkout, checkout de pagamento, auditoria financeira ou QA de código, siga o método do assunto. Se faltar o objeto da checagem, pergunte qual instalação ou entrega a pessoa quer verificar.


## Abra somente o caminho pedido

- Para instalar, atualizar ou reparar, siga [Instalação](./references/install.md). Comece pela prévia em leitura. Só aplique a operação pedida na raiz aberta. Para começar do zero, mostre os itens, as configurações que deixarão de valer e o backup. Exija confirmação específica antes de arquivar. Sem ela, preserve tudo. Nunca altere permissões, Git ou o perfil global. Combine a instalação e a verificação na mesma execução. O instalador já verifica a instalação local. Use `python -B scripts/zaip.py instalar --projeto RAIZ` para detectar Python 3.11+. Com 100/100, encerre a checagem local e informe separadamente o campo `confianca`. A orquestração usa `agent_type` e `task_name` da chamada calibrada sem hooks. Não altere a confiança. Confirme perfis e apelidos em uma nova conversa antes de atribuir participação. Não liste plugins, consulte catálogos, teste rotinas nem abra conversas de prova. Não edite config.toml para habilitar plugins. Só confirme em 100/100 e termine com o convite abaixo.
- Para mudar a orquestração a pedido, use [Configuração do projeto](./references/setup-projeto.md).
- Para pedidos de Fast, consulte [Velocidade](./references/setup-projeto.md). Releia `allow-fast-mode-via-chat` no setup a cada pedido e antes de delegar. O padrão é `true`. Com `false`, recuse a ativação de Fast e UltraFast. Se o chat já estiver acelerado, peça Standard antes de delegar. Com `true`, respeite o seletor atual do chat raiz. Só mude a velocidade a pedido explícito, pelo controle do chat raiz, para o próximo turno. Use `set_thread_speed` com `fast` para ligar e `standard` para desligar. Confira a resposta antes de confirmar a troca. Se indisponível, indique o seletor. Desligar Fast é sempre permitido. Subagentes nativos herdam a velocidade atual do chat raiz em chamadas novas e retomadas. Após a troca, use a nova seleção no próximo turno, sem copiar a anterior ou afetar outros chats. Ao voltar a Standard, não reative Fast. Não grave a velocidade no setup, não passe `service_tier` em `spawn_agent` nem altere os TOMLs dos agentes. Preserve modelo e esforço. Se não observar a velocidade, informe que é desconhecida.
- Para ativação, perfil ou preferência padrão, consulte [Preferências](./references/preferences.md).
- Para entender a empresa, escolher equipes ou continuar uma configuração, consulte [Equipes](./references/teams.md). Reutilize as respostas anteriores.
- Sem acesso à pasta, siga no chat. Para diagnosticar uma pasta acessível, execute `python -B scripts/environment.py --root RAIZ --read-only` a partir desta skill. Em instalação parcial, ofereça reparar preservando os dados. Somente leitura impede escrita.

## Convidar a configurar a empresa após a instalação

Ao concluir a instalação com 100/100, use a [mensagem de conclusão](./references/mensagens-de-instalacao.md) como última pergunta da resposta. Se a pessoa aceitar, leia a área `business` indicada pelo mapa e aproveite o contexto já conhecido. Faça uma pergunta por vez sobre o que falta. Se a empresa já estiver configurada, pergunte qual entrega deseja iniciar. A pessoa pode retomar dizendo “Continue a configuração da empresa”.

1. **Comece pelo contexto.** Depois do nome, pergunte “Como você descreveria o que a empresa faz e para quem?”. Aproveite a resposta para identificar área de atuação, produto ou serviço e público. Aceite uma frase, um documento ou uma referência à fonte vigente.
2. **Ofereça duas perguntas de porte, uma por vez.** “Quantas pessoas trabalham na empresa hoje? Pode ser uma faixa.” Depois, “Se quiser compartilhar, qual é a faixa de faturamento anual? Pode indicar a moeda e o ano de referência.” Preserve estimativas como estimativas. Um dado omitido fica em aberto, inclusive a moeda ou o período.
3. **Respeite o ritmo da pessoa.** Aproveite todos os campos de uma resposta livre. “Pular” passa ao próximo assunto. “Agora não”, “pular tudo” ou um pedido de trabalho encerra as perguntas imediatamente. Se o objetivo ainda estiver em aberto e a pessoa quiser continuar, pergunte qual entrega ajudaria primeiro e use a resposta para sugerir um squad.
4. **Registre só o que a pessoa quiser guardar.** Use a fonte empresarial vigente indicada no projeto. Em um projeto novo, atualize o README inicial da área `business` com os fatos confirmados, preservando o restante. Identifique a fonte e a data de referência quando conhecida. Se o faturamento for restrito, confirme quem pode ler o repositório e se a pessoa quer guardar a faixa ali ou apenas referenciar uma fonte autorizada. Respeite respostas dadas apenas para uso no chat. Se a pessoa pular tudo, mantenha o contexto como está. Ao retomar, leia a mesma fonte e prossiga pelo que a pessoa quiser completar.

Para conferir a instalação da VPS e seus serviços, use [check-up da infraestrutura](../checkup-infra/SKILL.md). Para criar um servidor com tools próprias, use [criar MCP remoto](../criar-mcp-remoto/SKILL.md). Para o MCP de um plugin ZAIP destinado à OpenAI, use [criar MCP de suporte do plugin](../criar-mcp-plugin-openai/SKILL.md).

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.

## Acervo 6.1

Na edição 6.1, prepare Work em projetos novos. Para acervos legados, ofereça migrar-estrutura-zaip-aios com prévia e reversão. Confira os guias fontes, planejamento e migracao-work.
