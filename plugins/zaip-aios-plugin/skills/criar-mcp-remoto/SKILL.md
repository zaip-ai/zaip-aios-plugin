---
name: criar-mcp-remoto
description: "Crie um servidor MCP HTTPS no domínio escolhido, com tools de negócio configuráveis, autenticação por ambiente e autorização por operação."
---

# Criar um MCP remoto com tools configuráveis

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Leia o [contrato de exemplo](./assets/contrato.json). Resolva domínio, caminho, tools, identidade e escopos a partir do pedido e do projeto. Consulte o emissor de identidade, middleware, audiência e política por conta já adotados na aplicação ZAIP. A referência de stack usa Supabase Auth e Infisical. Uma credencial usada pelo MCP para acessar uma API é distinta da credencial de quem chama o MCP.

No repositório de destino, valide o contrato: origem HTTPS canônica e controlada, nomes de tool únicos, campos e tipos explícitos, efeito e escopos por ação. Gere um servidor com o SDK MCP suportado no projeto e transporte Streamable HTTP. Registre cada tool com schema de entrada, validação no servidor, handler ligado ao serviço de domínio e resposta tipada. O domínio vem da configuração aprovada. Valide Host e Origin conforme o transporte e configure proxy, DNS e TLS pelo fluxo Terraform do projeto. Para o cliente local via stdio, siga [criar MCP local](../criar-mcp-local/SKILL.md).

Reutilize o verificador de identidade existente ou biblioteca oficial do emissor. Para OAuth, implemente descoberta de recurso protegido, challenge de autenticação, verificação de assinatura, expiração, emissor e público do token, vínculo da conta e escopo por tool. Para integrações privadas máquina a máquina, aceite bearer de serviço apenas se a política do projeto e o cliente permitirem; use identidade rotacionável e escopada. Resolva a autorização e a conta antes de qualquer efeito. Ausência de configuração impede inicializar em modo protegido. Guarde nomes de segredos no contrato, valores em cofre. [Autorização no MCP](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization)

Exercite initialize, initialized, tools/list e tools/call no SDK do cliente. Compare a listagem completa com as tools escolhidas. Verifique credencial ausente, expirada, audiência ou conta incorreta, escopo insuficiente, argumentos inválidos e sucesso em ambiente isolado. Comprove que uma recusa preservou os dados. Registre domínio, modo de autenticação, versão e evidência por tool. O catálogo de tools deste MCP pertence à aplicação.

Execute o [preparo do contrato](./scripts/preparar_contrato.py) com `python scripts/preparar_contrato.py assets/contrato.json --nome pedidos`. Use a chave `cliente` para configurar a conexão e `descoberta_esperada` para testar o servidor implementado. O exemplo declara OAuth. Para bearer de serviço, indique `modo: bearer-servico`, `variavel_credencial` com o nome da variável do cofre e a política de autorização vigente. Adicione quantas definições de ferramenta forem necessárias e implemente o handler de cada uma no projeto.

Para Node com SDK MCP 1.x, reutilize a [rota Streamable HTTP](./assets/rota-mcp.mjs) com Ajv 8 e JSON Schema draft-07. Monte a rota no caminho aprovado, atrás do middleware de autenticação e do parser JSON com limite de corpo. Forneça a função que recupera a identidade já validada pelo middleware e o mapa de handlers reais. Sujeito, conta e escopos vêm exclusivamente da identidade verificada. A rota filtra as tools pela autorização do chamador e valida cada chamada. Implemente a descoberta OAuth, o challenge HTTP e as políticas de Host/Origin no middleware do projeto. Fixe e teste as dependências no lockfile.

Separe o endpoint autenticado do produto das capacidades públicas de plugins usando o [mapa de domínios](../configurar-dominios-da-stack/SKILL.md). Credenciais de negócio e Core privado ficam exclusivamente no backend autorizado.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
