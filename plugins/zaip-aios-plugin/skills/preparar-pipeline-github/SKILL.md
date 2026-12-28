---
name: preparar-pipeline-github
description: "Revise ou escreva a configuração local de uma entrega por GitHub e GitHub Actions incluindo testes, artefato, ambiente e recuperação."
---

# Preparar entrega com GitHub Actions

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Confira regras de infraestrutura antes do deploy na raiz responsável. Separe secrets, permissões, origem e aprovação por ambiente com separar-ambientes-infra. Registre a revisão efetiva e o resultado da validação por destino.

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/development/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Identifique origem, repositório pretendido, branch e gatilho a partir da configuração fornecida. Confira a identidade esperada por projeto sem copiar credenciais ou chaves. Distinga a identidade de leitura da credencial necessária à publicação. Projete permissões mínimas por trabalho e isole credenciais de publicação de contribuições não confiáveis.

Entregue o fluxo local com build, testes, artefato imutável e destino identificado. Mostre como a etapa de entrega consome os mesmos bytes que passaram pela validação. Considere execuções simultâneas e como recuperar a versão anterior. Diferencie arquivo revisado, teste local, execução remota e publicação. Uma solicitação de preparo deixa o fluxo em rascunho no projeto.

Para o backend na Hostinger, classifique o diff entre infraestrutura e aplicação, incluindo módulos e configurações compartilhadas. Mudança de infraestrutura executa validação e plano Terraform. Proteja o plano salvo, associe-o ao commit e ambiente e aplique o mesmo plano no job de entrega autorizado. Serialize aplicações por estado. Se o plano perder validade, gere e confira outro. Uma falha nessa etapa interrompe a entrega que depende dela.

No job de aplicação, valide o Compose e entregue o digest testado ao projeto e ambiente identificados. Serialize deploys do mesmo projeto. Para mudanças apenas na aplicação, esse job deve executar mesmo quando o job de Terraform for dispensado. Para pedidos de deploy já autorizados, use a conexão de execução disponível, acompanhe o run e a [checagem no destino](../checar-deploy-producao/SKILL.md). Em falha, preserve o diagnóstico e confira a compatibilidade de dados antes de restaurar o digest e a configuração anteriores. Registre run, commit, digest, destino e resultado observado.

Para GHCR, uma VPS e frontends em Pages, use o [workflow, receptor e roteiro de rollback](./references/release-vps.md). Os dois ambientes de GitHub têm chaves e configurações de destino independentes.

Quando o produto e a infraestrutura têm origens distintas, use o [contrato de integração](../integrar-aplicacao-infra-compartilhada/SKILL.md). Vincule o commit do produto à revisão efetiva da configuração e ao hash recebido. Confira a compatibilidade antes da promoção. Se o proxy ou o receptor forem compartilhados, serialize a alteração no próprio destino entre repositórios. Uma trava local de workflow cobre apenas seu repositório. Exercite rejeição em beta, drenagem do worker, troca de rota e recuperação sem republicar os demais produtos.

Para um produto com frontend e backend juntos, derive a matriz de testes dos caminhos alterados e dos consumidores transitivos. Mudanças em `modules`, `packages`, contratos e configuração comum devem acionar todos os builds afetados. Na dúvida, rode a matriz completa. Inclua a [auditoria de fronteiras](../auditar-arquitetura-projeto/SKILL.md), tipos, testes por módulo e jornadas em `tests/e2e`. Confira em uma alteração de contrato se o filtro de caminhos alcança o frontend e a API. Mantenha os destinos de implantação independentes.

Faça a promoção depender de todas as verificações obrigatórias da mudança no mesmo commit e do digest do artefato testado. Bloqueie o avanço em caso de falha, cancelamento, resultado ausente ou teste obrigatório ignorado. Só dispense etapas opcionais quando o filtro justificar que estão fora do escopo. Confira se as regras de proteção da branch e do ambiente exigem os resultados esperados. Se não houver acesso às regras remotas, deixe a aplicação da proteção pendente.

Ensaie em projeto fictício uma falha de teste e confirme que a publicação não inicia. Depois confira o caminho de sucesso até a etapa autorizada. Separe homologação de produção e preserve as aprovações exigidas. Quando a mudança atingir dados persistidos, [valide a migração](../validar-migracao-banco/SKILL.md) e [planeje a reversão](../planejar-reversao-release/SKILL.md) antes de promover.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
