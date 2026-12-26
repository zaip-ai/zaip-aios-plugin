# 09 · Regras e skills

## Como o agente escolhe o que fazer?

### Entenda as regras

`.agents/rules/zaip-workflow.md` orienta a leitura inicial, a escolha da rota e a proteção dos dados. `.agents/requirements/zaip-queue.md` especifica o que uma tarefa persistente precisa para entrar na fila, ser assumida e ser encerrada.

### Escolha um método

Um `SKILL.md` descreve quando usar o método, entradas, passos e resultado. As skills podem vir do plugin ou de `.agents/skills/`. Suas pastas podem incluir referências, modelos e scripts. Peça “Que método você usaria para calcular o custo por cliente? Quais dados faltam?”

### Verifique as ferramentas

`.agents/tools/` reúne programas locais para consultar a fila, validar dados e atualizar visualizações. Use `python -B .agents/tools/zaip.py guia` para listar os assuntos instalados. Acrescente o tema, como `guia fila`, para ler só o trecho relevante.

> Se o pedido envolver publicação ou acesso protegido, confira a autorização e o responsável. Encontrar uma skill apenas indica que existe um método.
