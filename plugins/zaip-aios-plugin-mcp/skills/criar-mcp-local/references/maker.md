# MCPs locais no Codex

O plugin inicia três processos Node.js por stdio. Cada um chama a API por HTTPS e usa a conta escolhida no arquivo `.env`. Use Node.js 22.9 ou posterior no PATH que o Codex enxerga. O manifesto usa caminhos relativos à pasta instalada.

## Configurar a conta

1. No checkout, copie `.env.example` para `.env` na raiz, se ele ainda não existir. Os processos executados diretamente desta árvore usam esse arquivo. Para um plugin instalado, use `.zaip-aios/.env` na pasta pessoal. Para selecionar explicitamente o mesmo arquivo do projeto, inicie o cliente com `ZAIP_MCP_ENV_FILE` apontando para o caminho absoluto do `.env` e assegure que o processo Node receba essa variável. Ela contém somente o caminho. Outra opção é usar o arquivo padrão da pasta pessoal.
2. Preencha no editor local somente as variáveis do serviço desejado. A descoberta funciona antes disso. Mantenha a conta selecionada e os segredos no mesmo arquivo, fora da pasta do plugin distribuído. Entregue à pessoa o login e o consentimento no provedor. Evite abrir o conteúdo do arquivo em ferramentas que devolvam valores no chat. Para trocar de conta, edite os campos correspondentes e inicie uma nova chamada.
3. **Kommo.** Na integração privada da conta escolhida, obtenha um token de longa duração e preencha `KOMMO_ACCESS_TOKEN`. Em `KOMMO_SUBDOMAIN` use apenas o subdomínio. Substitua o token no arquivo quando expirar ou for revogado. Confira a identidade com `consultar_conta_kommo`. [Integrações privadas do Kommo](https://developers.kommo.com/docs/private-integration)
4. **Google Ads.** Use um cliente OAuth de sua organização, uma autorização offline com o escopo `https://www.googleapis.com/auth/adwords` e o developer token autorizado para a conta. Preencha ID e segredo do cliente, refresh token, developer token, versão da API e ID do cliente de dez dígitos. Para acesso via gerente, informe também `GOOGLE_ADS_LOGIN_CUSTOMER_ID`. O processo troca o refresh token por um access token temporário em memória. Se o consentimento for revogado, autorize novamente e substitua o refresh token no arquivo. [Autenticação do Google Ads](https://developers.google.com/google-ads/api/docs/oauth/overview)
5. **Meta Ads.** Configure o ID numérico da conta, a versão da Graph API e um token autorizado para essa conta. Para leitura, use acesso de leitura de anúncios. Para pausar, a pessoa ou usuário do sistema precisa também de permissão para gerenciar a campanha. Renove ou substitua o token no arquivo conforme sua validade. [Marketing API](https://developers.facebook.com/docs/marketing-apis/get-started/)
6. Em um chat local com o plugin habilitado, peça uma leitura pelo nome da ferramenta. Para alterações, o cliente MCP abre um formulário com conta, recurso e valores. O operador confirma ali. O servidor relê o estado, aplica uma única alteração e confere o resultado. Recusa, expiração, cliente sem formulário e divergência de estado interrompem a escrita. Uma falha de rede após o envio pede consulta ao estado antes de nova tentativa.

| Servidor | Consulta | Alteração disponível |
|---|---|---|
| Kommo | `consultar_conta_kommo`, `consultar_lead_kommo` | `renomear_lead_kommo` |
| Google Ads | `listar_campanhas_google`, com limite e cursor por ID | `renomear_campanha_google`, com simulação `validateOnly` antes da aprovação |
| Meta Ads | `listar_campanhas_meta`, com limite e cursor | `pausar_campanha_meta`, restrita à conta selecionada |

## Gerar um plugin independente

Resolva `scripts/maker.mjs` a partir da pasta instalada desta skill. Os exemplos abaixo partem dessa pasta. Escolha uma pasta de destino nova. O gerador inclui manifesto, servidor, arquivos de execução, exemplo de variáveis e regras do Git. Ele copia por lista explícita e não lê o arquivo de credenciais.

```sh
node scripts/maker.mjs generate kommo CAMINHO/zaip-kommo
node scripts/maker.mjs generate google-ads CAMINHO/zaip-google-ads
node scripts/maker.mjs generate meta-ads CAMINHO/zaip-meta-ads
```

Para distribuir separadamente, adicione a pasta gerada como origem local de um marketplace do Codex, usando o nome do `plugin.json`. Instale a partir do marketplace em perfil limpo, confira `codex mcp list --json` e execute uma chamada pelo transporte stdio. Escolha o servidor que vai atender o chat se já houver um conector com as mesmas ações.

## Converter outra API

1. Obtenha a especificação OpenAPI 3.0 ou 3.1 e selecione uma operação pelo `operationId`. Execute `node scripts/maker.mjs inspect openapi.json buscarItens`. Salve a saída como `adaptador.json`. A importação de YAML usa Python com PyYAML na máquina de autoria. O pacote gerado funciona com Node.
2. Revise `id`, `baseUrl` HTTPS fixa, autenticação (`bearer` ou `none`), nome e efeito de cada operação (`read` ou `write`). Para bearer, o maker informa em `.env.example` o nome da variável específica do adaptador. Mantenha chaves e tokens fora do contrato OpenAPI e do adaptador, inclusive exemplos e URLs.
3. Confira os parâmetros e o destino de cada campo (`path`, `query`, `body`). O efeito descreve a operação de negócio, inclusive quando uma consulta usa POST. O adaptador declarativo suporta campos escalares, corpo JSON plano e autenticação bearer ou pública. Para OAuth com renovação, corpos aninhados, assinaturas ou regras de negócio especiais, use um módulo como os três provedores distribuídos.
4. Em `output.fields`, selecione os campos escalares que o agente pode receber. Por exemplo, `{"items":"data","fields":["id","name"],"next":"paging.cursors.after"}` projeta cada item da lista e devolve o cursor para uma próxima chamada. Passe apenas o cursor opaco aceito pela API. Para retorno de objeto, use `{"fields":["id","name"]}`. Combine operações revisadas no array `tools` quando compartilham conta, origem e autenticação.
5. Execute `node scripts/maker.mjs generate adaptador.json CAMINHO/novo-plugin`. Teste descoberta, entradas inválidas, paginação e erros com respostas simuladas. A escrita declarativa exige confirmação do destino e dos argumentos. Se a operação precisar de prévia, comparação de estado e releitura, implemente essas etapas no provedor seguindo `changeTool`.
6. Na distribuição via GitHub, versione apenas código, manifestos e modelos de variáveis vazias. Verifique `git check-ignore -- .env` e `git ls-files -- .env` antes da publicação. Empacote a pasta do plugin ou os arquivos versionados. Reserve a raiz do checkout e a pasta pessoal para o arquivo real.
