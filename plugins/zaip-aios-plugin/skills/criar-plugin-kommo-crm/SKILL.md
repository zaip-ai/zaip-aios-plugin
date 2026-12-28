---
name: criar-plugin-kommo-crm
description: "Crie ou retome um plugin privado do Kommo CRM para o ChatGPT Work ou Codex usando ChatGPT Sites e a API v4. Inclui modelo executável e passo a passo para conectar uma conta e consultar um lead pelo ID."
---

# Criar o plugin privado do Kommo CRM

Use o exemplo específico do OpenAI Sites apenas para integração existente ou exceção autorizada. Na Hostinger implemente autenticação própria antes de expor o MCP. Não confie em cabeçalhos de identidade enviados pelo cliente.

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Se a ação usar API não oficial do WhatsApp, [avise e pause antes de executar](../ativar-operacao-autonoma/references/whatsapp.md). Desaconselhe o uso, recomende a Cloud API e aguarde insistência explícita do usuário após o aviso a cada pedido. Respeite vetos e confirme o canal em caso de dúvida.

Para execução no computador pelo Codex, use o [MCP Kommo incluído no plugin](../criar-mcp-local/references/maker.md) ou gere a versão independente com o maker. Ele consulta a conta e o lead e permite renomear um lead após confirmação.

Pergunte qual conta do Kommo e qual workspace usar somente se o pedido e a sessão deixarem dúvida. Se a pessoa pediu explicação, apresente os passos. Se pediu criação, execute as etapas autorizadas e valide o que ficou disponível. Para guiar os cliques ou retomar um cadastro interrompido, use `configurar-kommo-pelo-navegador`. Para diagnosticar um CRM que já funciona, use `conectar-crm`.

1. **Verifique o que já existe.** Procure nos plugins do workspace e nos Sites da organização. Confira nome, conta, ferramentas e o ID do plugin vinculado ao Site. Reutilize uma integração compatível e preserve os vínculos. O endereço da API REST de uma conta Kommo é usado pelo servidor; o ChatGPT descobre as ferramentas no endpoint MCP do Site.
2. **Prepare um Site privado.** Para uma conta Kommo e um operador autorizado, use o nome sugerido **Kommo CRM – Gestão ZAIP-AIOS**. Em um novo projeto Sites com o starter Worker ESM, copie o [modelo do servidor](./assets/kommo-worker.mjs) para `worker/index.js`. Inclua `"mcp"` na lista `capabilities` de `.openai/hosting.json`, preservando a identidade do projeto. Em um Site existente, integre as rotas ao código atual, mantendo as outras funcionalidades e a audiência. O modelo confia na identidade que o Sites injeta nas requisições hospedadas.
3. **Gere o plugin.** Siga o fluxo de build e publicação do Sites no projeto escolhido. A publicação com MCP habilitado gera o plugin privado. A descoberta das ferramentas funciona antes de configurar o Kommo. Consulte `get_site` com `include_mcp_connection: true` e use o ID e a URL devolvidos. No Work, abra **Plugins → Pessoal** e instale a ficha correspondente, se necessário. Se ferramentas de Sites ou permissão de publicação estiverem indisponíveis, entregue o modelo e continue as etapas possíveis com a skill de navegador. Registre o que ainda falta entre o Kommo e o ChatGPT.
4. **Vincule o Kommo.** Abra o Site privado no navegador com a conta que usará o plugin. A página inicial mostra o ID dessa pessoa neste Site. O administrador configura três valores no ambiente de execução do Site: `KOMMO_SITE_USER_ID` com esse ID, `KOMMO_SUBDOMAIN` com a parte anterior a `.kommo.com` e `KOMMO_ACCESS_TOKEN` como segredo. A pessoa obtém o token seguindo o [passo a passo oficial de integração privada](https://developers.kommo.com/docs/private-integration). Ela o transfere diretamente ao campo protegido. Evite o chat, o código e o manifesto. Aplique a configuração à versão ativa e preserve as demais variáveis.
5. **Faça uma leitura pequena.** Em um novo chat do workspace, selecione o plugin e peça **“Confira o ID e o nome da conta Kommo conectada.”** Compare com a conta pretendida. Se a pessoa indicar um lead de teste, peça **“Consulte o lead de ID … e mostre seu nome, ID do funil e ID da etapa.”** O modelo usa apenas leituras. Informe se comprovou a publicação do Site, a instalação do plugin, o vínculo com a conta e a consulta ao lead.

O token de longa duração é apropriado para uma integração privada de conta única. Ele herda os direitos do administrador. Por isso o modelo restringe toda consulta a uma identidade do Site e a um subdomínio configurado no servidor. Para distribuir a várias empresas ou pessoas com acessos diferentes, implemente OAuth do Kommo, com retorno HTTPS real, validação de estado, armazenamento seguro e renovação dos tokens separados por conta e usuário. [Token de longa duração](https://developers.kommo.com/docs/long-lived-token) · [OAuth do Kommo](https://developers.kommo.com/docs/oauth-20)

## Retomar depois de uma falha

- **Plugin aparece, mas faltam as ferramentas:** confira a publicação ativa, a capacidade MCP, a instalação e o workspace. Procure o plugin já gerado antes de criar outro.
- **Identidade não autorizada ou configuração pendente:** confira o ID específico do Site, o subdomínio e a presença do segredo pelos nomes. Preserve o token atual se ainda for válido.
- **Kommo 401 ou 403:** verifique validade do token, escopos e conta da integração. **404:** confira o ID no mesmo cliente. **429:** aguarde antes de repetir a consulta. [Limites da API](https://developers.kommo.com/docs/limitations)

O modelo consulta metadados da conta e um lead específico. Para uma solicitação futura de escrita, identifique a operação, o registro, os valores anteriores e os propostos antes de acrescentar uma ferramenta própria. O teste de instalação dispensa criar contatos, mover oportunidades ou enviar mensagens.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
