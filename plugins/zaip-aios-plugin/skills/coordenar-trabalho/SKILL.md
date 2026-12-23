---
name: coordenar-trabalho
description: "Oriente quem chega ao ZAIP-AIOS, coordene entregas entre áreas, prepare PRDs e specs, retome um card pelo ID ou conduza um trabalho longo em modo persistente."
---

# Coordenar trabalho

## Diagnóstico local da fila

Para resumir bloqueios sem alterar o projeto, execute `python -B scripts/diagnostico.py CAMINHO_DO_PROJETO` na pasta desta skill. Informe os totais, as exclusões e o próximo passo. Não envie o resultado ao suporte.


Para organizar uma jornada ou subjornada de trabalho, siga a seção Jornadas de trabalho do [fluxo](../entender-projeto/assets/guide/workflow.md). Antes de criar um cartão, confira objetivo, entrega e jornada existente. Dúvidas, conversas e análises exploratórias sem entrega não geram registros.

Para executar uma API não oficial do WhatsApp, avise a cada pedido antes de agir. Desaconselhe o uso pelos riscos de restrição da conta, interrupção e exposição de dados. Recomende a Cloud API oficial. Pare e só prossiga se o usuário insistir explicitamente em nova mensagem após o aviso, para a mesma conta, integração e ação, e as regras permitirem. Sem prova do canal, verifique primeiro. Repasse a pausa ao delegar. [Confira as condições](../ativar-operacao-autonoma/references/whatsapp.md).

Em investigações difíceis ou tarefas longas, siga o [guia de esforço máximo e modo persistente sob demanda](./references/persistencia.md). Divida o objetivo em marcos verificáveis. Em cada passagem, confirme o resultado anterior e o prazo restante antes de iniciar outra etapa.

No projeto preparado, respeite `enabled` e `delegate` em `.agents/zaip-aios/setup.json`. Com o projeto desativado, atenda no chat normal; para consultar ou reativar, use o configurador local. Com delegação desativada, faça o trabalho no chat principal.

Antes de selecionar a skill, aplique a [rota do projeto](./references/escolher-equipe.md) definida por `orchestration` (padrão Executive). Uma delegação recebida não reinicia a rota.

Na abertura do plugin, aproveite a entrega já descrita. Se a pessoa só quer conhecer o ZAIP-AIOS, explique em uma frase que pode usar os métodos no chat ou preparar o projeto. Pergunte qual resultado ela quer alcançar. Use o pedido atual para escolher uma rota.

| Situação | Próxima leitura ou ação |
| --- | --- |
| Aprender sobre a empresa em sites, documentos e chats ou montar o ZAIP Brain | Comece por [Investigar empresa](../investigar-empresa/SKILL.md). Separe fontes por empresa e área, distribua leituras sem duplicação e reúna uma única prévia. Até a aprovação de itens, mantenha a pesquisa no chat, inclusive nos repasses. Não abra registro, fila ou cache. |
| Reduzir o contexto ou cruzar decisões já registradas | [Compare fontes e trechos](../otimizar-contexto-projeto/SKILL.md) ou [revise as decisões e sua vigência](../otimizar-decisoes-projeto/SKILL.md). Preserve exceções e histórico. |
| Conferir quem realmente participou desta conversa | [Audite a orquestração dos agentes](../auditar-orquestracao-agentes/SKILL.md). Separe o plano das chamadas e retornos observados. |
| Conferir quais produtos leem ou alteram dados de outros | [Audite as fronteiras de dados](../auditar-fronteiras-dados/SKILL.md). Compare a política, as permissões e os acessos observados. |
| “Faça um code review” | [Revise a entrega local](../revisar-entrega/SKILL.md). Para PR existente, [revise o pull request](../revisar-pr-github/SKILL.md). Para material de terceiros, [revise a entrega externa](../revisar-entrega-externa/SKILL.md). |
| “É seguro publicar esta release?” | [Valide a segurança da versão](../validar-seguranca-release/SKILL.md). A pergunta pede um parecer e não autoriza o deploy. |
| “Está no ar?” ou “Teste depois de publicar” | [Confira a versão servida](../checar-deploy-producao/SKILL.md). Para jornadas automatizadas no destino publicado, [teste após o deploy](../testar-pos-deploy/SKILL.md). Para comparar revisões antes de publicar, [teste regressões](../testar-regressao/SKILL.md). |
| “Faça deploy” da entrega atual | Abra [Deploy no GitHub](../deploy-github/SKILL.md) e publique no destino definido pelo projeto. O pedido já autoriza o deploy. |
| O pedido identifica a entrega | Após definir a rota, abra a skill do objeto. Para uma revisão, localize o material vigente. Para criação, confirme o destino. |
| Há etapas dependentes, várias áreas ou uma tarefa interrompida | Coordene aqui. Confira objetivo, responsável, dependências e critério de aceite. Para trabalho persistente, use a [fila](./references/queue.md) do repositório responsável. Na retomada, use ID, escopo, arquivos e evidências do card. |
| Falta um dado para decidir | Consulte primeiro a fonte específica do projeto. Se restar uma dúvida pontual, pergunte só pelo dado ausente. |
| O pedido é instalar ou atualizar o ZAIP-AIOS, configurar a empresa, equipes ou preferências do Codex, ou compreender o projeto como um todo | Use [Entender projeto](../entender-projeto/SKILL.md). Em um pedido composto, leve a lacuna específica e retome a etapa pendente com a informação obtida. |
| O pedido é verificar uma instalação existente | Para ZAIP-AIOS, use [validar instalação](../validar-instalacao-zaip-aios/SKILL.md). Para VPS, use [checkup de infraestrutura](../checkup-infra/SKILL.md). |

Antes de qualquer efeito externo, confira autorização, destino e restrições pelo [verificador de limites](./scripts/limites.py). Preserve vetos e a preferência de somente leitura em cada repasse. Confirme o resultado no destino.

Em entregas de várias áreas, distribua os critérios antes de delegar. Para cada resultado, confirme a leitura do guia pertinente. Ao reunir os retornos, confira cada critério contra o pedido original. Preserve os testes, cálculos e ressalvas que sustentam a conclusão. Retome o responsável para preencher lacunas ou explique o que ficou pendente e por quê.

Consulte o [guia de escolha da equipe](./references/escolher-equipe.md) quando precisar combinar papéis ou delegar. Releia `allow-fast-mode-via-chat` no setup a cada pedido e antes de delegar. O padrão é `true`. Com `false`, recuse a ativação de Fast e UltraFast. Se o chat já estiver acelerado, peça Standard antes de delegar. Com `true`, respeite o seletor atual do chat raiz. Só mude a velocidade a pedido explícito, pelo controle do chat raiz, para o próximo turno. Use `set_thread_speed` com `fast` para ligar e `standard` para desligar. Confira a resposta antes de confirmar a troca. Se indisponível, indique o seletor. Desligar Fast é sempre permitido. Subagentes nativos herdam a velocidade atual do chat raiz em chamadas novas e retomadas. Após a troca, use a nova seleção no próximo turno, sem copiar a anterior ou afetar outros chats. Ao voltar a Standard, não reative Fast. Não grave a velocidade no setup, não passe `service_tier` em `spawn_agent` nem altere os TOMLs dos agentes. Preserve modelo e esforço. Se não observar a velocidade, informe que é desconhecida. Em cada delegação, aplique a [calibração de esforço](./references/calibracao.md) ao trabalho do especialista. Ao delegar, use o papel nativo e o nome de tarefa exatos da rota. Não use um agente genérico com o nome de um especialista. Registre participação somente após chamada e retorno observados. Para registrar uma decisão aprovada, use a ficha curta do guia de decisões. Para uma decisão de alçada, confira o mandato local e o [guia de decisões](../entender-projeto/assets/guide/decisions.md).

Resolva as fontes pelo mapa da raiz. Para um documento pareado, aplique o [procedimento de pares](./references/manual/PARES.md). Use o registro incremental do fluxo para resultados duráveis fora da fila. Consulte o [guia de manutenção](../entender-projeto/references/conversations.md) apenas em diagnóstico ou recuperação.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
