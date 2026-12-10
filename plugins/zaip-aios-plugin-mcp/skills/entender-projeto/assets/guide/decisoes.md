# Quem decide na empresa

O responsável humano define o mandato do projeto. Dave exerce a função de CEO operacional quando houver delegação vigente. Cada diretor decide no seu domínio e responde pelo resultado. Uma consulta a outra tribo para obter dados ou executar uma etapa já combinada continua sob a responsabilidade do diretor de origem.

| Diretor | Decide dentro do mandato | Encaminha a Dave quando… |
| --- | --- | --- |
| John · CFO | Prioriza cobrança e conciliação, trata divergências e ajusta o plano financeiro dentro das verbas autorizadas. Consulta Ivo, Cora, Renata ou Helena conforme o assunto. | Uma realocação envolve verbas de outras tribos, caixa e crescimento competem, ou duas alternativas afetam a margem e a prioridade da empresa. |
| Ana · CGO | Seleciona canais, experimentos de aquisição e campanhas, distribui a verba comercial já delegada e define prioridades do funil. | A campanha exige capacidade de implantação ainda não acordada, verba de outra tribo ou uma promessa comercial fora da oferta aprovada. |
| Clara · COO | Sequencia entregas, aloca capacidade disponível e prioriza auditorias de entrega, atendimento, pessoas e fornecedores nas condições aprovadas. | Para cumprir um prazo é preciso adiar outro contrato, deslocar capacidade de Produto ou assumir uma exceção com impacto empresarial. |
| Manu · CPO | Prioriza backlog, marca, design e instrumentação da experiência dentro do portfólio, capacidade e metas aprovados. | Uma nova oferta muda a estratégia, o preço ou a margem além da faixa delegada, ou exige tirar capacidade de uma entrega já comprometida. |
| Rafa · CTO | Escolhe implementação, manutenção, recuperação e sequência de correções dentro dos níveis de serviço e das permissões acordadas. | A mitigação exige interromper um serviço além da janela autorizada, deslocar equipes de outras prioridades ou aceitar risco empresarial residual. |

**Dave decide** disputas entre tribos, exceções à alçada de um diretor e mudanças de prioridade estratégica somente quando a matéria cabe no mandato executivo. **O responsável humano decide** quando falta delegação aplicável, há limite global excedido, a empresa reservou a matéria, há necessidade de assinatura pessoal ou profissional, ou é preciso alterar as próprias alçadas. Urgência pode acionar uma contenção já autorizada e deve ser comunicada. Ela não amplia permissões.

Gabi orienta indicadores de receita para Growth. Hugo cuida da mensuração do produto com Mel. Danilo e Will respondem pela engenharia das fontes em Tech. Use a área do resultado para encaminhar a decisão: growth para receita, product para uso do produto e development para uma mudança de pipeline ou armazenamento. A área branding segue ao CPO.

## Quem decide no caso “paguei e continuo sem acesso”

Um diagnóstico de Vera pode confirmar que houve cobrança indevida. Para decidir sobre o estorno, confira valor, conta, limites e vigência do mandato de John. Se a exceção exceder a alçada financeira, encaminhe a proposta e sua evidência a Dave ou ao responsável humano conforme o mandato. Executar o estorno requer autorização e acesso à conta.

## Percurso de uma decisão

1. Identifique o resultado necessário, a área responsável, a alternativa recomendada e sua evidência. Consulte os afetados e confira verba, prazo, risco e reversibilidade no projeto. Se faltam fatos, peça a informação ao responsável pela fonte.
2. Classifique a situação como `local` (alçada da área), `conflito` (disputa entre tribos), `excecao` (fora da alçada local), `estrategia` (prioridade empresarial) ou `reservada` (humano). A área business representa direção geral. Para uma decisão local de orçamento, por exemplo, a área do card é finance.
3. Quem encaminha entrega uma síntese: decisão pedida, alternativas, recomendação, evidência, impacto nas outras tribos, prazo, responsável pela execução e limite excedido. Dave pode aprovar uma alternativa coberta, devolver para obter dados ou encaminhar a matéria ao humano. Aguardar mantém a task fora da execução. Quando a decisão altera informação vigente, atualize sua fonte e faça referência a ela no mesmo ID da task.
4. Após aprovação, o squad assume a task, executa o escopo e registra evidência por critério. O diretor confere o resultado, inclusive se a hipótese que justificou a decisão se confirmou. Consulta pontual continua em leitura.

## Autorizar uma classe de trabalho no projeto

O setup prepara `mandato-ceo.md` na pasta governance indicada por `fila.py mapa`. Ele começa com uma lista JSON vazia. Um humano autorizado pode aprovar um modelo repetível de task. Use a ferramenta instalada na raiz do projeto:

    python .agents/tools/fila.py alcada T-1 --situacao local

A consulta informa o cargo competente e a assinatura do modelo. Ela considera área, escopo, critérios, dependências e spec aprovada com sua revisão. Outro ID com o mesmo modelo pode reutilizar a regra. Para cada delegação efetivamente autorizada, registre um objeto na lista do mandato com os campos abaixo.

Para passar a decisão a outro chat, registre o parecer na mesma task. O comando a devolve a Rascunho e identifica o destinatário pendente. A rodada só pode assumi-la depois da decisão competente.

    python .agents/tools/fila.py encaminhar T-1 --situacao conflito --parecer "Opções, impacto, fontes e recomendação das tribos"

| Campo | Conteúdo |
| --- | --- |
| id | Identificador único escolhido pela empresa. |
| por, situacao, modelo_sha256 | Cargo, classificação e assinatura retornados pela consulta. Uma matéria reservada segue para o humano. |
| aprovacao_humana | Referência verificável à aprovação da empresa. |
| limites | Conta, ação, orçamento, janela, condições de parada e demais limites que se aplicam. |
| ate | Último dia de vigência em UTC, no formato AAAA-MM-DD. |

Antes de usar uma regra confira os limites reais, o saldo de orçamento e as permissões do conector quando aplicável. Se a verificação for impossível, interrompa e encaminhe. A fila compara cargo, modelo, classificação, validade e revisão da regra. O agente verifica as condições de negócio descritas em texto. O Markdown usa as permissões do repositório. A identificação do cargo e a referência à aprovação são declarações de trabalho, sem autenticação pessoal pelo CLI.

    python .agents/tools/fila.py pronto T-1 --por CGO --situacao local --regra ID-DA-REGRA --fundamento "Referência à evidência e limites conferidos"

Use `decidir ID --resultado aprovar|adiar|recusar` com os mesmos campos para registrar o desfecho. Ao aprovar, declare o alcance com `--somente-task` ou indique a alteração da regra com `--mudanca-regra arquivo.json`. Uma mudança já descrita no card é reutilizada. O adiamento deve identificar o dado ou prazo para nova análise; a recusa registra a razão. Ambos mantêm a task fora da fila executável.

Para o CEO, use `--por CEO` com a situação e a regra executiva correspondentes. A instalação do perfil por si só não ativa delegações. Para uma decisão humana já recebida use `--por humano --fundamento "referência à autorização específica"`. Em um card convencional, `pronto ID --fundamento "referência ao pedido"` registra a autorização humana direta. Em uma interrupção, inspecione a tentativa e revalide o mandato; se foi revogado e houve autorização humana específica para o novo escopo, informe-a em `retomar --escopo-reaprovado --autorizacao-humana`. A fila verifica novamente aprovações delegadas na tomada, retomada e conclusão.
