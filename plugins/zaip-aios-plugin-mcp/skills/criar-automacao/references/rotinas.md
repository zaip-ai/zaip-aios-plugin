# Rotinas do projeto no Codex

Uma pessoa pode trazer os arquivos prontos e pedir o agendamento pelo assunto. O setup geral só prepara o projeto. “Quais rotinas tenho?” lista as definições em leitura.

| Pedido no chat | Efeito no Codex |
| --- | --- |
| Instale as rotinas deste projeto | Cadastre as elegíveis ausentes como pausadas. Preserve os cadastros existentes, inclusive os ativos. |
| Agende a rotina de e-mail | Selecione a definição correspondente e crie ou atualize seu cadastro como ativo. |
| Agende todas as rotinas | Aplique o agendamento a cada definição elegível, com sua própria frequência e fuso. |
| Atualize os agendamentos conforme os arquivos | Atualize as diferenças nos cadastros existentes. Preserve ativo ou pausado. Informe quais ainda precisam de instalação. |

## Ler as definições

Na raiz do projeto escolhido, liste os arquivos Markdown diretamente em `.agents/routines/`. Ignore README, índices e links que saiam do projeto. Leia o conteúdo antes de agir. Exemplos, rascunhos e modelos a configurar ficam fora de instalações e agendamentos, inclusive em lote. Para usar o exemplo da fila, primeiro defina horário, fuso e escopo com a pessoa e transforme o exemplo em uma rotina vigente mediante pedido.

Aceite texto livre. Procure título, frequência com horário e fuso, fonte, ação permitida, destino do resultado, condições de aviso e de parada. Aplique limites já informados no chat. Se um dado essencial estiver indefinido, indique exatamente qual falta. Se houver várias contas ou caixas possíveis, identifique a autorizada. Para um pedido específico, prefira ID ou arquivo exato, depois título ou assunto inequívoco. Apresente as opções se houver empate. Num lote continue com as rotinas independentes e informe pendências por arquivo.

Por exemplo, o arquivo `resumo-email.md` poderia conter o texto abaixo. O exemplo ilustra o formato de uma definição que a equipe pode preencher e aprovar no seu projeto.

> # Resumo de e-mail
>
> ID: resumo-email
>
> Todos os dias às 09h, em America/Sao_Paulo, leia os e-mails recebidos desde o início do dia na caixa de atendimento indicada no projeto. Entregue o resumo no resultado da rodada, com referências às mensagens que exigem resposta. Avise se houver urgência. Se a caixa estiver indisponível, informe a pendência e encerre. Não envie nem altere mensagens.

## Conferir o agendador

Identifique o projeto aberto no cliente e a pasta física da execução. Para executar uma rotina deste repositório, vincule o cadastro no Codex à pasta do projeto. Localize os cadastros existentes pelos recursos de consulta do host e confira seu projeto, ID e prompt. Se o host orientar a leitura das definições locais, use-as somente para consulta. Quando não puder consultar o estado, mantenha o cadastro pendente.

Use no prompt uma linha estável, por exemplo `Rotina ZAIP: resumo-email`, junto ao caminho relativo da definição. A identidade é o par projeto e ID da rotina. Prefira o ID declarado no Markdown. Sem ID, use o nome do arquivo sem a extensão e avise que ele deve permanecer estável. Se o arquivo já vinculado mudar de nome ou de ID, reconcilie pelo cadastro anterior antes de criar outro. Identificadores repetidos na pasta, mais de um cadastro para a mesma rotina ou possível vínculo antigo sem confirmação exigem resolução. Não altere automações de outro projeto. Se uma definição sumiu, informe a divergência e preserve o cadastro.

Confira se a frequência e o fuso são representáveis pelo host, inclusive nas mudanças sazonais. Verifique os requisitos de execução, como o acesso de leitura à caixa ou à conta Stripe no ambiente da rotina. Um campo desconhecido ou conector não verificado impede afirmar que a rotina executará. Para ativar, deixe pendente o item cujo acesso ou horário não pôde ser confirmado. Na instalação pausada, indique acessos que ainda precisam ser conferidos. Não abra mensagens, consulte transações ou execute a rotina para testar o cadastro.

Em lote, use o [planejador de cadastros](../scripts/planejar_rotinas.py) para aplicar a tabela aos itens selecionados. Ele lê JSON da entrada padrão e só devolve um plano. Passe `instalar`, `agendar` ou `atualizar` no argumento. Para cada item informe `id`, `estado` observado no projeto (`ausente`, `pausada`, `ativa`), `alterada` (diferença observada em campos gerenciados) e, se houver, `pendencia` com o motivo para não atuar. Inclua conflitos detectados em toda a pasta mesmo quando a seleção for parcial. Não infira ausência a partir de uma consulta incompleta. Exemplo de entrada:

    [{"id":"resumo-email","estado":"pausada","alterada":false}]

## Aplicar e verificar

Use a ferramenta nativa do agendador para aplicar cada ação. No projeto preparado, inclua no prompt a leitura de `ativo` em `.agents/zaip-aios/setup.json` no início da rodada. Encerre se estiver desativado. No prompt peça para reler a definição na pasta do projeto a cada rodada. Inclua os limites autorizados, o destino do resultado e a instrução de parar se o arquivo faltar, virar rascunho ou ampliar o escopo. Consultar e-mail ou relatórios Stripe autoriza leitura. Enviar mensagens, cobrar ou mudar dados exige autorização específica. Preserve as preferências e os campos do cadastro fora do pedido.

Releia o cadastro antes de gravar e confira o ID, projeto, estado e horário depois. Em caso de timeout, consulte o host antes de tentar novamente. Adie o item quando o resultado continuar incerto. Mudanças de frequência ou fuso no Markdown precisam de sincronização com o agendador. Mudanças de texto dentro do escopo autorizado serão lidas na próxima rodada.

Responda com uma linha por rotina, o estado verificado, seu ID no Codex e qualquer pendência. Mostre o próximo disparo apenas se o host o expuser. Uma sugestão aguardando confirmação no cliente permanece pendente. A primeira execução só pode ser confirmada pelo resultado observado. Sem ferramenta nativa, informe quais definições estão preparadas e quais aguardam cadastro. Evite um segundo histórico no projeto.
