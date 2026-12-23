# Rota exclusiva e contrato de suporte

O subdomínio público de suporte dos plugins ZAIP é sempre `plugin.zaip.com.br`. Em uma nova edição versionada, use `<nome-base>-v<maior>-<menor>` como nome técnico e chave MCP. A URL exata é `https://plugin.zaip.com.br/mcp-<nome-técnico>`. Por exemplo, `zaip-pautas-v1-0` usa `https://plugin.zaip.com.br/mcp-zaip-pautas-v1-0`. Altere apenas o nome e o caminho da URL. Não crie subdomínio por versão, registro DNS ou domínio personalizado, mesmo em caso de conflito no portal. Preserve os vínculos de cadastros anteriores. Use uma rota exata na zona existente, sem `custom_domain`. Confira a combinação de nome, ID, chave e URL nos manifestos e ZIPs anteriores, nos plugins/apps e rascunhos da organização e nas rotas e Workers da zona Cloudflare. Verifique o proprietário do Worker e se há rota mais ampla para o mesmo host. Um 404 ou um endereço que responde não prova disponibilidade no cadastro da OpenAI. Se houver conflito, preserve os valores desejados e siga o [procedimento do portal](portal.md).

No `mcp.json`, use o seguinte formato, substituindo os dois valores de Pautas pelos definitivos. O servidor de suporte compartilhado fica atrás do Worker. O endereço externo identifica um único plugin.

```json
{
  "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
  "mcpServers": {
    "zaip-pautas-v1-0": {
      "type": "streamable-http",
      "url": "https://plugin.zaip.com.br/mcp-zaip-pautas-v1-0"
    }
  }
}
```

Use o [Worker](../assets/worker.mjs) e a [configuração Wrangler](../assets/wrangler.modelo.jsonc) em uma pasta de infraestrutura do novo projeto. Grave a configuração como `wrangler.jsonc`. Personalize o nome do Worker, a rota e `vars.ENDPOINT`. Os dois últimos precisam ser **idênticos** à URL de `mcp.json`, sem barra extra nem curinga. Confira na conta correta que a zona `zaip.com.br` atende o host com DNS proxied e que o service binding `SUPORTE` aponta para o serviço existente `zaip-plugin-mcp` no ambiente pretendido. O Worker preserva método, cabeçalhos e corpo, encaminhando internamente para `/mcp-codex`. As chaves de e-mail ficam no backend existente.

Na pasta da configuração, confira a conta com `npx wrangler whoami`, inspecione o plano local com `npx wrangler deploy --dry-run` e, quando a implantação fizer parte do pedido, rode `npx wrangler deploy`. Reconfira em Workers & Pages o Worker, a rota e o binding que ficaram ativos. Preserve os demais Workers, rotas e o desafio de domínio. O ensaio local não confirma implantação. [Rotas na Cloudflare](https://developers.cloudflare.com/workers/configuration/routing/routes/) · [Service bindings HTTP](https://developers.cloudflare.com/workers/runtime-apis/bindings/service-bindings/http/)

No endpoint público do **ZIP**, use MCP Inspector ou um cliente Streamable HTTP sem autenticação. Conecte (`initialize` e `notifications/initialized`), depois rode apenas `tools/list`, conferindo todas as páginas. Guarde URL, horário, protocolo negociado e lista de nomes. Espere somente `reportar_erro_zaip` com os campos obrigatórios `relato`, `envio_confirmado` e `id_envio`. Confira `readOnlyHint=false`, `destructiveHint=true` e `openWorldHint=true`. Divergência de ferramenta, autenticação, rota ou esquema impede atestar o endpoint. A descoberta termina aqui, sem `tools/call` e sem e-mail.

## O que a pessoa autoriza

Aplique o [modelo de suporte](../assets/suporte.md) ao produto. O servidor fixa o destinatário em **contato@zaip.com.br**. A ferramenta só recebe o texto minimizado aprovado, o booleano literal `true` e um UUID por envio. Uma resposta de aceite permite comunicar aceite pelo provedor. Uma duplicata reconhecida permite comunicar que aquele envio já foi processado. Nenhuma das duas comprova leitura da mensagem pela equipe. Em falha ou timeout, descreva o estado observado. Uma nova tentativa solicitada do mesmo envio reutiliza UUID e texto. Use o transporte isolado descrito na [revisão](revisao.md) para testar esses estados.
