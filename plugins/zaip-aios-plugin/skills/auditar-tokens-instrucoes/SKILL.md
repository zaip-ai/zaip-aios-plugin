---
name: auditar-tokens-instrucoes
description: "Meça tokens de skills, regras e textos em português. Compare versões, localize repetições e verifique se a revisão preserva as instruções."
---

# Auditar tokens de instruções

Defina a versão, os arquivos e o que entra no contexto inicial ou só sob demanda. Compare os mesmos itens com a mesma codificação, ferramenta e quebras de linha. Informe o método. Separe adições e remoções. Para dois ZIPs ZAIP, use [medir.py](./scripts/medir.py) com o ZIP anterior e o novo, nessa ordem, se tiktoken e o cache local estiverem disponíveis. Sem contador, indique a limitação e faça apenas a revisão textual.

Some os tokens antes e depois. Calcule a economia por grupo e no total com `100 × (antes − depois) / antes`. Com base zero, informe só a diferença. Liste blocos repetidos por impacto. Inclua referências obrigatórias no custo de leitura e evite contar o mesmo trecho duas vezes.

Confira permissões, exceções, caminhos e resultados num caso comum e num caso limite. Para skills, inclua um pedido vizinho que deve acionar outra. Distinga conferência estrutural de execução real.

Apresente contagens, regressões e recomendações. Separe medições de projeções. Para estimar gasto real, use frequência de leitura, cache, saída e preços aplicáveis. Sem dados de uso, limite a conclusão aos textos. Não altere arquivos durante a auditoria.

Para o [ZAIP Brain](../sintetizar-conhecimento-empresa/SKILL.md), compare a leitura integral e a seletiva com as mesmas perguntas e fontes. Meça arquivos abertos, bytes UTF-8 e, quando disponível, tokens com o mesmo codificador. Separe o texto das fontes do custo dos comandos, referências, sínteses e resposta. Compare a primeira pesquisa, a repetição e uma alteração isolada. Confira se a resposta mantém evidências, negativas, exceções, divergências, decisões antigas, datas e pendências. Se perder algo, amplie a leitura e refaça a medição. Expresse a economia no universo efetivamente medido.

Sem pasta ou setup, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
