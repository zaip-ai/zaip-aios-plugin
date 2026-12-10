# Adotar filas existentes

## Escolher o que o painel pode ler

Levante o ambiente, o endereço **privado** do Redis, o prefixo de chaves e os nomes efetivos das filas. O serviço fornecido inspeciona filas BullMQ com prefixo padrão `bull:`. Defina `BOARD_QUEUES` como lista separada por vírgula, por exemplo `emails,stack-demo`. Inclua filas de falhas existentes pelo seu nome real. Use Redis e credenciais separados por ambiente. Quando o projeto usa outro prefixo ou um backend de filas diferente, confira o contrato antes da implantação. Mantenha callbacks, consumidores, agenda e política de retenção sob seus responsáveis atuais.

Use um usuário Redis `board` dedicado, limitado aos comandos de consulta usados pela versão empacotada e às chaves das filas permitidas. O template de uma VPS gera a regra e a credencial desse usuário. Na adoção, confira a regra da versão do template em `bootstrap.py` e ajuste os padrões de chave às filas escolhidas. Preserve os usuários de worker e de métricas. Registre apenas os nomes das credenciais no inventário.

A ACL do Redis restringe os comandos e as chaves de cada fila. Dentro de uma chave de job, é o serviço Bull Board que seleciona os campos consultados por `HMGET`. Guarde a senha do usuário Redis no cofre e monte-a apenas no serviço. Para o acesso pelo navegador, distribua somente a credencial de operador do ambiente.

Ao atualizar um projeto gerado na versão 3.8.0, guarde a configuração atual e a cópia recuperável da fila. Gere o kit atualizado e confira a diferença do Compose antes de executar o bootstrap. Habilitar o Bull Board ou mudar a lista de filas cria um fragmento de ACL vinculado ao Redis do ambiente afetado. Aplicar a mudança pode recriar esse contêiner. Planeje a janela, confirme a persistência dos jobs e verifique a reconexão do worker. No par de VPS, prepare também a imagem e a recuperação das credenciais na reserva conforme o perfil.

## Instalar o serviço de forma independente

Copie a árvore [de arquivos do painel](../assets/bull-board/Dockerfile) e o [Compose de adoção](../assets/adocao.compose.yaml) para o mesmo diretório, mantendo `bull-board/` ao lado do YAML. A imagem inclui as dependências fixadas no lockfile. Proteja a pasta dos segredos e permita a leitura dos dois arquivos de credenciais pelo UID do contêiner. Na configuração de cada ambiente, informe os caminhos dos arquivos, o nome das duas redes externas, o alias privado do Redis, os nomes das filas e uma tag de imagem local. Use a identidade `operator` para entrar na interface.

A partir desse diretório:

```sh
docker compose --env-file ./beta.env -p filas-beta -f adocao.compose.yaml config --quiet
docker compose --env-file ./beta.env -p filas-beta -f adocao.compose.yaml build board
docker compose --env-file ./beta.env -p filas-beta -f adocao.compose.yaml up -d --no-build board
```

O exemplo usa `STACK_ENV=beta`. A configuração de produção precisa de `STACK_ENV=prod`, suas próprias redes, arquivos e projeto Compose. O YAML monta o painel em uma rede de filas e em outra exclusiva para comunicação com o proxy. O operador que administra o ingresso adiciona a rota para `http://bull-board-beta:8080` ou `http://bull-board-prod:8080`, preservando o prefixo HTTP. Em duas VPS use o fluxo do perfil ativo/reserva e as imagens verificadas em ambos os nós. A operação avulsa acima se aplica ao host que já tem autorização para servir o ambiente.

## Adotar o domínio

Inventarie primeiro o DNS, as regras do proxy, o túnel e a política de identidade que respondem pelo hostname. No gerador de domínios, `edge.occupied_hosts` preserva um nome em uso. Para assumir a gestão de um registro permitido, registre o ID real em `edge.accepted_imports`, revise o plano e confirme a origem que será mantida. A política do Cloudflare Access precisa proteger o hostname inteiro para incluir os caminhos de API e os arquivos estáticos do Bull Board.

No acesso por túnel, confira a rota até o Traefik. No proxy direto, confirme a origem HTTPS, o certificado e a restrição do ingresso às origens permitidas. Valide produção e beta no navegador com um operador e com uma sessão sem autorização. Com beta parado, o caminho `/beta/` deve continuar vinculado ao beta. O procedimento de retorno remove apenas a rota e o serviço do painel e restaura o dono anterior do hostname conforme o inventário. Preserve a fila e seus volumes.

O modo de consulta aplica-se também a beta. Para ensaiar retry ou replay com dados sintéticos, use a rotina de [processar filas](../../processar-filas/SKILL.md) e confira o resultado no Bull Board. [Documentação de adaptadores do Bull Board](https://felixmosh.github.io/bull-board/) · [Aplicações privadas no Cloudflare Access](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/)
