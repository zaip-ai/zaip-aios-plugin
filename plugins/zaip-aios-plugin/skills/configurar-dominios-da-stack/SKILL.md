---
name: configurar-dominios-da-stack
description: "Escolha subdomínios, preserve DNS existente e separe Pages estático das rotas públicas na Hostinger."
---

# Configurar domínios da stack

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Para um registro isolado use configurar-dns-cloudflare. Separe por ambiente o host do provedor de identidade, Account, central de produtos e módulos. Liste hospedeiro, responsável, callback exato e origem permitida por produto. Não propague cookies para o domínio pai.

Leia o inventário atual de DNS, projetos Pages, callbacks e serviços do projeto. Receba o domínio, o IP de uma VPS já contratada e os nomes que devem ser preservados. Use o perfil `single` de [Instalar stack em uma VPS](../instalar-stack-1-vps/SKILL.md). O mapa padrão reserva admin e conserva Core, Redis e workers na rede privada.

Execute `python scripts/render.py infra.config.json` para mostrar o mapa. Para gerar apenas esta etapa, acrescente o caminho de uma pasta vazia. O [exemplo](assets/config.example.json) mostra a forma das opções. O gerador principal também chama a função `render(config)` e integra os arquivos em `edge/`. O plano local opera sobre o inventário informado. Confira seu conteúdo na conta de destino antes de aplicar.

O mapa preserva os nomes ocupados. Para adotar DNS, registre o ID com aprovação do proprietário e confira o plano do Terraform. A borda utiliza Cloudflare Pages e mantém as rotas públicas da API na VPS. A documentação estática reutiliza os assets de [Documentar API Swagger](../documentar-api-swagger/SKILL.md). O [roteiro operacional](assets/OPERACAO.md) cobre publicação, autenticação, bloqueio de preview, confirmação da origem e retorno. Registre os resultados por host e caminho. O comando local não cria recursos externos.

O hostname de homologação e a rota de filas `/beta/` permanecem cadastrados entre janelas. Em uma VPS, a origem de backend beta só responde quando a janela está aberta; um frontend estático no Pages pode continuar a carregar. Preserve o destino próprio do beta durante a pausa. Em duas VPS, direcione as duas origens ao nó ativo pelos procedimentos de promoção.

Por padrão o painel permanece privado. Somente em instalação existente com exceção aprovada, o papel `bull_board` usa `filas.<domínio>` e protege o host inteiro com Cloudflare Access. Os operadores entram no painel do ambiente por `/beta/` ou `/prod/`. Para adotar outro nome, guardar um registro existente ou desabilitar a publicação, siga o exemplo de Bull Board no [roteiro operacional](assets/OPERACAO.md#painel-de-filas).

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
