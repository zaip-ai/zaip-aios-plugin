---
name: publicar-cloudflare-pages
description: "Valide e publique somente frontend estático no Cloudflare Pages, mantendo o plano Free."
---

# Publicar frontend no Cloudflare Pages

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

1. Localize conta, projeto existente e ambiente por ID. Confira integração Git ou upload direto, branch de produção, raiz do frontend, build, pasta de saída e variáveis públicas. Preserve o método existente. Evite um segundo projeto ou disparo se a integração já publicou a revisão.
2. Para manter Free, confira plano e consumo atuais, limites de builds, tamanho e quantidade de arquivos. Inspecione o projeto e a saída do build. Bloqueie functions/, _worker.js, SSR e configuração de execução remota. Extraia as rotas dinâmicas para a Hostinger antes de publicar. Evite ativar serviços, upgrades ou excedentes pagos. Com uso incerto, limite-se à validação local e descreva a lacuna.
3. Reproduza o build com lockfile e runtime do projeto. Valide raiz, links profundos da SPA, recursos, 404, cabeçalhos e ausência de segredos. Diferencie frontend estático carregado de API indisponível. Valide preview protegido só quando autorizado. Não promova preview por inferência.
4. Publique apenas no alvo autorizado. Registre commit, identificador e URL da implantação anterior e nova. Para domínio próprio associe o host ao projeto em Pages antes do apontamento e confira DNS e TLS. Verifique a revisão servida por manifesto ou asset e a navegação no host final. HTTP 200 sozinho é insuficiente. Em regressão proponha restaurar a implantação anterior confirmada.

[Limites](https://developers.cloudflare.com/pages/platform/limits/) · [Domínios](https://developers.cloudflare.com/pages/configuration/custom-domains/)

**Use quando pedirem** “Publique o frontend no Cloudflare Pages Free”. Para alterar apenas o DNS use configurar-dns-cloudflare.
