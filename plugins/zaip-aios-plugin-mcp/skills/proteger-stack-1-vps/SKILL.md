---
name: proteger-stack-1-vps
description: "Proteja uma VPS nova ou existente. Audite SSH, portas públicas e Docker, configure acesso por chave e firewall IPv4/IPv6 com confirmação por segunda sessão, rollback e recibos de segurança."
---

# Proteger uma VPS

Use para endurecer um host Linux com systemd, OpenSSH, iproute2 e nftables. Combine com `instalar-stack-1-vps` antes da primeira exposição. Para adoção, registre o proprietário do host, as redes administrativas e da borda, a interface pública, a porta real de SSH, callbacks, consumidores e portas que precisam continuar acessíveis. Uma mudança de firewall pode interromper tráfego. Peça a janela e a autorização de aplicação previstas pelo operador.

O programa distribuído é [proteger.py](scripts/proteger.py). No projeto consumidor gerado ele fica em `infra/security/proteger.py` quando o destino do gerador é `infra`. Use Python 3.10 ou superior. Os endereços abaixo são documentais. Preencha os valores do projeto antes de aplicar.

## Inventário e plano

Execute no host como administrador. Proteja os recibos com `umask 077`. O inventário lê configurações específicas de SSH, listeners e campos selecionados do Docker. Um campo `null` indica ausência de coleta. O plano local imprime a política proposta e dispensa acesso ao servidor.

```sh
sudo python3 -I proteger.py audit > auditoria-inicial.json
python3 proteger.py plan --admin operadora --interface ens3 --ssh-port 22 \
  --admin-cidr 192.0.2.24/32 --admin-cidr 2001:db8:10::/64 \
  --web-cidr 198.51.100.0/24 --web-cidr 2001:db8:20::/64
```

Confira a lista inteira das redes reais do proxy ou CDN. Para cada família, a ausência de uma rede permitida fecha essa via. A política atende um host com uma interface externa, SSH e entrada HTTP/HTTPS. O filtro recusa novas conexões externas para outras portas. Confira os caminhos de saúde, agentes de gestão e tráfego entre clientes antes de adotá-lo. Concilie serviços públicos adicionais ou mantenha o plano para revisão.

Aplique as correções de contêiner no Compose do serviço e valide o arranque no ambiente apropriado. Publique bancos, filas e ferramentas administrativas somente em loopback, ou mantenha-os em redes internas. Confira contêineres privilegiados, usuário, capacidades, socket Docker, filesystem somente leitura e imagem por digest. Rode o scanner do projeto sobre cada imagem realmente implantada e anote criticidade, exposição, disponibilidade de correção e data. A presença de digest permite identificar a imagem, mas a avaliação de vulnerabilidades precisa do relatório do scanner.

## Acesso nominal e aplicação

Abra o console independente do provedor e confirme que consegue autenticar e exercer administração em caso de perda de rede. Para um host novo Debian/Ubuntu, provisione uma conta humana com `adduser`, conceda o grupo `sudo` conforme a política local e valide `sudo -v`. Verifique a fingerprint de uma **chave pública** Ed25519 por canal conhecido. Como a conta nominal, por exemplo no console com `sudo -iu operadora`, execute `python3 proteger.py onboard --public-key /caminho/operadora.pub`. O comando acrescenta a chave ao arquivo do próprio usuário e preserva as restrições de uma chave já presente. Mantenha sua chave privada na estação. Identidades de manutenção, release e backup devem ter chaves e comandos próprios.

Abra SSH pela chave, confirme o usuário com `id -un`, preserve essa sessão e o console. Instale o programa revisado em um caminho exclusivo de root. No exemplo, considere SSH 22 e redes fictícias. Substitua também `ens3` pela interface real do host.

```sh
sudo install -D -o root -g root -m 0755 proteger.py /usr/local/libexec/stack-security-1vps.py
sudo env SSH_CONNECTION="$SSH_CONNECTION" /usr/bin/python3 -I /usr/local/libexec/stack-security-1vps.py apply \
  --admin operadora --interface ens3 --ssh-port 22 \
  --admin-cidr 192.0.2.24/32 --admin-cidr 2001:db8:10::/64 \
  --web-cidr 198.51.100.0/24 --web-cidr 2001:db8:20::/64
```

A sessão precisa ser direta e nominal. O programa compara a origem observada com a lista permitida, verifica a rota, a configuração efetiva do SSH e a sintaxe do nftables. Fixa autenticação por chave e conserva a possibilidade de recuperação por chave administrativa. Redes Docker adicionais como macvlan/ipvlan, Swarm, múltiplos uplinks e conflitos nos arquivos que o kit gerencia exigem revisão. A tabela exclusiva `inet stack_security_1vps` filtra INPUT e FORWARD nas duas famílias. Uma publicação Docker `9443:443` continua bloqueada pela porta de destino **original**, mesmo após o DNAT. Conexões já estabelecidas podem sobreviver até expirar. Regras de outros firewalls continuam valendo.

O resultado `awaiting_second_ssh` abre por padrão uma janela de cinco minutos. Em outra janela da estação, abra **nova conexão TCP** com `ssh -o ControlMaster=no -o ControlPath=none -o PreferredAuthentications=publickey operadora@HOST`. Nessa conexão, execute:

```sh
sudo env SSH_CONNECTION="$SSH_CONNECTION" /usr/bin/python3 -I /usr/local/libexec/stack-security-1vps.py confirm
```

Confirmar requer um processo SSH mais novo que a aplicação, uma conexão diferente da primeira e uma entrada de chave aceita no journal local para o mesmo usuário, endereço e porta de origem. Em sistemas que encaminham o journal para outro destino sem cópia local, valide essa disponibilidade antes da janela. Sem confirmação, o timer restaura o snapshot. Uma reinicialização durante a janela aciona a recuperação pelo serviço do systemd. Para desistir imediatamente pelo console ou pela sessão preservada, use `sudo python3 -I /var/lib/stack-security-1vps/control.py rollback`. Para desfazer a última configuração **confirmada**, use `rollback --confirmed` após verificar o impacto. Mudanças manuais na tabela ou no drop-in devem ser reconciliadas antes de reaplicar. A reaplicação da mesma configuração íntegra retorna `already_confirmed`.

## Aceite e limites

Abra o site e repita os testes após reiniciar um host descartável na homologação. Verifique a origem por fora e por dentro da rede permitida, em IPv4 e IPv6 quando presentes. Use somente os hosts e as portas autorizados do inventário. Compare a rota HTTPS esperada com a rota de origem e uma porta Docker de teste publicada fora de 80/443. Registre a entrada correspondente no firewall ou a configuração aplicada para distinguir recusa de timeout por falha de conectividade.

O comando `python3 proteger.py probe --url https://app.exemplo.com/health --expect 200` valida certificado, hostname e HTTP via HEAD, usando TLS 1.2 ou superior. Para um painel que exige login, confira o status esperado de sua rota protegida (por exemplo, `--expect 401`). Não coloque credenciais, query strings, callbacks secretos nem tokens de push nesses URLs. O teste não segue redirecionamentos. Se o provedor não aceita HEAD, valide a rota pelo cliente normal e registre o resultado separadamente.

Com contas sintéticas, valide MFA ou controle equivalente em cada painel; valide no cofre a leitura autorizada e a negação para outra identidade/ambiente. Confira redação enviando unicamente um marcador fictício e procurando sua ausência nos logs. Confira certificado, acesso autorizado e recusa cruzada da API com o cliente normal. Guarde apenas identidade de teste, origem, ambiente, revisão, data e resultado. Nunca anexe senhas, cookies, eventos reais ou logs brutos. O recibo do `audit` mantém essas provas externas pendentes até serem obtidas e relacionadas pelo operador. A aprovação de segurança depende das provas operacionais de cada serviço. [Filtragem de portas do Docker](https://docs.docker.com/engine/network/firewall-iptables/) · [Referência do nftables](https://netfilter.org/projects/nftables/manpage.html)


Para consultar a nota geral de segurança em leitura, use o [checkup de segurança](../checkup-infra/references/aceite-vps.md).

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
