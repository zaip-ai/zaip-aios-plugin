---
name: conferir-rota-worker-cloudflare
description: "Use a Cloudflare para conferir em leitura a zona, a rota e o Worker associados a uma URL de aplicação."
---

# Identificar o Worker que atende uma URL

Pare na leitura da rota efetiva. Para backend novo ou migração use implantar-backend-hostinger. Só encaminhe a publicar-worker-cloudflare se houver exceção explícita para manter um Worker existente.

**Exemplo de pedido** — “Qual Worker deveria atender esta URL e qual rota explica a escolha?”

Use o plugin **Cloudflare** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Extraia host, esquema e caminho da URL informada. Use `whoami` para identificar o contexto autorizado. Em `search`, encontre no esquema Cloudflare as operações GET de zonas, rotas de Workers e domínios personalizados necessárias para esse host.
2. Em `execute`, consulte a zona e suas rotas com os IDs retornados, percorrendo as páginas. Compare padrões candidatos com a URL completa e a precedência documentada. Considere a rota mais específica sem script e domínios personalizados quando o host estiver configurado dessa forma.
3. Informe conta/zona, padrão efetivo, script e padrões concorrentes relevantes. Diferencie a configuração lida de um teste HTTP efetivamente observado. A conferência de roteamento termina com esse diagnóstico.

**Se faltar acesso** — Peça a exportação das rotas ou a captura de Workers & Pages com o host e os padrões. Identifique como hipótese qualquer proprietário que a configuração não confirme.

Na receita de [domínios da stack](../configurar-dominios-da-stack/SKILL.md), compare a resposta de `/docs/`, de um asset do Swagger, de `/openapi.json` e de uma operação `/v1/`. Use um marcador de origem sem informação de cliente para evidenciar o destino de cada caminho.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
