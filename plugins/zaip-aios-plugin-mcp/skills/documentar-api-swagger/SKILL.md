---
name: documentar-api-swagger
description: "Gere documentação OpenAPI interativa com Swagger UI open source para uma API nova ou existente."
---

# Documentar uma API com Swagger UI

Parta das rotas e dos schemas reais. Se a API ainda precisa ser implementada, use [criar API HTTP](../criar-api-http/SKILL.md). Publique um contrato OpenAPI versionado com servidores por ambiente, operações, parâmetros, corpos, respostas de sucesso e erro, paginação, esquemas de segurança e exemplos fictícios. Separe operações públicas das internas. Valide os exemplos contra os schemas e confira a compatibilidade com os consumidores.

Sirva os assets locais de `swagger-ui-dist` em versão fixa pelo lockfile do projeto. A página em `/docs/` carrega CSS, bundle e inicializador da mesma origem. Monte `SwaggerUIBundle({url:'/openapi.json',dom_id:'#swagger-ui',validatorUrl:null,persistAuthorization:false,supportedSubmitMethods:[]})`. Use um elemento com id `swagger-ui`. Ajuste o prefixo quando a aplicação opera atrás de um proxy. Proteja também o contrato se as rotas forem internas. Habilite chamadas interativas somente nos métodos e ambientes previstos.

Em CI, valide o documento, compare rotas e códigos com a API e verifique a página em navegador: contrato carregado, operações presentes, exemplos coerentes e ausência de requisições ao validador externo. Exercite uma operação autorizada no ambiente de teste e confira sua resposta contra o contrato. Entregue URLs do contrato e da documentação, revisão e resultado. [Swagger UI](https://swagger.io/open-source/swagger-ui/) · [Código e distribuição](https://github.com/swagger-api/swagger-ui)

Para montar a página, copie o [HTML](./assets/index.html) e o [inicializador](./assets/iniciar.js) para a rota de documentação. Copie do pacote fixado os arquivos swagger-ui.css e swagger-ui-bundle.js para a subpasta vendor. Sirva o contrato no caminho relativo indicado e respeite a licença da distribuição.

No perfil VPS, publique os assets em Pages e use a [rota de documentação](../configurar-dominios-da-stack/SKILL.md) para `/docs/` e `/openapi.json` do hostname da API. Valide também `/docs` e `/doc`, um asset relativo e uma resposta `/v1/` do backend.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
