---
name: planejar-infraestrutura
description: "Planeje a infraestrutura ou coordene o deploy de backend na VPS Hostinger via Terraform, Docker Compose e GitHub Actions. Revise DNS, recursos de nuvem, plano de mudança e reversão."
---

# Planejar infraestrutura e hospedagem

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Antes de propor uma stack, procure o recurso já existente pelo dono, ID e ambiente. Reutilize a topologia que atende. Separe frontend estático, serviço, borda e dados. Compare somente o custo incremental, as cotas e a reversão. Um pedido Free exclui upgrades e novos custos mesmo em outra conta.

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/architecture/`, `.agents/context/operations/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Arquitetura de software](./references/zaip/arquitetura.md), [Operações e passagem de trabalho](./references/zaip/operacoes.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Desenhe origem, domínio, ambiente, persistência, dependências e recurso realmente alterado. Em um plano fornecido, diferencie criação, mudança no lugar e substituição. Para Hostinger com DNS da Cloudflare, identifique quem hospeda a aplicação, quem responde pelo DNS e como a origem atende o domínio. Use valores fictícios em exemplos de configuração.

Entregue configuração ou plano local, janela de mudança, observação de sucesso e reversão. Preserve o estado de Terraform e separe ambientes por destino. Só descreva recursos remotos como provisionados quando houver evidência do provedor. Se o objetivo for orçamento, informe hipóteses de tráfego e unidade dos custos em vez de inventar preços.

## Implantar o backend na VPS Hostinger

Se a VPS já atende outras aplicações, [integre o produto à infraestrutura compartilhada](../integrar-aplicacao-infra-compartilhada/SKILL.md). Meça picos simultâneos de CPU, memória, disco, conexões de banco e filas. Reserve folga para a versão temporária e o beta durante a troca. Compare pressão observada e limites por serviço antes de sugerir outra VPS. Identifique quais componentes permanecem em provedores externos.

Para um pedido de deploy, identifique o repositório, a VPS, o ambiente e a revisão autorizados. Confira o vínculo de recursos existentes com o estado do Terraform. Se a VPS precisar passar à gestão do projeto, prepare a importação e confira o plano antes de aplicar. Configure estado remoto protegido com bloqueio e identidades de máquina por ambiente. Mantenha os valores de segredos fora do Git e restrinja também o acesso ao estado e aos planos.

Separe mudanças de infraestrutura das versões de aplicação. Quando ambas mudarem, o [pipeline do GitHub Actions](../preparar-pipeline-github/SKILL.md) valida e aplica primeiro o plano salvo para o ambiente autorizado. Examine substituições, remoções e impacto em dados contra o escopo antes da aplicação. Mudanças exclusivas de imagem ou Compose seguem diretamente para a [entrega do projeto Compose](../preparar-container/SKILL.md). Em pedido de execução com acesso ao destino, acompanhe o workflow existente até a [conferência da versão em produção](../checar-deploy-producao/SKILL.md). Em pedido de planejamento, entregue os arquivos e os passos de verificação.

Para administrar o ambiente existente por código, siga [reconciliar infraestrutura Terraform](../reconciliar-infra-terraform/SKILL.md). Valide o resultado com o [check-up de infraestrutura](../checkup-infra/SKILL.md).

Ao dimensionar por topologia, o perfil de uma VPS mantém a homologação desligada entre janelas. Com beta ativo, reserve até 1 vCPU e 2 GiB para todo o grupo e confira a folga de produção. No [perfil de duas VPS](../instalar-stack-2-vps/SKILL.md), dimensione cada nó para beta e produção simultaneamente, inclusive após a promoção da reserva.

Para uma instalação nova ou adoção de uma máquina existente, comece pelo [template de uma VPS](../instalar-stack-1-vps/SKILL.md). Identifique dono do DNS, dono do estado Terraform, redes e consumidores ativos antes do primeiro plano. Meça separadamente o tempo até o primeiro login, a primeira release e a restauração comprovada.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
