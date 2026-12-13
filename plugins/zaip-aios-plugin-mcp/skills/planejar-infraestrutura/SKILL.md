---
name: planejar-infraestrutura
description: "Planeje a infraestrutura ou coordene o deploy de backend na VPS Hostinger via Terraform, Docker Compose e GitHub Actions. Revise DNS, recursos de nuvem, plano de mudança e reversão."
---

# Planejar infraestrutura e hospedagem

Entregue planos e respostas pontuais na conversa por padrão. Salve um arquivo Markdown somente quando o usuário pedir, quando necessário para reutilização em outras tarefas ou quando a tarefa exigir alterar um arquivo existente; não crie arquivos de memória ou índice apenas para uma resposta pontual. Para planos, não crie Word por padrão: só produza se solicitado ou se for necessário ao entregável para leitura ou edição pela equipe. Brandbooks, manuais e relatórios podem justificar Word. Respeite os formatos pedidos; se alterar um par vigente, reconcilie seus formatos conforme o [procedimento de pares](./references/PARES.md).

Consulte as fontes existentes nas áreas pertinentes (`.agents/architecture/`, `.agents/operations/`). Quando for necessário salvar material, use a pasta da área responsável em `.agents/<área>/`, salvo destino solicitado ou convenção existente. Preserve fontes existentes e siga a estrutura do projeto para código e configuração. Registre apenas informação importante e duradoura, necessária a outras tarefas ou expressamente solicitada. Prefira atualizar a fonte existente na área responsável; não crie ficha, índice ou catálogo só porque uma entrega foi salva. Se indispensável um registro novo, use a pasta da área e inclua somente contexto, fonte e vigência necessários. Atualize a informação vigente sem duplicar históricos; preserve registros existentes e decisões humanas. Em consulta, apenas leia.

Aplique o método desta edição em [Arquitetura de software](./references/zaip/arquitetura.md), [Operações e passagem de trabalho](./references/zaip/operacoes.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Desenhe origem, domínio, ambiente, persistência, dependências e recurso realmente alterado. Em um plano fornecido, diferencie criação, mudança no lugar e substituição. Para Hostinger com DNS da Cloudflare, identifique quem hospeda a aplicação, quem responde pelo DNS e como a origem atende o domínio. Use valores fictícios em exemplos de configuração.

Entregue configuração ou plano local, janela de mudança, observação de sucesso e reversão. Preserve o estado de Terraform e separe ambientes por destino. Só descreva recursos remotos como provisionados quando houver evidência do provedor. Se o objetivo for orçamento, informe hipóteses de tráfego e unidade dos custos em vez de inventar preços.

## Implantar o backend na VPS Hostinger

Para um pedido de deploy, identifique o repositório, a VPS, o ambiente e a revisão autorizados. Confira o vínculo de recursos existentes com o estado do Terraform. Se a VPS precisar passar à gestão do projeto, prepare a importação e confira o plano antes de aplicar. Configure estado remoto protegido com bloqueio e identidades de máquina por ambiente. Mantenha os valores de segredos fora do Git e restrinja também o acesso ao estado e aos planos.

Separe mudanças de infraestrutura das versões de aplicação. Quando ambas mudarem, o [pipeline do GitHub Actions](../preparar-pipeline-github/SKILL.md) valida e aplica primeiro o plano salvo para o ambiente autorizado. Examine substituições, remoções e impacto em dados contra o escopo antes da aplicação. Mudanças exclusivas de imagem ou Compose seguem diretamente para a [entrega do projeto Compose](../preparar-container/SKILL.md). Em pedido de execução com acesso ao destino, acompanhe o workflow existente até a [conferência da versão em produção](../checar-deploy-producao/SKILL.md). Em pedido de planejamento, entregue os arquivos e os passos de verificação.

Para administrar o ambiente existente por código, siga [reconciliar infraestrutura Terraform](../reconciliar-infra-terraform/SKILL.md). Valide o resultado com o [check-up de infraestrutura](../checkup-infra/SKILL.md).

Ao dimensionar por topologia, o perfil de uma VPS mantém a homologação desligada entre janelas. Com beta ativo, reserve até 1 vCPU e 2 GiB para todo o grupo e confira a folga de produção. No [perfil de duas VPS](../instalar-stack-2-vps/SKILL.md), dimensione cada nó para beta e produção simultaneamente, inclusive após a promoção da reserva.

Para uma instalação nova ou adoção de uma máquina existente, comece pelo [template de uma VPS](../instalar-stack-1-vps/SKILL.md). Identifique dono do DNS, dono do estado Terraform, redes e consumidores ativos antes do primeiro plano. Meça separadamente o tempo até o primeiro login, a primeira release e a restauração comprovada.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
