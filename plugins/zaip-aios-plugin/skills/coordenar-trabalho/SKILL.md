---
name: coordenar-trabalho
description: "Oriente quem chega ao ZAIP-AIOS, coordene entregas entre áreas, prepare PRDs e specs, retome um card pelo ID ou conduza um trabalho longo em modo persistente."
---

# Coordenar trabalho

## Diagnóstico local da fila

Para resumir bloqueios sem alterar o projeto, execute `python -B scripts/diagnostico.py CAMINHO_DO_PROJETO` na pasta desta skill. Informe os totais, as exclusões e o próximo passo. Não envie o resultado ao suporte.


Em investigações difíceis ou tarefas longas, siga o [guia de esforço máximo e modo persistente sob demanda](./references/persistencia.md). Divida o objetivo em marcos verificáveis. Em cada passagem, confirme o resultado anterior e o prazo restante antes de iniciar outra etapa.

No projeto preparado, respeite `enabled` e `delegate` em `.agents/zaip-aios/setup.json`. Com o projeto desativado, atenda no chat normal; para consultar ou reativar, use o configurador local. Com delegação desativada, faça o trabalho no chat principal.

Antes de selecionar a skill, aplique a [rota do projeto](./references/escolher-equipe.md) definida por `orchestration` (padrão Executive). Uma delegação recebida não reinicia a rota.

Na abertura do plugin, aproveite a entrega já descrita. Se a pessoa só quer conhecer o ZAIP-AIOS, explique em uma frase que pode usar os métodos no chat ou preparar o projeto. Pergunte qual resultado ela quer alcançar. Use o pedido atual para escolher uma rota.

| Situação | Próxima leitura ou ação |
| --- | --- |
| Aprender sobre a empresa em sites, documentos e chats ou montar o ZAIP Brain | Comece por [Investigar empresa](../investigar-empresa/SKILL.md). Separe fontes por empresa e área, distribua leituras sem duplicação e reúna uma única prévia. Até a aprovação de itens, mantenha a pesquisa no chat, inclusive nos repasses. Não abra registro, fila ou cache. |
| “Faça deploy” da entrega atual | Abra [Deploy no GitHub](../deploy-github/SKILL.md) e publique no destino definido pelo projeto. O pedido já autoriza o deploy. |
| O pedido identifica a entrega | Após definir a rota, abra a skill do objeto. Para uma revisão, localize o material vigente. Para criação, confirme o destino. |
| Há etapas dependentes, várias áreas ou uma tarefa interrompida | Coordene aqui. Confira objetivo, responsável, dependências e critério de aceite. Para trabalho persistente, use a [fila](./references/queue.md) do repositório responsável. Na retomada, use ID, escopo, arquivos e evidências do card. |
| Falta um dado para decidir | Consulte primeiro a fonte específica do projeto. Se restar uma dúvida pontual, pergunte só pelo dado ausente. |
| O pedido é instalar ou atualizar o ZAIP-AIOS, configurar a empresa, equipes ou preferências do Codex, ou compreender o projeto como um todo | Use [Entender projeto](../entender-projeto/SKILL.md). Em um pedido composto, leve a lacuna específica e retome a etapa pendente com a informação obtida. |
| O pedido é verificar uma instalação existente | Para ZAIP-AIOS, use [validar instalação](../validar-instalacao-zaip-aios/SKILL.md). Para VPS, use [checkup de infraestrutura](../checkup-infra/SKILL.md). |

Antes de qualquer efeito externo, confira autorização, destino e restrições pelo [verificador de limites](./scripts/limites.py). Preserve vetos e a preferência de somente leitura em cada repasse. Confirme o resultado no destino.

Consulte o [guia de escolha da equipe](./references/escolher-equipe.md) quando precisar combinar papéis ou delegar. Fast é uma preferência da sessão principal, herdada pelos especialistas. Mantenha o modelo e o esforço do perfil. Não passe `service_tier` em `spawn_agent` nem altere cada TOML de agente. Confira `service_tier_solicitado` na calibração. A velocidade efetiva depende da sessão, do modelo e das permissões. Se o cliente não confirmar a velocidade, informe somente a preferência configurada. Em cada delegação, aplique a [calibração de esforço](./references/calibracao.md) ao trabalho do especialista. Registre participação somente após chamada e retorno observados. Para uma decisão de alçada, confira o mandato local e o [guia de decisões](../entender-projeto/assets/guide/decisions.md).

Resolva as fontes pelo mapa da raiz. Para um documento pareado, aplique o [procedimento de pares](./references/manual/PARES.md). Use o registro incremental do fluxo para resultados duráveis fora da fila. Consulte o [guia de manutenção](../entender-projeto/references/conversations.md) apenas em diagnóstico ou recuperação.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
