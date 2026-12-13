---
name: planejar-recuperacao
description: "Crie ou revise um plano de recuperação de aplicação, banco e arquivos com objetivo de perda de dados e prazo de retorno."
---

# Planejar backup e recuperação

Entregue planos e respostas pontuais na conversa por padrão. Salve um arquivo Markdown somente quando o usuário pedir, quando necessário para reutilização em outras tarefas ou quando a tarefa exigir alterar um arquivo existente; não crie arquivos de memória ou índice apenas para uma resposta pontual. Para planos, não crie Word por padrão: só produza se solicitado ou se for necessário ao entregável para leitura ou edição pela equipe. Brandbooks, manuais e relatórios podem justificar Word. Respeite os formatos pedidos; se alterar um par vigente, reconcilie seus formatos conforme o [procedimento de pares](./references/PARES.md).

Consulte as fontes existentes nas áreas pertinentes (`.agents/operations/`, `.agents/architecture/`). Quando for necessário salvar material, use a pasta da área responsável em `.agents/<área>/`, salvo destino solicitado ou convenção existente. Preserve fontes existentes e siga a estrutura do projeto para código e configuração. Registre apenas informação importante e duradoura, necessária a outras tarefas ou expressamente solicitada. Prefira atualizar a fonte existente na área responsável; não crie ficha, índice ou catálogo só porque uma entrega foi salva. Se indispensável um registro novo, use a pasta da área e inclua somente contexto, fonte e vigência necessários. Atualize a informação vigente sem duplicar históricos; preserve registros existentes e decisões humanas. Em consulta, apenas leia.

Aplique o método desta edição em [Operações e passagem de trabalho](./references/zaip/operacoes.md), [Arquitetura de software](./references/zaip/arquitetura.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Identifique o serviço crítico, dependências e quem pode restaurar. Registre a perda de dados aceitável e o tempo de retorno se a equipe os tiver definido. Relacione cada componente à sua cópia, versão, credencial de recuperação e ordem de restauração, sem registrar segredos. A existência de arquivo de backup só comprova que ele existe.

Descreva uma restauração em destino isolado e os critérios que atestam integridade e funcionalidade. Verifique uma jornada de negócio além da contagem de arquivos. Inclua o ponto de decisão antes de trocar tráfego ou promover a cópia. Entregue último teste conhecido, resultado e lacunas que impedem afirmar recuperação.

Use o [ensaio de restauração](../ensaiar-restauracao-da-stack/SKILL.md) para vincular objetivo, arquivo e serviços verificados. Registre as dependências da estação, a recuperação do cofre e o tempo de reposição de host separadamente do tempo gasto para iniciar os clones.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
