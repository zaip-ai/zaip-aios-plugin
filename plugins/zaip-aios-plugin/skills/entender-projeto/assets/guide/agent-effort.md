# Qual perfil escolher

Peça “Ative o modo Fast neste projeto” ou “Desative o modo Fast”. O padrão é desligado. Fast pode usar mais franquia. Fast é uma preferência da sessão principal, herdada pelos especialistas. Mantenha o modelo e o esforço do perfil. Não passe `service_tier` em `spawn_agent` nem altere cada TOML de agente. Confira `service_tier_solicitado` na calibração. A velocidade efetiva depende da sessão, do modelo e das permissões. Se o cliente não confirmar a velocidade, informe somente a preferência configurada.

O perfil vale para os 42 especialistas deste projeto. Pergunte **“Qual perfil está ativo neste projeto?”** para conferir a escolha atual.

| Perfil | Quando usar | Pedido no chat |
| --- | --- | --- |
| **Balanced** | Padrão para alternar rotinas e decisões importantes. | “Volte ao perfil Balanced neste projeto.” |
| **Economic** | Para reduzir o esforço em trabalhos recorrentes. O consumo varia com a tarefa. | “Use o perfil Economic neste projeto.” |
| **Uniform** | Para seguir o modelo e o esforço escolhidos em cada chat, se o aplicativo permitir. | “Use o perfil Uniform neste projeto.” |

Abra um novo chat na mesma pasta após a troca. Atualizar o projeto preserva o perfil.

## Como o esforço varia

Danilo, especialista em integração de dados, pode receber os três pedidos abaixo.

| Tarefa | Balanced | Economic | Uniform |
| --- | --- | --- | --- |
| Leve · conferir colunas de um arquivo local | Baixo | Baixo | Do chat |
| Normal · explicar diferenças entre relatórios | Médio | Baixo | Do chat |
| Crítica · migrar dados entre sistemas | Alto | Médio | Do chat |

A escala variável vale para 38 agentes no Balanced e 34 no Economic. O nível normal se aplica quando faltam sinais de impacto. Uma tarefa leve é delimitada, local, verificável e reversível. Ações externas, mudanças em produção, dados protegidos, segurança, migrações, auditorias amplas e reversões complexas exigem avaliação crítica. Também são críticas a incerteza entre sistemas e a possibilidade de retrabalho estrutural caro.

| Esforço fixo por padrão | Balanced | Economic |
| --- | --- | --- |
| Baixo (`low`) | Lia | Lia, Dani, Nina e Sol |
| Médio (`medium`) | Elisa | Elisa e Gui |
| Alto (`high`) | Luiz e Nanda | Luiz e Nanda |

Para consultar a função e o motivo da escolha de cada agente, abra **Os 42 agentes por tribo** no README do projeto ZAIP-AIOS.

## Preferências e trabalhos longos

Em `.agents/zaip-aios/setup.json`, `profile` seleciona o perfil. Balanced e Economic usam GPT-6.3 Astra por padrão. Em `preferences`, as escolhas de `model` e `model_reasoning_effort` por agente prevalecem sobre o respectivo padrão. Uniform guarda essas escolhas para quando você trocar de perfil e deixa os dois campos ausentes nos arquivos de `.codex/agents/`. O aplicativo determina a configuração efetivamente aplicada.

O modo persistente vale para um trabalho específico. Informe objetivo, prazo e como reconhecer a conclusão. A disponibilidade depende do cliente e das preferências em vigor.
