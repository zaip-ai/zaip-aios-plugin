---
name: instalar-stack-2-vps
description: "Instale produção com duas VPS em topologia de ativo e contingência. Prepare uma segunda máquina sem escritores, valide capacidade e redes e ensaie a promoção e a volta com autoridade independente."
---

# Instalar a stack em duas VPS

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Confira as duas identidades e o plano de continuidade em preparar-vps-hostinger. Nó reserva e ambiente de homologação têm papéis distintos. Confirme que só o ativo escreve e consome jobs antes de publicar.

Use para “montar uma VPS de reserva”, recuperar o backend se a máquina ativa falhar ou distribuir uma cópia recuperável dos serviços. Confirme o acesso administrativo a dois hosts, a autoridade externa que pode isolar cada nó e o destino cifrado da cópia. Registre se as máquinas dividem infraestrutura física ou provedor. Use o perfil de uma VPS para quem precisa apenas de dois ambientes no mesmo host.

Comece pelo [exemplo de configuração](assets/config.example.json). Execute `python scripts/gerar.py CONFIG DESTINO` a partir desta skill. A saída inclui `nodes/A`, `nodes/B`, o controlador e os materiais do perfil single, usando a mesma receita de imagem e os mesmos nomes lógicos de volumes. O gerador é local e recusa conflitos com customizações.

Produção e beta ficam ativos juntos no nó autorizado. Dimensione **cada VPS** para a carga simultânea das duas stacks e para a restauração. A outra VPS permanece em reserva, com os consumidores parados. Na promoção, o novo ativo assume também o beta. As janelas manuais de homologação pertencem ao perfil de uma VPS.

Leia [o procedimento dos nós](assets/PAIR.md). Use **proteger-stack-2-vps** nos hosts, **ensaiar-restauracao-da-stack** para autenticar o ponto de recuperação e **promover-vps-de-contingencia** a partir de um controlador independente. Valide operação normal, perda do primário, partição, tentativa de voltar com identidade antiga, recuperação de filas e retorno controlado. Informe RPO e RTO a partir dos horários observados. Diferencie evidência de laboratório, do provedor contratado e de produção.

No perfil com filas, o [Bull Board](../configurar-bull-board/SKILL.md) acompanha o nó que detém a concessão ativa. Confira pelo mesmo `filas.<domínio>` o ambiente, o estado das filas recuperadas e o bloqueio do nó antigo após a troca.

Para conferir uma instalação existente, peça **checkup VPS2**. Use a [rubrica do perfil](../checkup-infra/references/aceite-vps.md) e apresente a nota e as provas pendentes.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
