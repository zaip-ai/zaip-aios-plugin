---
name: manter-catalogo-produtos
description: Manter o catálogo de produtos e serviços no Brain ao criar, revisar, corrigir ou retirar um produto, módulo, serviço ou oferta após decisão aprovada. Use também para conferir a cobertura do portfólio sem alterar registros.
---

# Manter catálogo de produtos e serviços

A ficha explica o que uma pessoa resolve, como usa a solução e em que condições pode contratá-la. O destino único é `.agents/context/product/knowledge/product-catalog.md` na empresa autorizada. Confira as regras aplicáveis em `product/rules/` e a decisão aprovada em `.agents/decisions/`. O catálogo resume o efeito dela e aponta para a fonte.

## Quando agir

1. Em toda decisão nova aprovada, inclusive durante uma tarefa, verifique se mudou público, problema, entrega, funcionamento, estágio, preço, canal, disponibilidade, exceção, vínculo técnico ou encerramento de produto, módulo, serviço ou oferta. Se o efeito for apenas interno e não mudar a ficha, encerre sem gravar.
2. Confira a empresa, o responsável com alçada, a aprovação, o identificador, a data, o início e o fim da vigência, as condições e o destino autorizado. Diferencie aprovação da tarefa, aprovação do conteúdo e autorização de registro. Aproveite autorização explícita que já cubra o pedido. Em análise, ideia, brief preliminar, proposta pendente ou escopo incerto, mostre a diferença no chat e preserve os arquivos.
3. Leia a fonte vigente e as fichas afetadas. Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/project-catalog.md` apenas para conferir vínculos documentados, sem varrer repositórios. Se faltar fonte, houver conflito sem precedência clara ou o registro estiver vedado, indique a lacuna e suspenda só o item afetado. Não deduza estágio por pasta, Git, contagem de nós ou código local.

## Aplicar uma mudança

- Procure a combinação de família e nome, incluindo nomes anteriores, aliases e fontes. Em renomeação ou mudança de família, mova a mesma ficha. Vários projetos podem sustentar uma solução e uma decisão pode alterar várias fichas. Não crie uma por tarefa, versão ou projeto.
- Compare a diferença com o texto atual. Se já refletida, não regrave nem altere a data. Se for uma solução nova aprovada, crie apenas a ficha real. Crie o arquivo com título e data de referência somente na primeira gravação autorizada. Nunca instale um catálogo preenchido com exemplos.
- Mostre o texto exato e o destino de cada mudança junto da fonte principal na revisão de memória. Grave a decisão uma vez pelo fluxo autorizado. Para fonte já registrada, apenas referencie. Releia os destinos antes da edição. Se outra pessoa mudou o trecho, refaça a comparação e confirme apenas o que excede a autorização.
- Aplique a edição Markdown restrita às fichas afetadas, preservando as demais. Não envie a ficha inteira ao registrador de fatos. Se a gravação principal falhar, não aplique a ficha. Se a ficha falhar depois, informe a pendência e retome só a edição faltante.
- Em vigência futura, mantenha a condição atual e indique quando a nova começa. Delimite exceções por público, canal ou contrato. Em correção, revogação ou retirada, cite a fonte substituta, explique o que continua disponível e suspenda a indicação de novas vendas quando aplicável. Mantenha o último estágio comprovado com seu período em Situação. Não apague a fonte. Preserve a evolução no Git, sem cópias em pastas de histórico.
- Restrinja os textos ao necessário. Exclua segredos, dados pessoais, conversas privadas, detalhes confidenciais de clientes, caminhos locais e conteúdo de `.local`. Não publique, exporte nem envie registros a terceiros.

## Escrever a ficha

Use `## Família` e `### Nome`. Escreva os onze campos abaixo na ordem indicada, uma linha por campo, sem dois-pontos depois do negrito. Confira o [exemplo fictício em Markdown](./assets/modelo.txt) apenas como referência de formato.

- **Tipo** Produto para uma solução, Módulo para uma capacidade específica, Serviço para o trabalho prestado ao cliente e Oferta para as condições de contratação ou o pacote comercial.
- **Estágio** Planejado para escopo aprovado, Em validação para teste documentado, Em uso para uso confirmado ou Publicado para distribuição comprovada. Publicação não comprova venda. Se faltar evidência para qualquer estágio, deixe a ficha pendente.
- **Público** Quem utiliza ou contrata e em qual situação.
- **Problema** Dificuldade observável que motiva a escolha.
- **Entrega** Resultado concreto, com os limites acordados.
- **Como funciona** Exemplo de uso, da entrada ao resultado.
- **Situação** Identificador e data da fonte, evidência de estágio, vigência e exceções.
- **Comercial** Disponibilidade, condições e restrições comprovadas. Use “Não informado” para preço ou condição ausente.
- **Próximo passo** Ação aprovada ou recomendação identificada como sugestão, sem prometer prazo.
- **Projetos** Identificadores confirmados entre crases separados por vírgula ou Nenhum se não houver vínculo documentado.
- **Fontes** Links Markdown relativos ao arquivo para documentos autorizados dentro de `.agents`, com a referência da decisão vigente.

Preserve as fichas existentes do tipo Oferta, inclusive as que descrevem serviços. Só altere o tipo quando a decisão aprovada autorizar a reclassificação. Nesse caso, edite a mesma ficha. Separe Serviço e Oferta apenas quando forem objetos distintos documentados, como uma oficina e um pacote que combina a oficina com acompanhamento.

## Conferir e responder

Releia o resultado. Confira onze campos preenchidos, nomes únicos por família, datas, fontes acessíveis, projetos existentes, distinção entre uso e venda e ausência de modificações fora do escopo. Repita a comparação com a mesma decisão e confirme diferença vazia. Se houver Brain local, confira o leitor de Portfólio com a cópia atualizada conforme o fluxo do projeto. Informe fichas criadas, alteradas, já vigentes e pendentes, com motivo e caminho. O procedimento ocorre ao tratar a decisão, sem monitoramento em segundo plano.
