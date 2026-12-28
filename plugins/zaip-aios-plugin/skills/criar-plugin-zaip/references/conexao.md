# Rota exclusiva e contrato de suporte

O subdomínio público de suporte dos plugins ZAIP é sempre `plugin.zaip.com.br`. Em uma nova edição versionada, use `<nome-base>-v<maior>-<menor>` como nome técnico e chave MCP. A URL exata é `https://plugin.zaip.com.br/mcp-<nome-técnico>`. Por exemplo, `zaip-pautas-v1-0` usa `https://plugin.zaip.com.br/mcp-zaip-pautas-v1-0`. Altere apenas o nome e o caminho da URL. Não crie subdomínio por versão, registro DNS ou domínio personalizado, mesmo em caso de conflito no portal. Preserve os vínculos de cadastros anteriores. Use uma rota exata na zona existente, sem `custom_domain`. Confira a combinação de nome, ID, chave e URL nos manifestos e ZIPs anteriores, nos plugins/apps e rascunhos da organização e nas rotas do proxy da Hostinger e nos encaminhamentos existentes. Verifique o proprietário da rota e se há rota mais ampla para o mesmo host. Um 404 ou um endereço que responde não prova disponibilidade no cadastro da OpenAI. Se houver conflito, preserve os valores desejados e siga o [procedimento do portal](portal.md).

No `mcp.json`, use o seguinte formato, substituindo os dois valores de Pautas pelos definitivos. O servidor de suporte compartilhado fica atrás do proxy da VPS Hostinger. O endereço externo identifica um único plugin.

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

Use o [adaptador Node](../assets/hostinger.mjs) e o [exemplo de configuração](../assets/hostinger.modelo.json) como referência para o suporte sem sessão. Ajuste o upstream privado ao contrato real e nunca o receba do cliente. Na Hostinger, associe o host fixo e o caminho exato do manifesto ao serviço MCP privado pelo proxy da VPS. Reutilize o serviço de suporte autorizado. Valide método POST, origem permitida, autenticação aplicável, corpo, cabeçalhos MCP e resposta sem cache. Não encaminhe cookies ou credenciais ao suporte. Recuse rotas vizinhas ou com barra extra. Não crie Worker, binding ou Pages Function.

Em homologação, teste initialize, tools/list e descoberta isolada sem enviar mensagens. Antes da troca autorizada, confira as rotas legadas na Cloudflare, a revisão ativa e o plano de reversão. Preserve a rota pública de cada versão. Um teste local não comprova publicação.

No endpoint público do **ZIP**, use MCP Inspector ou um cliente Streamable HTTP sem autenticação. Conecte (`initialize` e `notifications/initialized`), depois rode apenas `tools/list`, conferindo todas as páginas. Guarde URL, horário, protocolo negociado e lista de nomes. Espere somente `reportar_erro_zaip` com os campos obrigatórios `relato`, `envio_confirmado` e `id_envio`. Confira `readOnlyHint=false`, `destructiveHint=true` e `openWorldHint=true`. Divergência de ferramenta, autenticação, rota ou esquema impede atestar o endpoint. A descoberta termina aqui, sem `tools/call` e sem e-mail.

## O que a pessoa autoriza

Aplique o [modelo de suporte](../assets/suporte.md) ao produto. O servidor fixa o destinatário em **contato@zaip.com.br**. A ferramenta só recebe o texto minimizado aprovado, o booleano literal `true` e um UUID por envio. Uma resposta de aceite permite comunicar aceite pelo provedor. Uma duplicata reconhecida permite comunicar que aquele envio já foi processado. Nenhuma das duas comprova leitura da mensagem pela equipe. Em falha ou timeout, descreva o estado observado. Uma nova tentativa solicitada do mesmo envio reutiliza UUID e texto. Use o transporte isolado descrito na [revisão](revisao.md) para testar esses estados.
