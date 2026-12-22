---
name: auditar-fronteiras-dados
description: "Audite quem pode ler ou gravar em cada tabela e quem realmente o faz. Encontre acessos entre schemas, contas, ambientes e produtos fora da política aprovada."
---

# Auditar fronteiras de dados entre produtos

Faça uma auditoria em leitura, com fontes e ambientes autorizados. Para desenhar entidades use [modelar dados](../modelar-dados/SKILL.md). Para verificar importações e pastas use [auditar arquitetura](../auditar-arquitetura-projeto/SKILL.md). A autorização para auditar não inclui mudar concessões, migrar, fundir cadastros ou consultar dados pessoais reais.

1. Fixe revisão, conta, ambiente e escopo. Identifique a fonte oficial de cada registro, produto responsável, chaves de conta, consumidores, finalidade, canais, política vigente e exceções com responsável e prazo. Se não houver regra confirmada, indique a decisão pendente. Não deduza permissão de uma configuração existente.
2. Compare o desenho com schemas, migrações, consultas, políticas por linha, papéis herdados, credenciais de serviço por referência, vistas, procedimentos, gatilhos e tarefas agendadas. Localize leituras e escritas diretas em tabelas de outro produto. Diferencie pedido por API ou evento da gravação interna pelo proprietário. Registre quem inicia e quem efetivamente executa cada etapa.
3. Acompanhe os dados também em filas, réplicas, caches, arquivos, exportações, logs e [provedores de IA](../avaliar-qualidade-ia/SKILL.md). Confira destino, campos mínimos, isolamento, retenção e descarte. Verifique duplicação de fonte oficial, mistura de ambientes e governança das migrações. Para estruturas legadas registre prazo e compatibilidade de leitura e retorno com [contratos entre módulos](../validar-contratos-modulos/SKILL.md).
4. Separe permissão concedida, indício no código e execução observada. Para um ensaio autorizado, use projeto descartável com duas contas fictícias, ID local repetido e dados diferentes. Verifique uma operação permitida e outra negada por produto. Comprove no servidor que a negativa não devolve dados nem altera banco, cache, fila, lançamento ou envio. Teste também revogação e troca de ambiente. Veja [permissões do produto](../validar-permissoes-produto/SKILL.md).
5. Entregue uma linha por recurso, ator, operação e canal. Inclua fonte responsável, autorização esperada, permissão efetiva, ação observada, evidência sanitizada, risco, correção mínima e reteste. Destaque acesso cruzado e efeito indevido. Falta de registros ou de teste significa cobertura pendente. Preserve as exceções formalmente aprovadas.

## Conferir a matriz local

Na pasta desta skill execute `python -B scripts/conferir.py politica.json evidencias.json` com Python 3.10+. O [verificador](./scripts/conferir.py) compara dois arquivos locais preparados a partir de fontes independentes. Use identificadores técnicos e pseudônimos. Não inclua valores de registros ou credenciais.

Em `politica.json` inventarie recursos com dono e casos esperados. Inclua operações proibidas. Cada caso representa um acesso delimitado ao recurso, no canal e entre as contas e ambientes indicados.

~~~json
{"donos":{"vendas.pedido":"vendas"},"casos":[
  {"id":"c1","ator":"vendas","recurso":"vendas.pedido","acao":"gravar","canal":"sql","conta":"a","conta_alvo":"a","ambiente":"lab","ambiente_alvo":"lab","permitido":true},
  {"id":"c2","ator":"agenda","recurso":"vendas.pedido","acao":"ler","canal":"sql","conta":"a","conta_alvo":"b","ambiente":"lab","ambiente_alvo":"lab","permitido":false}
]}
~~~

Em `evidencias.json` use o ID de cada caso após confirmar os mesmos parâmetros nos registros. Informe o acesso efetivo em `concedido`, o resultado observado em `aceito` e qualquer dado retornado ou efeito produzido em `efeito`. Use booleanos ou omita um campo desconhecido.

~~~json
[{"id":"c1","concedido":true,"aceito":true,"efeito":true,"prova":"execucao-1"},
 {"id":"c2","concedido":false,"aceito":false,"efeito":false,"prova":"execucao-2"}]
~~~

Inclua na política o campo `excecao` com ID da autorização vigente para escrita SQL direta de outro produto ou acesso entre contas ou ambientes intencionalmente permitido. Confira alcance e vigência manualmente. O código 1 sinaliza divergência, 2 indica entrada inválida ou evidência insuficiente e 0 indica coerência apenas nos casos comparados. O script não consulta o banco, autentica a origem da prova nem descobre fluxos omitidos dos dois arquivos.
