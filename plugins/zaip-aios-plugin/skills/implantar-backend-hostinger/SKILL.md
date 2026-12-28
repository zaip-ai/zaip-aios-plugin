---
name: implantar-backend-hostinger
description: "Implante ou migre APIs, workers, MCPs remotos, webhooks e agendadores na VPS Hostinger com reversão."
---

# Subir backend na Hostinger

Inventarie cada rota, dependência e ambiente. Separe serviços HTTP atrás do proxy da VPS dos consumidores privados. Preserve URLs, métodos, autorização, assinaturas e respostas dos webhooks, transporte MCP e idempotência. Desative o cache de conteúdo dinâmico. Teste em beta e prepare retorno antes da troca autorizada. Evite dois consumidores ou agendadores processando o mesmo evento.

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

1. Identifique serviço, repositório, revisão, ambiente e VPS ativa. Se a base faltar, siga preparar-vps-hostinger e o perfil de instalação escolhido. Para adoção siga integrar-aplicacao-infra-compartilhada. Descubra se o dono é Terraform, pipeline ou Compose. Use somente esse caminho.
2. Confirme runtime, imagem por digest, usuário, rede interna, porta, limites, healthcheck, dependências, segredos injetados, DNS e TLS. Separe API, worker e agendador. Confira fila, prefixo, janela de beta e exclusividade do escritor. Não ative efeitos externos por instalar o container.
3. Registre revisão anterior, reversão, disponibilidade e prova de recuperação. Teste build, prontidão, conexão e compatibilidade de migrações em ambiente isolado. Se o esquema novo impedir retorno, planeje transição compatível antes do deploy.
4. Após autorização do alvo, promova o mesmo artefato pelo fluxo existente. Confira dependências, API interna e URL pública com versão, autenticação e rota protegida. Libere consumidores e agendamentos separadamente quando autorizados. Confira job sintético, erros, latência e vizinhos.
5. Em regressão interrompa o avanço, contenha efeitos e reverta a revisão aprovada sem apagar volumes. Reconcilie mensagens e dados antes de retomar. Informe evidência separada de build, publicação e funcionamento.

**Use quando pedirem** “Suba a stack de backend na Hostinger”. Para um frontend estático use publicar-cloudflare-pages.
