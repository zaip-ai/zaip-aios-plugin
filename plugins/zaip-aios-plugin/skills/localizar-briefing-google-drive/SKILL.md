---
name: localizar-briefing-google-drive
description: "Encontre o briefing pertinente no Google Drive, verifique o conteúdo da versão escolhida e extraia requisitos com referência ao original."
---

# Localizar e conferir um briefing no Google Drive

**Exemplo de pedido** — “Ache o briefing vigente da campanha de lançamento e resuma os entregáveis.”

Use o plugin **Google Drive** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Use `search` no Google Drive com nome do projeto, cliente ou tipo de material. Aproveite a pasta indicada e percorra `next_page_token` quando necessário. Compare candidatos por pasta, título e data de modificação.
2. Leia o conteúdo do candidato com `get_document_text` para Docs ou `fetch` para outro formato suportado. Se houver cópias concorrentes, procure número da versão, aprovação e escopo no próprio documento. A edição mais recente pode ser um rascunho.
3. Entregue o link canônico retornado, o motivo da escolha, objetivo, entregáveis, prazos e pendências com seção ou página quando disponível. Em caso de conflito entre fontes, apresente a diferença. A leitura mantém as permissões de compartilhamento vigentes.

**Se faltar acesso** — Peça o arquivo, link com acesso ou trecho aprovado. Identifique se o resumo cobre uma cópia fornecida e se a vigência pôde ser confirmada.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
