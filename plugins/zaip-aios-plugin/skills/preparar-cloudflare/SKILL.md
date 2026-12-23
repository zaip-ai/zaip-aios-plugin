---
name: preparar-cloudflare
description: "Desenhe ou revise Workers, Pages, rotas, DNS e políticas de acesso usando arquivos e topologia fornecidos pelo projeto."
---

# Preparar configuração Cloudflare

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/technology/architecture/`, `.agents/context/operations/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Arquitetura de software](./references/zaip/arquitetura.md), [Operações e passagem de trabalho](./references/zaip/operacoes.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Localize a entrada da aplicação, comando de build, ambiente, bindings e domínio pretendidos. Confira quais recursos servem conteúdo público e quais exigem identidade. Para proteção de acesso, defina quem pode alcançar a origem e como validar decisões permitidas e negadas em uma configuração de teste. Não inclua valores de credenciais na entrega.

Com os arquivos locais, produza a alteração mínima ou um mapa de configuração por ambiente. Para integração com GitHub, confira origem do artefato e diferenças entre preview e produção. Indique que prova confirmaria resolução de DNS, roteamento correto e acesso no destino. Um plano ou build local não estabelece que o domínio já serve a nova versão.

Para publicar site na raiz, mapear app e beta em Pages e servir Swagger em caminhos do hostname da API, use o [mapa de domínios](../configurar-dominios-da-stack/SKILL.md). Confira também a política de previews e o acesso direto à origem.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
