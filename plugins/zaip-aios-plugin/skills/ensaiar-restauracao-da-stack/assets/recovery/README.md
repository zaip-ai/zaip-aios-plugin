# RecuperaÃ§Ã£o manual da stack

O kit usa Python 3.10+, Docker e Compose no Linux e o utilitÃ¡rio `age` para criptografia autenticada. Quem recebe a cÃ³pia pode usar Linux ou Windows em um volume protegido que suporte hard links. A captura de volumes locais precisa de root. O comando de captura usa o Docker local da mÃ¡quina de origem. O primeiro recibo atesta a gravaÃ§Ã£o externa. O segundo atesta a integridade do arquivo. O terceiro informa quais serviÃ§os recuperaram sua funÃ§Ã£o.

## Preparar e capturar

Crie uma identidade fora do Git, do diretÃ³rio do projeto e da VPS, guarde uma cÃ³pia segura fora do cofre e compartilhe somente a lista dos destinatÃ¡rios pÃºblicos com quem cifra. No Windows, proteja a identidade com a ACL da conta e um volume cifrado. O arquivo de identidade do age por padrÃ£o contÃ©m a chave privada em texto e exige proteÃ§Ã£o do operador.

```sh
age-keygen -o /secure/operator.agekey
age-keygen -y /secure/operator.agekey > /secure/recipients.txt
```

Agende uma janela e identifique o projeto. Pare todos os escritores dos dados escolhidos pelo mecanismo habitual da instalaÃ§Ã£o. A ferramenta recusa serviÃ§os ativos e volumes ocupados. Mantenha-os quiescentes atÃ© o retorno do produtor. O diretÃ³rio temporÃ¡rio da origem precisa comportar as imagens; os dados de aplicaÃ§Ã£o sÃ£o lidos diretamente para a saÃ­da cifrada no operador. O snapshot inclui os mounts do projeto, credenciais em `.runtime/`, imagens exatas e arquivos de estado. Symlinks, volumes externos, tabelas em outros discos e entradas especiais exigem procedimento especÃ­fico. ServiÃ§os de outros projetos Compose, o estado do sistema operacional, DNS, certificados externos e o Supabase precisam de inventÃ¡rio e recuperaÃ§Ã£o prÃ³prios.

Execute no computador externo. Substitua os caminhos e o alias SSH por um acesso previamente autorizado e verificado. A chave privada de cifragem fica com o operador. O modo `seal` exige um produtor executÃ¡vel e confere seu cÃ³digo de saÃ­da antes de publicar o arquivo.

```sh
python recovery.py seal --recipients /secure/recipients.txt --output /external/stack.age -- ssh -T backup-host sudo python3 /srv/example/recovery/capture.py /srv/example
python recovery.py verify --archive /external/stack.age --identity /secure/operator.agekey --sha256 SHA256_DO_RECIBO
```

A captura usa o socket Unix local da origem e rejeita volumes de outro projeto Compose. A cópia integral inclui a pasta privada do projeto. A captura seletiva inclui os binds e arquivos de ambiente dos serviços escolhidos.

Use `--service NOME` repetidamente no final do comando remoto para ensaiar apenas parte do projeto. Religada a origem, confira a aplicaÃ§Ã£o e seus consumidores pelo fluxo habitual. Registre a hora da captura, SHA-256, cÃ³pia externa, serviÃ§os excluÃ­dos e dono da chave em um canal com acesso controlado. O SHA-256 esperado precisa vir desse registro. Uma chave pÃºblica permite cifrar novos arquivos para o destinatÃ¡rio.

## Ensaiar

Prepare uma VM Linux destrutÃ­vel sem saÃ­da para redes reais ou credenciais de produÃ§Ã£o no host. O engine selecionado deve ser exclusivo e comeÃ§ar sem imagens, contÃªineres e volumes. Posicione nela o arquivo cifrado, os scripts desta versÃ£o, a identidade do operador por canal protegido e o plano de provas. Reserve espaÃ§o temporÃ¡rio privado suficiente para os dados e as imagens. Use disco temporÃ¡rio cifrado ou RAM. Remova rotas padrÃ£o e isole a VM externamente. Mantenha somente um canal de gestÃ£o local. A aplicaÃ§Ã£o pode tentar enviar eventos logo ao iniciar.

```sh
sudo docker --host unix:///var/run/docker.sock info --format '{{.ID}}'
sudo python3 recovery.py restore --socket /var/run/docker.sock --engine-id ID_CONFERIDO --scratch /mnt/private --archive /mnt/private/stack.age --identity /mnt/private/operator.agekey --sha256 SHA256_DO_RECIBO --probes /mnt/private/probes.json
```

O restore autentica a cÃ³pia antes de importar qualquer imagem, compara IDs e restaura permissÃµes numÃ©ricas. Sobe um Compose isolado, sem portas publicadas, com redes internas e sem integrar dispositivos ou diretÃ³rios de sistema do host. O script remove os contÃªineres e volumes do ensaio ao terminar. Destrua a VM e o disco tambÃ©m se o processo for interrompido. O ensaio registra tempo, idade da cÃ³pia e resultado por serviÃ§o. A saÃ­da 2 indica cobertura parcial ou falha funcional. A saÃ­da 1 indica que a operaÃ§Ã£o nÃ£o terminou.

## Plano privado de provas

As chaves superiores em `probes.json` sÃ£o os nomes dos serviÃ§os no Compose. Prepare antes da captura um marcador sem valor comercial com resultado conhecido no banco, cofre e filas que pretende verificar. Para o Redis do template, use uma chave de canÃ¡rio no espaÃ§o permitido ao usuÃ¡rio, por exemplo `bull:stack-demo:recovery-proof`. Considere o risco de expiraÃ§Ã£o, persistÃªncia e sobrescrita antes de escolher o marcador. O canÃ¡rio de fila comprova a restauraÃ§Ã£o do conteÃºdo no Redis. O consumo de um job BullMQ precisa tambÃ©m de um ensaio do produtor e do worker.

| Tipo em `kind` | Campos adicionais mantidos em arquivo privado | O que deve ocorrer |
|---|---|---|
| `kuma-mfa` | `username`, `password`, `totp_seed`, `monitor_count` | Senha provoca desafio, TOTP Ã© aceito e a sessÃ£o devolve o nÃºmero esperado de monitores |
| `vault-canary` | `client_id`, `client_secret`, `project_id`, `environment`, `path`, `secret_name`, `value_sha256` | A identidade de leitura autentica no Infisical e recupera o valor canÃ¡rio |
| `grafana-login` | nenhum | A senha restaurada autentica a conta de administraÃ§Ã£o e a API confirma o login |
| `postgres` | nenhum | O banco operacional do cofre responde Ã  consulta SQL pela identidade local |
| `redis-canary` | `user`, `key`, `value_sha256` | A credencial presente na configuraÃ§Ã£o restaurada consegue ler o valor esperado |
| `http-ready` | `port`, `path`, `contains` | O serviÃ§o responde no endereÃ§o privado com o marcador previsto |

Por padrão cada prova aguarda até 300 segundos por serviço. O campo opcional `timeout_seconds` aceita de 5 a 900 segundos. Um erro permanente de autenticação ou de leitura do cofre registra a etapa e o código HTTP.

Calcule o SHA-256 sobre o valor UTF-8 sem quebra de linha final. Mantenha credenciais, sementes MFA e a senha do canÃ¡rio fora de evidÃªncias e logs. O recibo lista resultados por serviÃ§o e lacunas. Um serviÃ§o sem prova especÃ­fica aparece como `missing-probe`. A recuperaÃ§Ã£o dos dados de negÃ³cio externos precisa do recibo do respectivo provedor.


## Beta sob demanda e reserva

A captura integral procura os volumes locais pelos rótulos do projeto Compose, inclusive os de serviços frios cujos contêineres já foram removidos. A captura falha quando encontra um volume do projeto sem correspondência no inventário ou um escritor em execução. Um volume declarado que nunca foi materializado aparece como ausente no recibo. Preserve a janela de parada dos escritores durante a leitura.

Na topologia de uma VPS, os dados do beta sob demanda são restaurados em volumes temporários do Docker vazio. O ensaio compara os caminhos e hashes do conteúdo efetivamente copiado com a cópia autenticada antes de removê-los. Os contêineres beta ficam parados e a janela de uso continua fechada. O resultado `cold-data-verified` identifica dados conferidos em repouso. `cold-not-materialized` identifica um serviço previsto sem contêiner ou volume inicializados. `cold_services` informa os volumes presentes, os arquivos de configuração ainda ausentes e se havia imagem de contêiner instalado. Use uma janela de homologação separada para verificar funções que exijam execução de beta.

Na topologia de duas VPS, o campo `pair_role` registra a função observada durante a captura. A concessão volátil precisa corresponder ao registro durável, ao nó e ao boot atual. A restauração funcional do titular roda beta e produção no laboratório isolado com os limites de CPU e memória dos serviços. A reserva e as cópias do par sem registro de função são restauradas em repouso. Não copie concessões do controlador, marcadores em `/run` ou o cgroup da origem para a VM do ensaio. Serviços ativos com cgroup personalizado exigem uma política de laboratório qualificada. O recibo de restauração não concede titularidade a um servidor.
