# 09 · Regras e skills

## Como o agente escolhe o que fazer?

### Entenda as regras

`.agents/rules/zaip-workflow.md` orienta a leitura inicial, a escolha da rota e a proteção dos dados. `.agents/requirements/zaip-queue.md` especifica o que uma tarefa persistente precisa para entrar na fila, ser assumida e ser encerrada.

### Escolha um método

Um `SKILL.md` descreve entradas, passos e resultado. As skills podem vir do plugin ou de `.agents/skills/`. “Prepare uma conta demo no meu sistema” usa `preparar-demonstracao-sistema`. “Avalie a gravação da demonstração” usa `analisar-demonstracao-produto`.

### Verifique as ferramentas

`.agents/tools/` reúne programas locais para consultar a fila, validar dados e atualizar visualizações. Use `python -B .agents/tools/zaip.py guia` para listar os assuntos instalados. Acrescente o tema, como `guia fila`, para ler só o trecho relevante.

> Para a demo, confirme o ambiente, reutilize apenas uma conta de teste confirmada e combine acesso, dados fictícios, isolamento e expiração. Autorize a criação da conta e a limpeza separadamente.
