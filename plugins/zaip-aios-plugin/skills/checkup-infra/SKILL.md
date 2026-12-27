---
name: checkup-infra
description: "Execute checkup VPS1 (uma VPS), checkup VPS2 (ativo e reserva) ou checkup de segurança geral. Pontue o perfil de 0 a 100 e a segurança de 0 a 10."
---

# Check-up da instalação de infraestrutura

Comece pelo sintoma no ambiente solicitado. Confira versão ativa e janela de operação. Compare DNS, IPv4 e IPv6, TLS, proxy, política de acesso e saúde da aplicação nessa ordem, parando na primeira divergência. Diferencie painel de API. Use só métricas e trechos sanitizados do intervalo, sem despejar logs ou ampliar acesso.

Para **checkup VPS1**, use o [relatório por perfil](./references/aceite-vps.md) com `--perfil single`. Para **checkup VPS2**, use `--perfil dual`. Para **checkup de segurança**, identifique a topologia pelo inventário e acrescente `--somente-seguranca`. Se VPS1 ou VPS2 for o nome de uma máquina em vez de uma topologia, confirme o escopo. Apresente `nota_perfil`, os pontos perdidos e a pergunta de `pergunta_correcao` sempre que houver pendências do perfil. Aguarde a resposta antes de alterar recursos. Um ponto estrutural de segurança pode exigir mudança de arquitetura.

Para uma consulta apenas da rubrica básica, use o avaliador abaixo.

Identifique ambiente e revisão implantada. Em leitura, obtenha os resultados pelos conectores, CI e sistemas proprietários do ambiente. Confira identidade, origem, horário e resultado de cada prova antes de normalizar os dados. O [avaliador](./scripts/avaliar.py) calcula dez critérios de dez pontos. Rode `python scripts/avaliar.py --listar` para ler os sinais exigidos. Um critério incompleto vale zero. Somente 100/100 aprova a instalação para o ambiente, a revisão e a janela declarados.

Agrupe os recibos em um diretório. Cada arquivo `<criterio>.json` contém `ambiente`, `revisao`, `observado_em` (ISO com fuso), `fonte` (ID verificável do run ou consulta), `sinais` (objeto com os nomes listados e valores booleanos). Defina cada sinal como verdadeiro somente após conferir a prova indicada. Gere os recibos a partir do ambiente, preserve a evidência de origem e examine amostras no sistema proprietário. O cálculo local verifica os registros apresentados. Sua autenticidade exige acesso de leitura às fontes.

Execute `python scripts/avaliar.py PASTA --ambiente producao --revisao COMMIT --horas 24`. A janela cobre a coleta e a verificação atual dos comprovantes. Para restauração, confirme se o último ensaio segue a política de recuperação da equipe. Anote a data real do ensaio. O auditor confere a cobertura dos serviços declarados, inclusive API, workers e MCP quando existentes. Um alvo obrigatório sem evidência fica pendente. Informe nota, critérios pendentes, origem e próxima ação. Novos ambientes podem ter seus próprios limites acordados para capacidade e recuperação. Encerre a consulta com o relatório. Corrija recursos apenas quando o pedido cobrir essa mudança.

Inclua no recibo `arquivo_prova` (nome de arquivo diretamente em `provas/`) e `sha256_prova` (SHA-256 hexadecimal dos bytes originais). Use exportações minimizadas do comando, CI, sonda ou ensaio de restauração; confira que cada uma demonstra os sinais alegados. A integridade por hash permite reencontrar a mesma prova; o agente verifica quem a produziu. Código de saída 0 indica 100 pontos, 2 indica recibos incompletos ou entrada inválida.

Para relatar a nota original da instalação, os achados de segurança e os tempos de continuidade por perfil, use o [relatório complementar](./references/aceite-vps.md).

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
