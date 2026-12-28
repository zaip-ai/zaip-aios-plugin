---
name: integrar-aplicacao-infra-compartilhada
description: "Integre uma aplicação de outro repositório à infraestrutura existente. Defina a divisão entre aplicação e infra, implante contêineres e comprove a continuidade dos serviços vizinhos."
---

# Integrar uma aplicação à infraestrutura compartilhada

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Localize o contrato de entrada, o projeto que controla DNS e o que publica o serviço. Reutilize o alvo. Confira os hosts vizinhos antes e depois. Para coordenar cartões de origens distintas use planejar-jornada-multirrepo.

Use para uma aplicação nova na infraestrutura existente ou para transferir uma aplicação entre infraestruturas. Se só a imagem de um serviço já integrado mudou, siga o [pipeline existente](../preparar-pipeline-github/SKILL.md). Se a infraestrutura ainda será criada, comece pelo [planejamento](../planejar-infraestrutura/SKILL.md).

Em um plano, trabalhe em leitura. Para executar, confira quais repositórios, serviços, ambientes e mudanças o pedido autoriza. Preserve a operação dos demais projetos. Um vínculo técnico com outro repositório não dá permissão para alterá-lo.

## Contrato entre os projetos

1. Localize o inventário e o procedimento de entrega vigentes. Leia as regras de cada repositório. Registre a configuração compartilhada uma vez no repositório responsável e referencie-a no produto. Separe os itens de trabalho por proprietário e relacione seus IDs.
2. Preencha o quadro abaixo para cada ambiente. Identifique a aplicação por um nome estável. Relacione um frontend externo e um banco gerenciado como dependências quando continuarem fora da VPS.

| Quem mantém | O que identificar | Como conferir |
| --- | --- | --- |
| Produto | Origem, revisão, imagem por digest ou pacote com hash, comando, API e workers, versão de esquema e migrações | Conferir origem, inventário de arquivos, compatibilidade e função principal |
| Infraestrutura | Host, revisão da configuração, projeto Compose, proxy, TLS, portas, redes, volumes, limites, usuário e política de entrega | Detectar colisões, medir folga e testar a rota sem alterar os vizinhos |
| Donos de dependências | Banco, autenticação, filas, armazenamento, chaves por ambiente, monitoramento e cópia restaurável | Conferir escopo de acesso, separação de dados, métricas e recuperação |

Defina quem controla Dockerfile, Compose e receptor segundo a implantação real. Uma entrega da aplicação não pode substituir arquivos privilegiados da infraestrutura. Cite os nomes das referências de segredos, nunca os valores. Defina a versão anterior compatível e o critério para interromper a troca antes de iniciá-la.

## Da homologação à operação

1. Registre a linha de base do serviço alvo e dos vizinhos expostos à mudança. Confira a capacidade durante a coexistência das versões. Faça a [preparação do contêiner](../preparar-container/SKILL.md) com os mesmos usuários e permissões do destino.
2. No [pipeline](../preparar-pipeline-github/SKILL.md), aplique primeiro os pré-requisitos compatíveis. Teste em beta com dados isolados. Exercite o caminho autenticado da aplicação e uma falha controlada de prontidão. Verifique que o tráfego de produção permaneceu no destino anterior.
3. Na janela autorizada, promova os mesmos bytes testados. Quando houver troca de rota, valide a candidata antes de desviar tráfego, drene requisições e jobs e evite dois agendadores para a mesma fila. Confira o novo destino e só então retire a versão antiga. Restabeleça o estado esperado do beta.
4. Se a candidata falhar, interrompa a promoção. Restaure rota, configuração e imagem anteriores conforme a compatibilidade do banco. Não descarte filas, volumes ou serviços da máquina. Uma reversão de imagem não desfaz migrações. Se o esquema for incompatível, siga a recuperação aprovada pelo responsável pelos dados.
5. [Confira o deploy](../checar-deploy-producao/SKILL.md) e [acompanhe a operação](../monitorar-infraestrutura/SKILL.md). Entregue as duas revisões, artefato, destino, horário, resultado da jornada, comparação dos vizinhos e caminho de reversão. Identifique testes locais, simulações, resultados reais e lacunas separadamente.

**Ensaio de aceite.** Em laboratório, use dois produtos com serviços chamados `api`. Atualize só o primeiro. Prove que o segundo preservou rota, dados, versão e horário de início. Rejeite uma candidata sem permissão para ler um arquivo obrigatório e comprove que a versão anterior continua atendendo. Repita após corrigir o pacote na origem.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
