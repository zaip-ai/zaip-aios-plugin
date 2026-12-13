---
name: checar-deploy-producao
description: "Confira em leitura qual versão atende a URL de produção e teste a jornada indicada. Use para conferir se a versão já está no ar. Informe URL, versão observada e limite do teste."
---

# Conferir um deploy em produção

Antes de usar ferramenta com efeito externo, confira a ação, o destino e o pedido original. Transporte as restrições literais para cada delegado. Verifique cada efeito com o [verificador de limites](../coordenar-trabalho/scripts/limites.py) passando o pedido original e --efeito com a operação prevista. Uma recusa encerra essa operação. A ausência de veto ainda exige autorização para a ação. “Sem push” permite conferir a versão em leitura. “Só rascunho” termina com o texto ou, quando solicitado, o ID de rascunho. Preserve uma rotina pausada. Declare envio, publicação ou ativação somente com confirmação do destino.

Entregue planos e respostas pontuais na conversa por padrão. Salve um arquivo Markdown somente quando o usuário pedir, quando necessário para reutilização em outras tarefas ou quando a tarefa exigir alterar um arquivo existente; não crie arquivos de memória ou índice apenas para uma resposta pontual. Para planos, não crie Word por padrão: só produza se solicitado ou se for necessário ao entregável para leitura ou edição pela equipe. Brandbooks, manuais e relatórios podem justificar Word. Respeite os formatos pedidos; se alterar um par vigente, reconcilie seus formatos conforme o [procedimento de pares](./references/PARES.md).

Consulte as fontes existentes nas áreas pertinentes (`.agents/operations/`, `.agents/development/`). Quando for necessário salvar material, use a pasta da área responsável em `.agents/<área>/`, salvo destino solicitado ou convenção existente. Preserve fontes existentes e siga a estrutura do projeto para código e configuração. Registre apenas informação importante e duradoura, necessária a outras tarefas ou expressamente solicitada. Prefira atualizar a fonte existente na área responsável; não crie ficha, índice ou catálogo só porque uma entrega foi salva. Se indispensável um registro novo, use a pasta da área e inclua somente contexto, fonte e vigência necessários. Atualize a informação vigente sem duplicar históricos; preserve registros existentes e decisões humanas. Em consulta, apenas leia.

Aplique o método desta edição em [Operações e passagem de trabalho](./references/zaip/operacoes.md), [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Identifique aplicação, URL, ambiente, release ou digest esperado. Confira evidência do build, artefato, implantação e versão servida. Em sites distribuídos, considere cache, região, redirecionamentos e diferença entre preview e domínio oficial.

Faça verificação de leitura no alvo autorizado usando um sinal observável da mudança e compare com a versão esperada. Uma resposta 200 prova alcance daquela rota. Entregue versão observada, teste funcional, horário e lacunas. O pedido de checagem não inicia outro deploy.

Para uma VPS compartilhada, compare a versão exposta pela API com o digest implantado e confira os serviços do projeto Compose correto. Se houver worker, acompanhe pelo identificador um job de teste autorizado pelo fluxo de deploy ou um job já processado na nova versão. Verifique seu resultado final e a continuidade do projeto vizinho. Registre quais dessas verificações tiveram evidência no destino.

Confronte o SHA da release e o digest reportado pelo [receptor da VPS](../preparar-pipeline-github/references/release-vps.md) com a jornada pelo domínio. Em pré-release prove ainda que o mesmo deploy deixou o digest de produção intacto.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
