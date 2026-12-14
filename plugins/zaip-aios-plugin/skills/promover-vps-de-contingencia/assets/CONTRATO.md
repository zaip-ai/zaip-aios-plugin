# Contrato do controlador e dos adaptadores

## Configuração

O arquivo de configuração e o diretório de estado ficam em um controlador independente dos dois nós. Conceda escrita apenas ao operador autorizado e ao serviço local que executa o controle. Proteja as dependências/importações dos scripts, seu ambiente, a configuração SSH, a autoridade e o destino do backup. O controlador confere SHA-256 do arquivo Python de cada adaptador. O hash identifica a versão instalada; revise também a implementação e as fontes externas usadas por ela.

O comando `lab_adapter.py init` gera um exemplo completo. Com a topologia sintética estável, `lab_adapter.py backup PASTA` captura um novo ponto consistente do titular atual, inclusive os IDs de negócio, para o próximo exercício. Para integração, configure `version: 1`, `stack`, `nodes` (exatamente dois), `controller`, `authority`, `max_rpo_seconds` e os quatro itens `adapters.authority|recovery|node|edge`. Cada item contém `path` relativo à configuração e `sha256` no formato `sha256:<64 hex>`. A mesma configuração precisa ser mantida durante a retomada. Guarde as referências privadas e os caminhos instalados fora do Git quando contiverem dados internos.

O controlador chama cada arquivo Python diretamente, com uma única requisição JSON via stdin. A requisição inclui `version,stack,controller,authority,role,action,nonce,operation,source,target,epoch,args`. A resposta de sucesso em stdout contém `nonce,stack,role,action,observed_at,data`, com timestamp Unix atual. Use erro de processo quando não puder consultar a fonte real. Configure sincronização de relógio em todos os participantes. Não devolva tokens, conteúdo de backups ou registros do cliente. Uma mutação pode terminar no serviço e a resposta se perder. Implemente compare-and-swap na autoridade/borda e idempotência por operação e geração.

| Adaptador | Ações | Evidência de leitura e efeitos |
| --- | --- | --- |
| authority | observe, claim, fence, grant, finish | `observe` devolve `authority,owner,epoch,pending,last_operation,release_locked,fence`. `claim` compara titular/geração e congela a release. `fence` retira o titular e mantém bloqueado seu retorno. `grant` concede uma única titularidade após restaurar o destino na geração prevista. `finish` libera a trava da release após confirmar nova borda e canário. |
| recovery | select | `args.cutoff` identifica o fim das escritas no nó antigo. Retorne backup imutável `id,checkpoint,sha256,release,ledger`. O checkpoint precisa identificar o último dado com captura consistente, e ser anterior ou igual ao corte. Verifique a autenticidade do backup e a integridade de seu conteúdo por fonte independente. |
| node | observe, restore, activate, reconcile, canary | `observe` informa `node,epoch,mode,consuming,sha256,release,data_verified`. `restore` materializa a cópia em standby e verifica o conteúdo. `activate` consome o grant vigente e inicia só a geração concedida. `reconcile` confirma o digest do ledger e retorna `missing,duplicates`, ambos inteiros. |
| edge | observe, switch, canary | `observe` resolve `target,epoch`. `switch` compara origem e geração ao atualizar a rota. O canário da borda envia o mesmo ID pela entrada que o cliente usa e verifica o destino e seus efeitos. Configure readback em face de cache e propagação. |

A evidência `fence` contém `node,epoch,evidence_id,cutoff` imutáveis para a operação. Para `mode: powered_off`, devolva estado do hipervisor `power: off` e `restart_locked: true`. A trava precisa abranger os caminhos de partida manuais e automáticos. Para `mode: isolated`, comprove `writes_denied,consumers_denied,callbacks_denied,survives_reboot`. Vincule identidade, escopo e expiração ao grant. Revalide o fence no momento de conceder/escrever/comutar; um diagnóstico anterior não substitui essa condição. As sondas da aplicação e a perda de SSH não atestam fencing.

No perfil dual, vincule `authority.claim` ao bloqueio externo da publicação e a `node.py close-releases` nos nós alcançáveis. Aguarde a conclusão dos releases em andamento ou identifique a última versão confirmada no manifesto de recuperação. Uma origem inacessível exige fencing externo positivo. No destino, entregue o grant assinado a `node.py activate`. Em `authority.finish`, execute `node.py open-releases --epoch N --operation ID` somente no novo titular após o readback da borda e do segundo canário.

O recibo contém o RPO no corte e a duração desde o incidente. Se o RPO exceder o limite, procure uma cópia válida e retome o mesmo ID com o antigo titular cercado. Mantenha um inventário de efeitos externos (pagamentos, mensagens e callbacks) para que cada consumidor e provedor possa deduplicar pelo ID de negócio. O canário de ambas as rotas deve retornar `healthy,node,epoch,event_id,webhook_effects,queue_effects`. Os dois contadores precisam ser um. O armazém da operação precisa ser durável e a autoridade deve serializar as promoções, inclusive por controladores concorrentes.

## Testar com duas VMs

O kit inclui dois modos. O primeiro usa bases SQLite independentes em uma pasta temporária para verificar as decisões do controlador. O segundo usa dois guests Linux com discos distintos, SQLite no guest, SSH com chave de host fixada e um supervisor QEMU acessível somente ao controlador. A borda do segundo oferece HTTP no loopback do controlador, lê a rota e a concessão em uma conexão independente e encaminha o canário por SSH ao guest selecionado. A resposta vem dos efeitos gravados no banco do guest. Uma borda de cliente precisa de adaptador próprio que valide o ingresso HTTP real.

Crie duas VMs descartáveis e um diretório privado `~/.local/share/zaip-failover-lab` em cada uma. Copie para ele a mesma versão de `lab_adapter.py` e confira o SHA-256. O store inicia vazio. Use configurações SSH individuais, aliases e chaves exclusivas de laboratório. O supervisor local implementa `python supervisor.py node-a status|hold` e o equivalente para `node-b`, com retorno `{"node":"node-a","power":"off","restart_locked":true}` após desligamento confirmado. O harness QEMU de desenvolvimento está em `tests/lab_vps/` no repositório do plugin.

```json
{
  "supervisor": "/caminho-do-laboratorio/supervisor.py",
  "nodes": {
    "A": {"alias": "node-a", "ssh_config": "/caminho-do-laboratorio/ssh-node-a.conf"},
    "B": {"alias": "node-b", "ssh_config": "/caminho-do-laboratorio/ssh-node-b.conf"}
  }
}
```

Execute `python scripts/lab_adapter.py init ./ensaio-vm --vm vm.json`. Em outro terminal, inicie a borda de ensaio com `python scripts/lab_adapter.py serve ./ensaio-vm`. O processo escuta exclusivamente no loopback em uma porta livre e registra-a em `gateway.json`. Use a CLI de promoção indicada na skill. Encerre o processo da borda ao terminar. Confira que o hipervisor recusa o start de A com o hold ativo, o B contém os IDs esperados apenas uma vez e a rota aponta para B. Para testar o retorno controlado, com A ainda desligada e a promoção encerrada, execute `python scripts/lab_adapter.py quarantine-return ./ensaio-vm A`. Esse passo mantém A cercada na autoridade independente que controla as entradas de escrita, filas e callbacks da fixture. Depois libere o bloqueio de partida no supervisor e ligue A. O store de laboratório detecta a mudança do boot ID do Linux e entra em quarentena; a autoridade externa continua negando novas entregas ao antigo nó.

O controlador oferece contrato para hipervisor, backups, nós e borda de terceiros. Esta distribuição fornece os adaptadores de ensaio local/SSH-QEMU. O usuário que adotar Hostinger, Cloudflare, snapshots reais, BullMQ ou callbacks de negócio deve integrar controles de titularidade, isolamento, backup e rota de cada provedor e qualificar os quatro adaptadores com dados de homologação. Para instalar o kit, escolha o perfil `dual`. O controlador usa a configuração documentada nesta página.
