---
name: coordenar-trabalho
description: "Oriente quem chega ao ZAIP-AIOS, coordene entregas entre áreas, prepare PRDs e specs ou retome um card pelo ID."
---

# Coordenar trabalho

No projeto preparado, respeite `ativo` e `delegar` em `.agents/zaip-aios/setup.json`. Com o projeto desativado, atenda no chat normal; para consultar ou reativar, use o configurador local. Com delegação desativada, faça o trabalho no chat principal.

Na abertura do plugin, aproveite a entrega já descrita. Se a pessoa só quer conhecer o ZAIP-AIOS, explique em uma frase que pode usar os métodos no chat ou preparar o projeto. Pergunte qual resultado ela quer alcançar. Use o pedido atual para escolher uma rota.

| Situação | Próxima leitura ou ação |
| --- | --- |
| “Faça deploy” da entrega atual | Abra [Deploy no GitHub](../deploy-github/SKILL.md) e publique no destino definido pelo projeto. O pedido já autoriza o deploy. |
| O pedido identifica a entrega | Abra diretamente a skill do objeto. Para uma revisão, localize o material vigente. Para criação, confirme o destino. |
| Há etapas dependentes, várias áreas ou uma tarefa interrompida | Coordene aqui. Confira objetivo, responsável, dependências e critério de aceite. Para trabalho persistente, use a [fila](./references/fila.md) do repositório responsável. Na retomada, use ID, escopo, arquivos e evidências do card. |
| Falta um dado para decidir | Consulte primeiro a fonte específica do projeto. Se restar uma dúvida pontual, pergunte só pelo dado ausente. |
| O pedido é instalar ou atualizar o ZAIP-AIOS, configurar a empresa, equipes ou preferências do Codex, ou compreender o projeto como um todo | Use [Entender projeto](../entender-projeto/SKILL.md). Em um pedido composto, leve a lacuna específica e retome a etapa pendente com a informação obtida. |
| O pedido é verificar uma instalação existente | Para ZAIP-AIOS, use [validar instalação](../validar-instalacao-zaip-aios/SKILL.md). Para VPS, use [checkup de infraestrutura](../checkup-infra/SKILL.md). |

Antes de qualquer efeito externo, confira autorização, destino e restrições pelo [verificador de limites](./scripts/limites.py). Preserve vetos e a preferência de somente leitura em cada repasse. Confirme o resultado no destino.

Consulte o [guia de escolha da equipe](./references/escolher-equipe.md) quando precisar combinar papéis ou delegar. Em cada delegação, aplique a [calibração de esforço](./references/calibracao.md) ao trabalho do especialista. Registre participação somente após chamada e retorno observados. Para uma decisão de alçada, confira o mandato local e o [guia de decisões](../entender-projeto/assets/guide/decisoes.md).

Resolva as fontes pelo mapa da raiz. Para um documento pareado, aplique o [procedimento de pares](./references/manual/PARES.md). Registre resultados duráveis pelo [guia de conversa](../entender-projeto/references/conversas.md). Esses documentos podem ser abertos diretamente.
