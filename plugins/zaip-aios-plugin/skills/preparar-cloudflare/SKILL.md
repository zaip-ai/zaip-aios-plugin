---
name: preparar-cloudflare
description: "Desenhe ou revise Workers, Pages, rotas, DNS e políticas de acesso usando arquivos e topologia fornecidos pelo projeto."
---

# Preparar configuração Cloudflare

Para frontend use publicar-cloudflare-pages, para registro pontual configurar-dns-cloudflare e para código publicar-worker-cloudflare. Inspeção de rota usa conferir-rota-worker-cloudflare. Prefira Free. Confira cotas por produto e rejeite mudança de plano ou custo sem autorização específica.

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/architecture/`, `.agents/context/operations/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Arquitetura de software](./references/zaip/arquitetura.md), [Operações e passagem de trabalho](./references/zaip/operacoes.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Localize a entrada da aplicação, comando de build, ambiente, bindings e domínio pretendidos. Confira quais recursos servem conteúdo público e quais exigem identidade. Para proteção de acesso, defina quem pode alcançar a origem e como validar decisões permitidas e negadas em uma configuração de teste. Não inclua valores de credenciais na entrega.

Com os arquivos locais, produza a alteração mínima ou um mapa de configuração por ambiente. Para integração com GitHub, confira origem do artefato e diferenças entre preview e produção. Indique que prova confirmaria resolução de DNS, roteamento correto e acesso no destino. Um plano ou build local não estabelece que o domínio já serve a nova versão.

Para publicar site na raiz, mapear app e beta em Pages e servir Swagger em caminhos do hostname da API, use o [mapa de domínios](../configurar-dominios-da-stack/SKILL.md). Confira também a política de previews e o acesso direto à origem.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
