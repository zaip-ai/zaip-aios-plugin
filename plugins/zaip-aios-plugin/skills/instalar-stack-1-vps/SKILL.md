---
name: instalar-stack-1-vps
description: "Instale uma stack em uma VPS nova ou contratada. Gere a infraestrutura Hostinger com exemplos privados, homologação e produção, cofre, filas, monitoramento e releases por digest em um único servidor."
---

# Instalar a stack em uma VPS

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Antes de provisionar, confira preparar-vps-hostinger e separar-ambientes-infra. Em máquina compartilhada com serviços existentes use implantar-backend-hostinger para adicionar somente o serviço. Confira regras de infraestrutura do projeto antes de qualquer deploy.

Use esta entrada para “subir VPS”, “instalar Hostinger”, começar um projeto ou adotar uma máquina existente. Confira domínio, responsável, serviços escolhidos, estado existente, cópia recuperável e endereços administrativos antes de propor efeitos no host. A geração deste kit requer apenas Python 3.11+ e funciona offline. A instalação no host, criação de recursos em nuvem ou mudança de DNS exige a autorização correspondente.

Copie [a configuração de exemplo](assets/config.example.json), substitua o domínio e execute o [gerador](scripts/gerar.py) com o caminho do JSON e um diretório de destino. Exemplo: `python scripts/gerar.py configuracao.json infra`, a partir da pasta desta skill. Com `profile: single`, informe `domain`, opcionalmente `project`, seções `features`, `images` com digests, `edge`, `supabase` e `vps.ip`. As features disponíveis são `monitoring`, `vault`, `queues`, `bull_board`, `example` e `cadvisor`. Use configurações sintéticas nos ensaios.

Neste perfil, produção e os serviços compartilhados ficam ativos. O beta começa desligado e volta a esse estado após reiniciar a máquina. Para homologar, abra uma janela com `sudo python3 bootstrap.py beta on` e encerre-a com `sudo python3 bootstrap.py beta off`. Todos os contêineres de beta, inclusive aplicações, workers, Redis e Bull Board, dividem **1 vCPU e 2 GiB**. O host começa a reduzir o uso de memória do grupo em **1,5 GiB**. As aplicações e workers de produção podem usar até 4 vCPUs, conforme a capacidade disponível no host. Para beta contínuo, use o [perfil de duas VPS](../instalar-stack-2-vps/SKILL.md).

Abra `infra/OPERACAO.md`, revise o inventário e confirme uma segunda geração sem diferenças. Execute **proteger-stack-1-vps** antes de abrir qualquer rota. O kit incorpora os renderizadores de **configurar-dominios-da-stack** e **configurar-supabase-por-ambiente** e os materiais de proteção e de **ensaiar-restauracao-da-stack** quando presentes no pacote. Para a release por GitHub e o frontend Pages, siga o procedimento da skill **preparar-pipeline-github**. Na adoção, mantenha callback, fila e aplicação existentes até qualificar e aprovar sua migração.

Registre separadamente geração local, execução Docker, login nos painéis, release instalada, verificação do canal e restauração comprovada. Indique o que depende do operador, provedor ou laboratório.

Com filas habilitadas, o template inclui o [Bull Board](../configurar-bull-board/SKILL.md). Selecione as filas de cada ambiente, confira o acesso de operador em `filas.<domínio>/beta/` e `/prod/` e valide a leitura de um job sintético.

Para conferir uma instalação existente, peça **checkup VPS1**. Use a [rubrica do perfil](../checkup-infra/references/aceite-vps.md) e apresente a nota e as provas pendentes.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
