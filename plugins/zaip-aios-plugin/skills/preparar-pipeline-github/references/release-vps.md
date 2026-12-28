# Publicar projetos de aplicação por release

O [workflow do backend](../assets/vps-release.yml) destina-se ao repositório da aplicação. Copie-o para `.github/workflows/`. A imagem precisa de Dockerfile, healthcheck real e do script `.github/scripts/qualificar-imagem`. Esse script recebe o nome local da imagem já construída, inicia a candidata em uma rede isolada e verifica a jornada mínima antes do push. Mantenha as versões do runtime e das dependências no próprio projeto. O token de escrita do registry fica somente no job de build. Registre os dois GitHub Environments `beta` e `prod` e restrinja quem pode criar ou promover releases.

Na VPS, provisione um projeto Compose de nome exclusivo por aplicação e ambiente. A chave `image` do serviço usa `${RELEASE_IMAGE:?}`. O Compose, seus includes, pastas de deploy e arquivos de ambiente pertencem ao administrador. Prepare um diretório de estado root 0700 separado para cada projeto e ambiente. A autenticação no GHCR deve conceder ao host leitura da imagem privada. Este exemplo de política para beta deve ser instalado com acesso de escrita exclusivamente administrativo.

```json
{
  "environment": "beta",
  "project": "loja-example-beta",
  "service": "example",
  "repository": "ghcr.io/equipe/exemplo",
  "stack_root": "/srv/loja",
  "compose": "/srv/loja/deploy/beta/example/compose.json",
  "state_directory": "/var/lib/loja/releases/beta-example"
}
```

Instale o [receptor](../scripts/receber_release.py) em um caminho administrado por root. Para cada ambiente use uma conta de release sem grupos privilegiados, uma chave pública exclusiva e uma entrada SSH com `restrict,command="…"` chamando `sudo -n -- /usr/bin/python3 -I /CAMINHO/receber_release.py /CAMINHO/politica.json`. Em sudoers libere apenas esse comando completo com os mesmos argumentos para aquela conta, sem SETENV. O usuário da chave de release não recebe permissão para administrar Docker, alterar políticas, código, Compose nem diretórios de estado. Valide a política SSH e sudo antes de habilitar a chave. A promoção chega pela entrada padrão com ambiente, SHA e referência imutável. O receptor verifica a revisão embutida na imagem, espera o healthcheck e confere o digest realmente executado.

No GitHub defina `VPS_RELEASE_KEY` como secret do ambiente, `VPS_SSH_DEST` como destino da conta restrita e `VPS_KNOWN_HOSTS` como a chave do servidor conferida em canal independente. Implante uma pré-release e examine o digest em beta. Repita com release estável em produção. Para rollback administrativo, execute localmente o receptor com a mesma política e `--rollback`. O estado é gravado antes da substituição e reconciliado na próxima tentativa se houver interrupção. Na adoção de aplicação já existente, reconcilie a revisão anterior e ensaie o rollback antes de entregar o controle ao receptor.

## Quando o backend entra em execução

| Destino do backend | O que acontece quando o GitHub publica |
| --- | --- |
| Uma VPS, beta fechado | O host baixa a imagem e confere seu digest e a revisão OCI. O recibo SSH mostra `outcome: staged` e `desired` em `release.json`. Os contêineres do beta continuam parados. |
| Uma VPS, beta aberto | O receptor substitui o serviço durante a janela do operador e aguarda o healthcheck. |
| Duas VPS | O nó ativo com a entrada de releases aberta aplica a imagem e aguarda o healthcheck. A entrada do reserva ou de um nó em transferência recusa o pedido. |
| Produção | Uma release estável usa a política de produção e segue o fluxo de aplicação e saúde do serviço. |

Na instalação de uma VPS, execute `sudo python3 bootstrap.py beta on` na raiz da stack para aplicar a candidata preparada. A operação restaura a última versão verificada se não houver candidata. Confira `current.image` e `current.revision` depois do healthcheck. `sudo python3 bootstrap.py beta off` encerra a janela. A autorização de execução é vinculada ao boot e as operações de release, abertura e fechamento compartilham a mesma trava. Um reinício deixa o beta fechado até o operador abri-lo.

O GitHub envia também a data de publicação e o identificador da release. O host conserva essa ordem por política. Uma entrega atrasada anterior à mais recente devolve `superseded`. Se o mesmo evento for reapresentado com outra imagem, confira o build e publique uma nova release. O rollback administrativo com o beta fechado cancela uma primeira candidata ou prepara o retorno à versão já verificada, conforme o histórico. O próximo `beta on` executa a escolha registrada. Atualize o receptor antes de instalar o novo workflow nos repositórios de aplicação. Em hosts com o kit anterior, regenere e teste o bootstrap que fornece `beta on|off|status` na mesma atualização.

O [workflow de frontend](../assets/pages-release.yml) serve para site, app e administração compilados em `dist/`. Configure um projeto Pages próprio por ambiente, a branch de produção desse projeto, conta e token restrito do Cloudflare. Fixe o Wrangler no lockfile apenas para publicar arquivos estáticos com pages deploy. Rejeite funções e Workers. Entregue os serviços dinâmicos pela pipeline Hostinger. Só chaves publicáveis do Supabase entram no build. A documentação pode continuar sendo publicada pela integração Git de Pages sobre a `main` com testes de contrato e de navegador. O aceite observa o domínio público, a revisão e a origem de cada frontend.

A origem de rede do job de deploy precisa alcançar a porta SSH da política do host. Quando o SSH é reservado à rede administrativa, defina no repositório `VPS_DEPLOY_RUNNER` com um rótulo de runner Linux dedicado e autorizado a chegar à VPS. O build continua no runner hospedado. Proteja o repositório e o grupo de runners e confira a chave do host antes da primeira release. O template usa o evento documentado para publicação de releases estáveis e pré-releases. [Eventos de release no GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#release)

Para o exemplo que acompanha o gerador da stack, execute `python preparar_conta_release.py loja beta ghcr.io/equipe/exemplo /srv/loja beta.pub kit-beta --stack-gerada` e repita para produção com uma segunda chave. O [gerador da conta de release](../scripts/preparar_conta_release.py) prepara entradas separadas para sudoers, authorized_keys e política, sem instalar arquivos. Confira a impressão digital da chave e o nome do projeto Compose. O instalador administrativo cria a conta indicada sem acesso de escrita ao código ou aos arquivos de autorização, instala a política no caminho de `dados.json`, cria o diretório de estado de `policy.json` com root:root 0700 e valida `visudo -cf kit-beta/sudoers`. Instale a regra validada sob `/etc/sudoers.d/` com root:root 0440 e mantenha apenas a chave restrita na conta de release. Para projetos além do exemplo, confira o serviço, o nome de projeto e o arquivo Compose no manifesto antes da instalação.
