# Calibrar o esforço de uma delegação

Respeite as chaves `enabled` e `delegate` de `.agents/zaip-aios/setup.json`. Se qualquer uma estiver em `false`, siga no chat principal. Aplique quando o trabalho já exigir uma chamada autorizada. Use a entrega atribuída ao especialista para identificar os efeitos e escolha o seu papel pelo catálogo. Uma atividade feita no próprio chat mantém o esforço desse chat.

| Perfil do projeto | Leve | Normal | Crítica |
| --- | --- | --- | --- |
| Balanced (inicial) | low | medium | high |
| Economic | low | low | medium |
| Uniform | escolha do chat | escolha do chat | escolha do chat |

No Balanced, Luiz e Nanda usam `high`, Elisa usa `medium` e Lia usa `low`. Os outros 38 seguem a criticidade da tarefa, incluindo Dani, Gui, Nina e Sol. Consulte o [esforço dos 42 agentes e o motivo de cada escolha](../../entender-projeto/assets/guide/R02-agent-effort.md).

No Economic, Gui também tem esforço fixo em `medium`. Dani, Nina e Sol têm esforço fixo em `low`. Os 34 papéis dinâmicos seguem a linha do Economic na tabela. Uma preferência explícita de esforço por papel prevalece nos modos Balanced e Economic. Nos perfis Balanced e Economic, o instalador configura `gpt-6.3-astra` nos 42 papéis. A preferência explícita de modelo para o papel prevalece. Se o cliente informar que o modelo está indisponível, indique a opção de usar o perfil Uniform com o modelo do chat.

Para investigações complexas ou projetos prolongados, consulte o [modo persistente e esforço máximo](./persistencia.md). A escolha adicional vale para uma chamada e depende do suporte do cliente.

## Classificar o trabalho

- **Crítica** se a ação afeta produção (`producao`), produz efeito externo (`acao-externa`), é irreversível (`irreversivel`), afeta controles de segurança ou dados protegidos (`seguranca-dados`), realiza migração (`migracao`), exige auditoria de escopo amplo (`auditoria-ampla`) ou tem reversão complexa (`reversao-complexa`). Também é crítica se houver incerteza relevante **e** dependência entre sistemas (`incerteza` + `entre-sistemas`), ou retrabalho estrutural **e** custo alto (`retrabalho` + `custo-alto`).
- **Leve** se o trabalho for local, delimitado, claro, fácil de verificar e reverter. Use somente `local-delimitada` nesse caso. Ler um relatório local sobre produção pode ser leve. Alterar um serviço em produção é crítico.
- **Normal** nos demais casos, inclusive quando faltam dados sobre os efeitos. Registre o sinal pelo efeito observado na tarefa. Com o mesmo papel, perfil, preferências e sinais, o cálculo se repete.

## Aplicar no Codex

Releia `allow-fast-mode-via-chat` no setup a cada pedido e antes de delegar. O padrão é `true`. Com `false`, recuse a ativação de Fast e UltraFast. Se o chat já estiver acelerado, peça Standard antes de delegar. Com `true`, respeite o seletor atual do chat raiz. Só mude a velocidade a pedido explícito, pelo controle do chat raiz, para o próximo turno. Use `set_thread_speed` com `fast` para ligar e `standard` para desligar. Confira a resposta antes de confirmar a troca. Se indisponível, indique o seletor. Desligar Fast é sempre permitido. Subagentes nativos herdam a velocidade atual do chat raiz em chamadas novas e retomadas. Após a troca, use a nova seleção no próximo turno, sem copiar a anterior ou afetar outros chats. Ao voltar a Standard, não reative Fast. Não grave a velocidade no setup, não passe `service_tier` em `spawn_agent` nem altere os TOMLs dos agentes. Preserve modelo e esforço. Se não observar a velocidade, informe que é desconhecida. Use `--velocidade-chat standard` ou `--velocidade-chat fast` apenas quando observado nesta chamada.

Execute o [calibrador do plugin](../../entender-projeto/scripts/calibrar_esforco.py) a partir da instalação carregada. Passe a raiz do projeto, o identificador do papel e uma ocorrência de `--sinal` por efeito. Exemplo a partir de `skills/entender-projeto`:

```sh
python scripts/calibrar_esforco.py --projeto RAIZ --papel zaip-agent-integrator --sinal migracao
```

Use Python 3.11 ou superior da instalação. Na v5.5, use o objeto `chamada` e acrescente a mensagem. Confira `agent_type` e `task_name` com a rota e envie os valores exatos nos campos suportados. O campo legado `parametros_chamada` contém apenas ajustes de modelo e esforço e pode estar vazio mesmo com delegação prevista. Se o cliente não aceitar o nome da tarefa, preserve o papel nativo e relate a limitação de exibição. Um nome no texto da mensagem não seleciona o papel. Para agentes dinâmicos o esforço é passado na criação. Para os fixos, o TOML preparado fornece o esforço. Quando o host exigir um contexto novo para sobrescrever esforço, envie objetivo, fontes, restrições e aceite em uma mensagem curta. Reutilize o agente enquanto o trabalho couber na mesma calibração. Reavalie quando os efeitos mudarem.

No Uniform, os 42 TOMLs omitem modelo e esforço. Prefira a herança do chat quando o host a oferecer. Se o host tiver padrões de subagente diferentes e expuser a seleção atual, informe ao calibrador `--modelo-chat` e `--esforco-chat` juntos e repasse ambos na chamada. A referência é a escolha observada na sessão. Com host sem controle de esforço, ou projeto ainda sem setup verificável, prossiga no contexto disponível e indique a limitação quando ela afetar a entrega. Diferencie o esforço planejado do efetivo, que requer evidência do host. Atualizações de TOML podem exigir uma nova conversa para carregar a configuração. [Precedência de configuração no Codex](https://developers.openai.com/codex/subagents)

Para trocar de modo, aplique o setup de Entender projeto com `--perfil Balanced`, `--perfil Economic` ou `--perfil Uniform`. O Uniform conserva as preferências registradas para uso ao voltar a um dos outros modos. Em uma atualização do piloto antigo, valores gravados anteriormente contam como preferências. Para liberar um papel para a nova calibração, passe seu ID com objeto vazio em `--preferencias`.
