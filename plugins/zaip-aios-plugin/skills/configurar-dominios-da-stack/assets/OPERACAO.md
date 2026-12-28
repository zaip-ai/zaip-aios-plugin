# Publicar a borda de uma VPS

Preserve hosts ocupados em edge.occupied_hosts e importe DNS somente por ID autorizado em edge.accepted_imports. Preserve os callbacks. Antes de atualizar uma instalação, compare o estado e o plano. Se o plano remover Workers, Access, túneis ou proteções existentes, suspenda a aplicação. Migre o tráfego em separado com teste e retorno.

Copie terraform.tfvars.json.example para terraform.tfvars.json. Confira account_id, zone_id e origin_ip da Hostinger. Por padrão os hosts de operador, inclusive beta e filas, ficam reservados sem publicação. Use acesso privado autenticado. Somente para preservar proteções existentes aprovadas, edge.legacy_access ou um edge.tunnel_id explícito selecionam a configuração compatível e exigem operadores autorizados.

```sh
terraform init
terraform validate
terraform plan -out=reviewed.tfplan
terraform show reviewed.tfplan
terraform apply reviewed.tfplan
terraform plan -detailed-exitcode
```

Pages recebe somente arquivos públicos do build estático. Confira domínio, DNS, TLS, previews e as URLs do ambiente. Proteja dados, callbacks e sessões na origem Hostinger. Se o próprio HTML for restrito, use hospedagem autenticada na VPS. Não use um Worker para proteger previews.

Em docs-site/, substitua o contrato de exemplo e publique o Swagger estático no Pages. No servidor da Hostinger monte handle de hostinger/docs.mjs apenas em /doc, /docs, /docs/* e /openapi.json. Forneça API_HOST e DOCS_HOST (saída docs_pages_host) por configuração confiável, sem esquema. Preserve /v1/* e valide métodos, redirecionamentos e isolamento de cookies. Não use cache compartilhado em respostas privadas.

Para retorno, restaure o artefato estático e a revisão do backend anterior. Confira o plano antes de qualquer mudança de DNS.

## Compatibilidade com instalações existentes autorizadas

No modo de túnel, informe o UUID remoto dedicado em `edge.tunnel_id`. O DNS aponta para o hostname do Tunnel e cada host autorizado recebe uma rota para `http://traefik:8081`. A última regra retorna 404. O token do conector é um arquivo privado lido pelo container. Confira que o túnel é exclusivo desta stack: sua configuração é única e este recurso passará a gerenciar todas as regras.

Para publicar apenas Swagger em uma API existente use `edge.docs_only: true` e o ID do registro DNS em `edge.docs_record_id`. O Terraform lê o DNS atual, exige proxy ativo e configura apenas o projeto Pages e a saída docs_pages_host. A montagem das rotas cabe à API na Hostinger. Use `edge.enabled_roles` para selecionar os hosts a gerir em uma adoção parcial. Antes de enviar a primeira release do frontend, monte o exemplo Auth em `supabase/browser/`.

O workflow gerado em `docs-site/.github/workflows/pages.yml` roda no repositório de documentação ao atualizar main. Configure a variável de repositório `CLOUDFLARE_ACCOUNT_ID` e o segredo de ambiente `CLOUDFLARE_PAGES_TOKEN` com permissão de publicação no projeto Pages previsto.

## Painel de filas

A entrada para o Bull Board é `https://filas.<domínio>/beta/` ou `https://filas.<domínio>/prod/`. O mapa publica o papel `bull_board` quando `features.queues` e `features.bull_board` estão habilitados. Ambos começam habilitados. Uma opção com valor `false`, um `edge.enabled_roles` que omita o painel ou `edge.docs_only: true` deixa o painel fora do plano de publicação.

A aplicação Access cobre o hostname inteiro. A única política gerada permite operadores cujos endereços constam em `operator_emails`. O plano exige a lista quando há um host restrito e cria o Access antes do DNS ou da configuração do Tunnel. O controle abrange página inicial, interface, recursos estáticos, API e operações sobre filas. Revise aplicações Access e regras específicas de caminho já existentes nesse host antes de aprovar a adoção, pois uma regra mais específica pode prevalecer. [Políticas por caminho na Cloudflare](https://developers.cloudflare.com/cloudflare-one/access-controls/policies/app-paths/).

Para preservar uma instalação em `filas.example.com` e criar outra sob `jobs.example.com`, mantenha o registro antigo no inventário e configure `"edge": {"occupied_hosts": {"filas.example.com": "painel atual"}, "hosts": {"bull_board": "jobs.example.com"}}`. Se o objetivo for assumir o mesmo registro, preserve o hostname original e informe o seu ID real em `edge.accepted_imports`. Confira o `imports.tf`, a associação do Access e o plano antes de qualquer apply. Se o DNS já for gerenciado por outro estado Terraform, faça a transferência coordenada da titularidade. Ao desligar um papel já publicado, revise o plano de retirada e preserve o bloqueio de acesso enquanto existir uma rota ativa.

No modo direto, o DNS A/AAAA deve ficar com proxy ativo. Configure TLS Full (strict), valide o certificado da origem e permita tráfego de entrada na VPS apenas pela origem de confiança. O template conserva o entrypoint direto do Traefik em loopback até o operador configurar seu ingresso seguro. No modo Tunnel, o CNAME aponta para o túnel dedicado, que encaminha o hostname gerenciado ao entrypoint interno do Traefik. O painel exige também a credencial de operador do ambiente na origem. Aplique o mesmo controle a todo ingresso adicional. Caso valide a asserção do Access na origem, obtenha a audiência com `terraform output -raw bull_board_access_aud`. [Validação do token Access](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/validating-json/).

Na homologação, verifique que uma sessão sem Access e uma identidade fora da lista são barradas antes de obter o HTML, um arquivo estático ou uma resposta da API do painel. Repita com um operador permitido e a credencial correta do respectivo ambiente. Confira o host original, caso tenha sido reservado, e as filas de beta e produção separadamente.
