# Publicar a borda de uma VPS

O mapa identifica cada host, origem, acesso e decisão de gestão. Preencha `edge.occupied_hosts` com os nomes já utilizados e o motivo antes de aplicar. O gerador deixa esses hosts com o responsável atual. Para adotar um registro DNS específico, dê seu ID em `edge.accepted_imports` e confira os atributos no plano de importação. Webhooks ocupados continuam com seus callbacks. Projetos Pages, domínios, Workers e políticas já existentes também precisam ser importados pelo ID real antes de qualquer mudança. O status administrativo do Kuma está restrito por inteiro nesta topologia.

Copie `terraform.tfvars.json.example` como `terraform.tfvars.json`. Preencha `account_id`, `zone_id`, `origin_ip` e `operator_emails`. Configure o IdP ou OTP do Cloudflare Access e forneça o token com escopo ao processo Terraform pela variável de ambiente `CLOUDFLARE_API_TOKEN`. Use um backend de estado controlado. Reserve uma cópia do estado e dos DNS anteriores antes de aplicar.

```sh
terraform init
terraform validate
terraform plan -out=reviewed.tfplan
terraform show reviewed.tfplan
terraform apply reviewed.tfplan
terraform plan -detailed-exitcode
```

O projeto Pages precisa existir e ter o hostname associado antes do DNS. O grafo cria a associação e o Access antes dos registros. Publique o build correto em cada projeto; copie o respectivo `pages/<papel>/_worker.js` para a raiz da distribuição a cada deploy. Ele recusa o domínio direto pages.dev e seus previews antes de servir arquivos. Em um projeto com Worker Pages próprio, integre a condição de hostname no Worker existente. Teste um usuário permitido e um recusado no beta. Grafana, Kuma e Infisical ainda exigem autenticação e autorização na origem. Restrinja a origem ao proxy Cloudflare, use TLS Full (strict), proteja o acesso ao IP da VPS e só aplique DNS de uma aplicação pronta. O nome admin segue reservado.

No repositório de documentação, use o conteúdo de `docs-site/`, substitua o contrato de exemplo pelo contrato público e execute `npm ci --ignore-scripts && npm run build`. Configure o pipeline GitHub para publicar somente `dist/` no projeto Pages designado por `docs_project`. A origem Pages de documentação serve exclusivamente arquivos públicos. O Worker atende GET e HEAD nos caminhos de documentação. A chamada `/v1/example` permanece no backend da VPS. Confira que `/docs/` abre a interface, carrega CSS, JavaScript e `/openapi.json` na mesma origem e que o contrato corresponde ao handler implantado.

Para retorno, restaure o artefato Pages/Worker anterior e reaplique os registros e rotas documentados no plano inverso. Confirme DNS, HTTPS, origem, redirects e os callbacks pré-existentes. Um segundo plano com configuração e inventário idênticos deve resultar em código 0.

No modo de túnel, informe o UUID remoto dedicado em `edge.tunnel_id`. O DNS aponta para o hostname do Tunnel e cada host autorizado recebe uma rota para `http://traefik:8081`. A última regra retorna 404. O token do conector é um arquivo privado lido pelo container. Confira que o túnel é exclusivo desta stack: sua configuração é única e este recurso passará a gerenciar todas as regras.

Para publicar apenas Swagger em uma API existente use `edge.docs_only: true` e o ID do registro DNS em `edge.docs_record_id`. O Terraform lê o DNS atual, exige proxy ativo e configura apenas o projeto Pages e as rotas de documentação. Use `edge.enabled_roles` para selecionar os hosts a gerir em uma adoção parcial. Antes de enviar a primeira release do frontend, monte o exemplo Auth em `supabase/browser/`.

O workflow gerado em `docs-site/.github/workflows/pages.yml` roda no repositório de documentação ao atualizar main. Configure a variável de repositório `CLOUDFLARE_ACCOUNT_ID` e o segredo de ambiente `CLOUDFLARE_PAGES_TOKEN` com permissão de publicação no projeto Pages previsto.

## Painel de filas

A entrada para o Bull Board é `https://filas.<domínio>/beta/` ou `https://filas.<domínio>/prod/`. O mapa publica o papel `bull_board` quando `features.queues` e `features.bull_board` estão habilitados. Ambos começam habilitados. Uma opção com valor `false`, um `edge.enabled_roles` que omita o painel ou `edge.docs_only: true` deixa o painel fora do plano de publicação.

A aplicação Access cobre o hostname inteiro. A única política gerada permite operadores cujos endereços constam em `operator_emails`. O plano exige a lista quando há um host restrito e cria o Access antes do DNS ou da configuração do Tunnel. O controle abrange página inicial, interface, recursos estáticos, API e operações sobre filas. Revise aplicações Access e regras específicas de caminho já existentes nesse host antes de aprovar a adoção, pois uma regra mais específica pode prevalecer. [Políticas por caminho na Cloudflare](https://developers.cloudflare.com/cloudflare-one/access-controls/policies/app-paths/).

Para preservar uma instalação em `filas.example.com` e criar outra sob `jobs.example.com`, mantenha o registro antigo no inventário e configure `"edge": {"occupied_hosts": {"filas.example.com": "painel atual"}, "hosts": {"bull_board": "jobs.example.com"}}`. Se o objetivo for assumir o mesmo registro, preserve o hostname original e informe o seu ID real em `edge.accepted_imports`. Confira o `imports.tf`, a associação do Access e o plano antes de qualquer apply. Se o DNS já for gerenciado por outro estado Terraform, faça a transferência coordenada da titularidade. Ao desligar um papel já publicado, revise o plano de retirada e preserve o bloqueio de acesso enquanto existir uma rota ativa.

No modo direto, o DNS A/AAAA deve ficar com proxy ativo. Configure TLS Full (strict), valide o certificado da origem e permita tráfego de entrada na VPS apenas pela origem de confiança. O template conserva o entrypoint direto do Traefik em loopback até o operador configurar seu ingresso seguro. No modo Tunnel, o CNAME aponta para o túnel dedicado, que encaminha o hostname gerenciado ao entrypoint interno do Traefik. O painel exige também a credencial de operador do ambiente na origem. Aplique o mesmo controle a todo ingresso adicional. Caso valide a asserção do Access na origem, obtenha a audiência com `terraform output -raw bull_board_access_aud`. [Validação do token Access](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/validating-json/).

Na homologação, verifique que uma sessão sem Access e uma identidade fora da lista são barradas antes de obter o HTML, um arquivo estático ou uma resposta da API do painel. Repita com um operador permitido e a credencial correta do respectivo ambiente. Confira o host original, caso tenha sido reservado, e as filas de beta e produção separadamente.
