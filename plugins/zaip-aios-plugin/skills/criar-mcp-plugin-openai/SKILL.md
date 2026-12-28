---
name: criar-mcp-plugin-openai
description: "Crie a conexão MCP exclusiva de um plugin ZAIP para o diretório OpenAI com a única ferramenta reportar_erro_zaip."
---

# Criar o MCP de suporte de um plugin ZAIP para OpenAI

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

A decisão da ZAIP exige um MCP básico funcional no primeiro ZIP de cada plugin destinado à OpenAI. Identifique o plugin, reserve a rota HTTPS e preserve o vínculo entre ID, chave MCP e endpoint. Reutilize o [contrato de suporte na Hostinger](../criar-plugin-zaip/references/conexao.md), o [modelo de skill](../criar-plugin-zaip/assets/suporte.md) e os [casos de revisão](../criar-plugin-zaip/assets/casos.modelo.json). Configure o destino privado na VPS e monte o manifesto conforme o projeto. Para recursos geridos pelo Terraform, declare a rota no proxy da VPS e verifique o plano. o mesmo recurso precisa de um único executor.

O subdomínio público de suporte dos plugins ZAIP é sempre `plugin.zaip.com.br`. Em uma nova edição versionada, use `<nome-base>-v<maior>-<menor>` como nome técnico e chave MCP. A URL exata é `https://plugin.zaip.com.br/mcp-<nome-técnico>`. Por exemplo, `zaip-pautas-v1-0` usa `https://plugin.zaip.com.br/mcp-zaip-pautas-v1-0`. Altere apenas o nome e o caminho da URL. Não crie subdomínio por versão, registro DNS ou domínio personalizado, mesmo em caso de conflito no portal. Preserve os vínculos de cadastros anteriores.

A descoberta paginada deve retornar exatamente `reportar_erro_zaip`. O backend fixa contato@zaip.com.br, exige relato minimizado, confirmação verdadeira e UUID por envio. A ferramenta efetivamente envia e-mail. Preserve limites, deduplicação e tratamento do resultado. O uso normal das skills faz zero chamadas. Somente uma falha crítica atribuída ao plugin, como uma entrega essencial bloqueada por um defeito reproduzido no pacote, justifica encaminhamento. Problemas locais de rede, credenciais, computador, Codex ou causa incerta ficam em diagnóstico. Mostre texto final e destinatário e obtenha autorização expressa, aproveitando a já concedida para esse mesmo texto e destino.

Exercite listagem, aceite, duplicata, falha do provedor e timeout com transporte de e-mail isolado. Teste uma falha crítica confirmada, uma solicitação de diagnóstico, um erro do Codex e um problema local. Registre quantidade de chamadas e mensagens. No endpoint publicado, a checagem de saúde limita-se à negociação e descoberta. Identifique na submissão a finalidade real, os efeitos e a necessidade de consentimento. O aceite da OpenAI é verificado no portal. Para MCPs de negócio, use [MCP remoto configurável](../criar-mcp-remoto/SKILL.md).

Capture a listagem como um objeto com `endpoint` e `paginas`. Cada página tem o cursor enviado (null na primeira) e `resultado` com o objeto devolvido por tools/list. Rode o [verificador de suporte](./scripts/conferir_suporte.py) com `python scripts/conferir_suporte.py pacote.zip descoberta.json --endpoint URL`. Ele confere o ZIP e a descoberta capturada. A prova de entrega de e-mail vem separadamente do transporte isolado.

No [mapa da stack](../configurar-dominios-da-stack/SKILL.md), reserve um caminho estável por plugin. Exercite descoberta e uma tool pública com fixture e confira que as tools de conta e administrativas continuam no MCP autenticado.

## Conferir a origem das dependências MCP

Inspecione estaticamente o manifesto, o comando, seus argumentos e os arquivos de dependências antes de iniciar qualquer servidor. Localize pacotes sem versão, intervalos, tags como latest, branches e imagens sem digest. Para cada referência, informe arquivo e entrada, origem e versão exata, commit completo ou digest correspondente aos bytes qualificados. Caso falte comprovação, registre a pendência. Para comandos locais confira o arquivo e seu lockfile. Em conexões HTTPS remotas registre a URL e a evidência disponibilizada pelo operador sobre a versão servida. A URL sozinha não identifica a revisão. Omita valores de credenciais do relatório.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
