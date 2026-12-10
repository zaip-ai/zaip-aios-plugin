# Calibrar o esforço de uma delegação

Respeite as chaves `ativo` e `delegar` de `.agents/zaip-aios/setup.json`. Se qualquer uma estiver em `false`, siga no chat principal. Aplique quando o trabalho já exigir uma chamada autorizada. Use a entrega atribuída ao especialista para identificar os efeitos e escolha o seu papel pelo catálogo. Uma atividade feita no próprio chat mantém o esforço desse chat.

| Perfil do projeto | Leve | Normal | Crítica |
| --- | --- | --- | --- |
| Equilibrado (inicial) | low | medium | high |
| Econômico | low | low | medium |
| Uniforme | escolha do chat | escolha do chat | escolha do chat |

No equilibrado, Luiz e Nanda usam `high`, Elisa usa `medium` e Lia usa `low`. Os outros 38 seguem a criticidade da tarefa, incluindo Dani, Gui, Nina e Sol. Consulte o [esforço dos 42 agentes e o motivo de cada escolha](../../entender-projeto/assets/guide/esforco-dos-agentes.md).

No econômico, Gui também tem esforço fixo em `medium`. Dani, Nina e Sol têm esforço fixo em `low`. Os 34 papéis dinâmicos seguem a linha do econômico na tabela. Uma preferência explícita de esforço por papel prevalece nos modos equilibrado e econômico. O modelo segue a configuração do chat, salvo preferência explícita de modelo para o papel ou padrão de subagentes do host.

## Classificar o trabalho

- **Crítica** se a ação afeta produção (`producao`), produz efeito externo (`acao-externa`), é irreversível (`irreversivel`), afeta controles de segurança ou dados protegidos (`seguranca-dados`), realiza migração (`migracao`), exige auditoria de escopo amplo (`auditoria-ampla`) ou tem reversão complexa (`reversao-complexa`). Também é crítica se houver incerteza relevante **e** dependência entre sistemas (`incerteza` + `entre-sistemas`), ou retrabalho estrutural **e** custo alto (`retrabalho` + `custo-alto`).
- **Leve** se o trabalho for local, delimitado, claro, fácil de verificar e reverter. Use somente `local-delimitada` nesse caso. Ler um relatório local sobre produção pode ser leve. Alterar um serviço em produção é crítico.
- **Normal** nos demais casos, inclusive quando faltam dados sobre os efeitos. Registre o sinal pelo efeito observado na tarefa. Com o mesmo papel, perfil, preferências e sinais, o cálculo se repete.

## Aplicar no Codex

Execute o [calibrador do plugin](../../entender-projeto/scripts/calibrar_esforco.py) a partir da instalação carregada. Passe a raiz do projeto, o identificador do papel e uma ocorrência de `--sinal` por efeito. Exemplo a partir de `skills/entender-projeto`:

```sh
python scripts/calibrar_esforco.py --projeto RAIZ --papel zaip-agent-integrator --sinal migracao
```

Use os campos retornados em `parametros_chamada` na chamada nativa, com o papel indicado. Para agentes dinâmicos o esforço é passado na criação. Para os fixos, o TOML preparado fornece o esforço. Quando o host exigir um contexto novo para sobrescrever esforço, envie objetivo, fontes, restrições e aceite em uma mensagem curta. Reutilize o agente enquanto o trabalho couber na mesma calibração. Reavalie quando os efeitos mudarem.

No uniforme, os 42 TOMLs omitem modelo e esforço. Prefira a herança do chat quando o host a oferecer. Se o host tiver padrões de subagente diferentes e expuser a seleção atual, informe ao calibrador `--modelo-chat` e `--esforco-chat` juntos e repasse ambos na chamada. A referência é a escolha observada na sessão. Com host sem controle de esforço, ou projeto ainda sem setup verificável, prossiga no contexto disponível e indique a limitação quando ela afetar a entrega. Diferencie o esforço planejado do efetivo, que requer evidência do host. Atualizações de TOML podem exigir uma nova conversa para carregar a configuração. [Precedência de configuração no Codex](https://developers.openai.com/codex/subagents)

Para trocar de modo, aplique o setup de Entender projeto com `--perfil equilibrado`, `--perfil economico` ou `--perfil uniforme`. O uniforme conserva as preferências registradas para uso ao voltar a um dos outros modos. Em uma atualização do piloto antigo, valores gravados anteriormente contam como preferências. Para liberar um papel para a nova calibração, passe seu ID com objeto vazio em `--preferencias`.
