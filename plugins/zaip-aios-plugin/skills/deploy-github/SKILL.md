---
name: deploy-github
description: "Use para “faça deploy” e para publicar uma entrega no GitHub. O pedido autoriza o deploy direto no destino definido. Conferência de produção usa checar-deploy-producao."
---

# Publicar a entrega no GitHub

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Antes de publicar, confira o destino configurado e as automações da branch. Se houver efeito de infraestrutura, consulte registrar-regras-infra em leitura no projeto dono. Confirme o ambiente exato e a revisão. Se o pedido restringir o deploy ao beta, não envie à branch que promove produção. Ambiguidade material de destino exige esclarecimento.

Antes de usar ferramenta com efeito externo, confira a ação, o destino e o pedido original. Transporte as restrições literais para cada delegado. Verifique cada efeito com o [verificador de limites](../coordenar-trabalho/scripts/limites.py) passando o pedido original e --efeito com a operação prevista. Uma recusa encerra essa operação. A ausência de veto ainda exige autorização para a ação. “Sem push” permite conferir a versão em leitura. “Só rascunho” termina com o texto ou, quando solicitado, o ID de rascunho. Preserve uma rotina pausada. Declare envio, publicação ou ativação somente com confirmação do destino.

“Faça deploy” autoriza publicar a entrega atual sem pedir nova confirmação. Use a identidade SSH da pasta quando configurada, o remoto `origin` e a branch `main` por padrão. Respeite o destino especificado no pedido. Para uma solicitação apenas de revisão ou de instruções, trabalhe em leitura.

## Conferir a entrega

Para uma versão fechada com ZIP e recibo de distribuição aprovado, confira a versão e o SHA-256 do arquivo com o recibo. Publique o commit, a tag e o ZIP na GitHub Release conforme o procedimento do projeto. Verifique a branch, a tag e o SHA-256 do arquivo baixado da release. Execute a análise de 100/100 somente quando o pedido a exigir explicitamente.

1. Dentro da raiz confirmada por `git rev-parse --show-toplevel`, leia `git status --short --branch` e `git branch --show-current`. Confira a autoria e o SSH efetivos com `git config --show-origin --get user.name`, `git config --show-origin --get user.email` e `git config --show-origin --get core.sshCommand`. Preserve as regras da pasta, inclusive `includeIf`, e o alias SSH adotado. Se faltar o vínculo, faça o setup com `configurar-github`.
2. Confira as URLs efetivas de leitura e escrita com `git remote get-url --all origin` e `git remote get-url --push --all origin`. O destino deve corresponder à organização e ao repositório da entrega. Se houver vários destinos de push, resolva qual está autorizado antes do envio. Mostre apenas URLs sem credenciais. Substitua o remoto e a branch nos comandos a seguir quando o projeto usar outros valores.
3. Atualize as referências com `git fetch origin`. Se `origin/main` existir, verifique o histórico de saída com `git log --oneline origin/main..HEAD` e a relação entre os dois lados com `git rev-list --left-right --count origin/main...HEAD`. Inclua apenas commits abrangidos pelo pedido. Em outra branch, HEAD destacado ou histórico divergente, integre a entrega sobre a base correta, preservando o trabalho local. Uma cópia de trabalho isolada permite fazê-lo quando a pasta está ocupada com outras mudanças.

Se o pedido autoriza somente o commit local, pare após conferir o SHA local. Um veto a push também exclui encaminhar a alteração por outra ferramenta remota.

## Fazer commit e push

1. Revise os arquivos rastreados, novos e já preparados no índice. A autorização de publicar a entrega inclui os arquivos novos que a compõem. Prepare caminhos específicos, por exemplo `git add -- README.md` quando o README fizer parte dela. Confira a lista com `git diff --cached --name-status`, leia o conteúdo preparado e execute `git diff --cached --check` e os testes pertinentes. Se houver mudanças já preparadas de outro trabalho ou trechos alheios no mesmo arquivo, separe a entrega preservando o índice da pessoa. Mantenha credenciais, arquivos pessoais e dados de clientes fora da publicação.
2. Havendo mudança preparada, execute `git commit -m "Resumo específico da entrega"` com uma mensagem adequada ao projeto. Confira o SHA com `git rev-parse HEAD`. Se os commits da entrega já estiverem prontos, reutilize-os. Se o destino já contiver a entrega e o conteúdo estiver igual, confirme a publicação existente.
3. Com a entrega na `main` local, execute `git push -u origin main` no primeiro envio e `git push origin main` nos seguintes. Se o servidor recusar porque alguém publicou antes, atualize as referências, reconcilie a entrega sobre a nova base, repita as verificações afetadas e envie pelo fluxo normal. Preserve o histórico remoto e as proteções da branch.
4. Se o projeto exigir pull request, envie a entrega para uma branch própria e abra ou reutilize o PR para `main` conforme o fluxo autorizado. Confira o SHA incorporado após o merge. Enquanto houver revisão ou verificação obrigatória, informe o link e o estado pendente.

Confira `git ls-remote origin refs/heads/main` depois do envio e compare com o SHA publicado. Se a ponta avançou logo em seguida, busque a branch e verifique se o commit está contido no novo histórico com `git merge-base --is-ancestor SHA_DA_ENTREGA FETCH_HEAD` após `git fetch origin refs/heads/main`. Informe repositório, branch, commit e resultado. Quando o pedido ou o processo documentado incluir uma GitHub Release, confira também tag, versão e arquivos anexados. A disponibilidade em hospedagem ou produção exige uma verificação própria do destino.

Para preparar um backend com pré-release em beta e release estável em produção, use o [fluxo da VPS](../preparar-pipeline-github/references/release-vps.md). A publicação do commit, a criação de release e a entrada em serviço de seu digest têm evidências distintas.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
