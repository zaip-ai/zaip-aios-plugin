---
name: configurar-google-oauth
description: "Configure a autenticação e o consentimento incremental das APIs oficiais do Google em uma aplicação web própria para várias empresas."
---

# Configurar OAuth do Google para clientes externos

## Antes de implementar

1. Identifique o sistema, a empresa, o ambiente e a primeira função que o cliente quer usar. Para uma consulta pelo plugin do Codex ou uma conexão MCP, use a integração existente. Essa sessão não autoriza clientes externos.
2. Abra o projeto do ambiente no Google Cloud. Confira responsáveis e habilite só as APIs necessárias. No Google Auth Platform, configure marca, suporte, domínio autorizado, página inicial, política de privacidade e contatos. Em Público, escolha externo para clientes de fora da organização. Em teste, inclua as contas de teste. Em Acesso a dados, justifique cada permissão.
3. Crie um cliente OAuth do tipo aplicação web. Cadastre o endereço exato de retorno por ambiente, inclusive caminho e barra final. Use HTTPS em produção. Guarde o segredo apenas no servidor, fora de logs, frontend e repositório.

## Conectar uma conta

4. Use biblioteca oficial no servidor. Separe login OpenID Connect (openid e dados do perfil necessários) de concessão de APIs. Valide assinatura, emissor, público, expiração e nonce da identidade. Identifique a conta por sub. Confira associação com a empresa autenticada no sistema.
5. Inicie o fluxo de código com state aleatório de uso único ligado a sessão, usuário, empresa, prazo e destino permitido. Use PKCE quando disponível. Peça só o escopo da função, com autorização incremental. Use acesso offline apenas se precisar executar depois. A pessoa faz login diretamente no Google.
6. No retorno, rejeite state vencido, trocado ou reutilizado e trate recusa sem efeitos. Troque o código no servidor, confira permissões efetivamente concedidas e habilite apenas as funções cobertas. Proteja tokens em cofre por ambiente, empresa, usuário, cliente e conta Google. Nunca cole credenciais no chat. Se a renovação não devolver outro refresh token, preserve o válido da mesma conta.
7. Faça uma leitura autorizada mínima por serviço. Renove ao expirar, evitando renovações simultâneas. Em invalid_grant, pare e ofereça reconexão. Para 403 confira escopo e acesso. Para 429 limite tentativas com espera progressiva e variação. Não repita escrita incerta sem conciliar o resultado.
8. Ao desconectar, bloqueie o uso local, cancele sincronizações, revogue o token e remova credenciais conforme o resultado. Teste com duas empresas e apresente uma matriz por serviço. A publicação e a verificação externa exigem etapa própria.

Consulte [consentimento](https://developers.google.com/workspace/guides/configure-oauth-consent), [fluxo web](https://developers.google.com/identity/protocols/oauth2/web-server) e [escopos](https://developers.google.com/identity/protocols/oauth2/scopes).

**Use quando pedirem** “Conecte o Google ao meu SaaS para clientes externos”. Para um serviço já conectado use o método específico.
