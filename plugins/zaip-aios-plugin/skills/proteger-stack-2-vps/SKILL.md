---
name: proteger-stack-2-vps
description: "Proteja dois nós Linux de um ambiente ativo e reserva com identidades SSH individuais, WireGuard, controle do tráfego Docker e revogação. Valide as duas direções, a recuperação e o isolamento entre os hosts."
---

# Proteger dois nós Linux

Use com [instalar-stack-2-vps](../instalar-stack-2-vps/SKILL.md) e [proteger-stack-1-vps](../proteger-stack-1-vps/SKILL.md). O controlador [pair.py](scripts/pair.py) funciona no Linux com Python 3.10+, systemd, nftables, iproute2, iputils-ping, OpenSSH e wireguard-tools. O kernel precisa suportar WireGuard. Ao gerar o projeto em `infra`, cada nó recebe o controlador em `infra/nodes/A/security/pair/pair.py` ou `infra/nodes/B/security/pair/pair.py`, ao lado de `pair-security.json`. Nos comandos abaixo, use esse JSON como `config.json`.

## Preparar os nós

Defina um administrador e uma chave SSH exclusivos para cada máquina e confira as impressões digitais das chaves públicas do operador e de cada servidor por um canal administrativo independente. Mantenha a entrada de administração e o console de recuperação alcançáveis durante a implantação. Em cada nó, aplique e confirme o perfil de uma VPS aberto por uma segunda conexão SSH nominal. Fixe as chaves de host na estação e habilite `StrictHostKeyChecking=yes`.

Use o [exemplo de configuração dual](../instalar-stack-2-vps/assets/config.example.json). Cada entrada de `nodes` define `ssh_user`, `external_interface`, `tunnel_endpoint` (endereço IP fixo do transporte) e `private_ip` (endereço IPv4 privado dentro do túnel). Pode acrescentar `private_ipv6` ULA em **ambos** os nós. Escolha endereços que não conflitem com redes da aplicação, Docker, rede local ou VPN. O link usa apenas o /32 e o /128 do vizinho.

Se os pacotes do WireGuard usam a interface pública, acrescente ao `plan` e ao `apply` da proteção de uma VPS `--tunnel-peer IP_DE_TRANSPORTE_DO_OUTRO_NO --tunnel-port 51820`. Repita a confirmação do SSH. Se houver uma segunda NIC exclusiva para o enlace, declare-a em `underlay_interface`; o filtro reserva essa NIC para WireGuard com o vizinho fixado e descoberta de vizinhos IPv6. Os demais serviços usam a interface administrativa ou o túnel. Evite escolher para esse fim a interface usada para SSH, armazenamento ou monitoramento em texto claro.

A porta `pair_security.udp_port` tem padrão 51820. `pair_security.tcp_ports` tem padrão vazio. Acrescente apenas portas TCP de serviços que o vizinho precisa consultar pelo túnel. O filtro do Docker confere o IP e a porta **publicados** antes da tradução de destino. O túnel aceita diagnóstico por ICMP entre os dois endereços.

## Trocar identidades e configurar

Em cada servidor, instale a mesma versão revisada do script e a configuração pública. Crie os diretórios de destino como root. O controlador verifica a propriedade dos arquivos e dos diretórios ancestrais usados para aplicar mudanças.

```sh
sudo install -D -o root -g root -m 0755 pair.py /usr/local/libexec/stack-pair.py
sudo install -d -o root -g root -m 0700 /etc/stack-pair/identities
sudo install -o root -g root -m 0600 config.json /etc/stack-pair/config.json
python3 pair.py plan --config config.json --node A
```

Na estação, obtenha a impressão digital com `ssh-keygen -E sha256 -lf CHAVE_PUBLICA_DO_OPERADOR`. Execute o primeiro comando abaixo por uma sessão SSH verificada de A. Repita para B com seu administrador e impressão digital. A saída contém somente campos públicos. Guarde cada saída na estação como `A.json` ou `B.json`. Confira `host_key`, `ssh_key` e os rótulos antes de distribuir **ambos** os recibos aos dois servidores pelo canal de gestão verificado. Instale-os usando `sudo install -o root -g root -m 0600 A.json B.json /etc/stack-pair/identities/`. As chaves privadas do túnel são geradas no próprio nó e ficam em `/var/lib/stack-security-pair/wireguard.key`, com modo 0600.

```sh
sudo python3 -I /usr/local/libexec/stack-pair.py keygen --node A \
  --admin-user operacaoa --admin-key-fingerprint 'SHA256:IMPRESSAO_DA_CHAVE_PUBLICA'
sudo python3 -I /usr/local/libexec/stack-pair.py apply --config /etc/stack-pair/config.json \
  --identity-dir /etc/stack-pair/identities --node A
```

Aplique no B com `--node B`. Em **cada nó**, execute `sudo python3 -I /usr/local/libexec/stack-pair.py verify`. Exija dois resultados `authenticated_peer_reachable`. A verificação compara firewall, endereços e rotas, exige um único vizinho com a chave esperada, handshake recente e resposta pelo túnel em cada família configurada. Registre data, SHA-256 do script, nó e resultado. Uma segunda aplicação íntegra retorna `already_configured`. O systemd restaura o estado registrado na próxima inicialização.

Para trocar a versão instalada, guarde uma cópia protegida do controlador anterior, confirme a origem e a soma do novo script e abra a janela para o enlace. Suspenda o nó com a versão anterior. Instale a versão revisada como root tanto em `/usr/local/libexec/stack-pair.py` (0755) como em `/var/lib/stack-security-pair/control.py` (0600), aplique e verifique nos dois lados. Repita no segundo nó. Se a revisão exigir reversão, repita o procedimento com a versão anterior e sua configuração correspondente.

## Partição, revogação e retorno

Use o canal de administração independente para `sudo python3 -I /usr/local/libexec/stack-pair.py suspend`. O nó retira a interface e bloqueia o enlace até a reaplicação. Confirme em ambos que `verify` acusa indisponibilidade. Para reabrir, aplique a mesma configuração no nó suspenso e valide nas duas direções. Uma falha de enlace mantém a decisão de escritor com o procedimento de fencing da stack.

Se uma chave do túnel estiver comprometida, execute `revoke` no nó que confiava nela. O bloqueio da chave sobrevive ao boot. Para renovar o par bilateralmente, revogue nos dois nós, execute `rotate-key` em cada um com os mesmos argumentos nominais de `keygen`, confira e distribua os dois novos recibos, reaplique e valide. Se o SSH também tiver sido comprometido, use o console independente para retirar a autorização afetada, investigar o nó e reestabelecer identidades confiáveis antes de uma nova matrícula. Inclua o estado e as chaves locais na recuperação protegida de cada nó; restaurar um snapshot anterior a uma revogação exige repor a revogação antes de conectar a rede.

Em um ambiente descartável, valide também uma chave pública de teste diferente da chave real do vizinho. A verificação deve falhar nas duas direções. Restaure o recibo conferido, repita a verificação e ensaie uma aplicação real permitida e outra porta fechada. Use serviços sintéticos com resposta conhecida. Centralize recibos contendo apenas resultados e impressões digitais públicas.

Para consultar a nota geral de segurança em leitura, use o [checkup de segurança](../checkup-infra/references/aceite-vps.md).

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
