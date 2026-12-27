---
name: implementar-login-unico
description: "Integre aplicações independentes via OpenID Connect com salto autenticado e sessão própria por produto."
---

# Implementar login único entre subdomínios

1. Mapeie o provedor de identidade já existente, cliente e callback exato de cada produto e ambiente. Confirme emissor, audiência, conta ativa, permissões e URL de retorno permitida. Reutilize o contrato atual antes de criar outro login. Separe login de consentimento para APIs externas.
2. No destino sem sessão, inicie Authorization Code com PKCE S256 por biblioteca mantida. Gere state e nonce únicos vinculados à sessão e ao destino permitido. A sessão vigente no provedor pode dispensar nova senha. Respeite reautenticação e MFA exigidos. Limite tentativas para evitar ciclos.
3. No callback valide state e uso único, troque o código no servidor com o verificador e valide assinatura, emissor, audiência, expiração e nonce do ID token. Resolva a identidade por emissor e sujeito. Confirme no servidor vínculo à conta e permissão no produto. Rejeite retorno externo não autorizado. Nunca propague sessão ou tokens na URL.
4. Crie sessão local renovada, cookie __Host- com Secure, HttpOnly, Path=/, sem Domain e SameSite compatível com o fluxo. Proteja mutações contra CSRF. Defina efeito de sair do produto e de sair globalmente.
5. Teste login inicial, salto, deep link, troca de conta, expiração, recusa, callback repetido, retorno indevido, revogação e logout. Valide em hosts de teste autorizados. Simulação local não comprova SSO real.

[OIDC Core](https://openid.net/specs/openid-connect-core-1_0.html) · [RFC 9700](https://datatracker.ietf.org/doc/html/rfc9700)

**Use quando pedirem** “Faça o salto logado entre subdomínios”. Para a interface de perfil use criar-tela-account.
