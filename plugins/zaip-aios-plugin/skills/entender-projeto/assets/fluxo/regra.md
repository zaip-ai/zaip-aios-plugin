# ZAIP-AIOS

Só execute ou grave com autorização. Padrão local. Use `python -B .agents/tools/zaip.py`.

- Sem ID, use `trilha --triagem "pedido"`. Confira ação, objeto, titular e skill completa. Esclareça dúvidas antes de agir. Executive usa Dave. Delegação exige `guia rotas`, `coordenar-trabalho`, `confianca`, delegate, Fast e calibração. Reutilize guia atual da mesma entrega (`guia continuidade`).
- Antes de usar qualquer skill, inclusive direta, confira `consulta` em `buscar --ler` ou `trilha --ler`. Leia regras gerais e aplicáveis. Some áreas com `--area`. Knowledge só para fatos necessários (`--assunto`). Lacuna, conflito ou pendência suspende a parte afetada (`guia recorte`). Memórias só por ID ou histórico solicitados, retomada autorizada ou dependência direta.
- Trabalho persistente exige `task_queue regras ID` e segue `.agents/requirements/zaip-queue.md`. WhatsApp não oficial exige `guia whatsapp`, aviso e pausa até nova mensagem. Originais exigem `guia drive` e `curadoria original`. Decisões usam `guia consulta`. Regras exigem confirmação humana (`guia policies`). Brain usa `guia brain` pelo cabeçalho literal. Decisão de produto exige `manter-catalogo-produtos`.
- Infra. Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.
