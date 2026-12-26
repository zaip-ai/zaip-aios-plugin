# 14 · Jornadas e tarefas

## Como organizar uma entrega em Work?

### Comece pelo menor agrupamento útil

Uma correção isolada pode ser uma tarefa avulsa. Se várias entregas buscam o mesmo resultado, crie uma jornada com objetivo e aceite. Use uma subjornada quando uma frente tiver escopo, dependências e testes próprios. Resultados independentes justificam jornadas diferentes.

### Confira um exemplo

Para lançar uma campanha, agrupe página e anúncios em uma jornada. Se a página tiver testes de formulário e acessibilidade, ela pode ser uma subjornada. A tarefa de revisar o orçamento pode ficar diretamente na jornada. Ajustar uma fatura alheia à campanha é avulso.

### Altere vínculos com rastreabilidade

`.agents/work/tasks/` guarda tarefas com estado e relações. `journeys/index.json` reúne jornadas e filhas. `subjourneys/` contém complementos. Confira o vínculo sugerido e confirme a mudança preservando IDs e histórico. Os documentos em `memories/prds/` e `memories/specs/` podem servir de referência.

> Defina o resultado na jornada, os testes específicos na frente e o critério verificável na tarefa avulsa. Por exemplo, conferir o envio de um formulário com dados de teste.
