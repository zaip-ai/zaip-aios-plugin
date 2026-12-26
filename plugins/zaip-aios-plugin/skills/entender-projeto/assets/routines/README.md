# Guia dos 27 modelos de rotina

**Todos os modelos vêm inativos.** Instalar ou atualizar o ZAIP-AIOS copia os arquivos que faltam e preserva os que a equipe já editou. Isso não cria agendamentos, nem mesmo pausados. Este README serve apenas para consulta.

Os links abrem as instruções completas. A frequência ao lado de cada modelo é uma sugestão no horário de São Paulo (`America/Sao_Paulo`). Os prefixos `MIN_`, `HOUR_`, `DAY_` e `WEEK_` indicam intervalos em minutos, horas, dias e semanas.

## Curadoria de reuniões e pendências

Use a primeira rotina para reunir informações e a segunda para escolher o que precisa de uma decisão humana.

| Modelo | Quando | O que entrega e até onde pode ir |
|---|---|---|
| [Revisar reuniões](DAY_review-meetings.md) | Diariamente às 18h | Verifica apenas arquivos novos ou alterados na pasta autorizada. Mostra uma prévia. Com permissão de gravação, salva URL, resumo e metadados na memória, propostas pendentes e tarefas em Rascunho. Não salva a transcrição bruta nem cria políticas. |
| [Revisar pendências](WEEK_review-pending.md) | Segunda às 9h, com um segundo dia opcional | Reúne propostas e tarefas do responsável, agrupa duplicatas e sinaliza possíveis repetições. Ordena por urgência, prazo, impacto, alinhamento, dependências e risco. Apresenta opções no chat privado, sem aplicar respostas ou alterar a fila. |

Para reuniões, confirme o uso de Work e a pasta de origem. Na ausência de um link configurado, confirme a pasta `Google Meet` na raiz do Google Drive. A leitura começa em modo manual. A recorrência depende tanto do gatilho `scheduled` quanto do agendamento autorizado. Para pendências, alinhe os dias da escala local aos do Codex ou Dot.

A pessoa responsável decide separadamente se aprova uma proposta, se ela deve virar política vigente em Context e se uma tarefa está refinada para o Backlog. **Otimizar ou arquivar o histórico exige um pedido manual.**

## Análise e preparação

Estes 15 modelos ajudam a localizar problemas, preparar entregas e organizar o trabalho. O modelo de fila pode assumir um único cartão elegível dentro das permissões do projeto.

| Modelo | Quando | O que faz |
|---|---|---|
| [Processar tarefas](MIN_process-tasks.md) | A cada 15 min | Consulta o Kanban e seleciona no máximo um cartão elegível. Exige reserva, sessão interativa e recibo. Se a fila estiver ocupada ou vazia, encerra em silêncio. |
| [Revisar oportunidades](MIN_review-opportunities.md) | A cada 30 min | Confere mudanças no CRM e prioriza um retorno vencido. Sugere a próxima pergunta e quem deve fazê-la, sem contatar o cliente. |
| [Conferir pagamentos](HOUR_check-payments.md) | A cada hora | Compara pedidos, registros financeiros e direitos de acesso. Aponta divergências novas e sugere correções, sem cobrar ou liberar acesso por mensagem. |
| [Revisar atendimento](HOUR_check-service.md) | A cada hora | Identifica conversas com risco de atraso, exclui as já atribuídas a pessoas e prepara uma resposta para a mais urgente, sem enviar. |
| [Monitorar campanhas](HOUR_monitor-campaigns.md) | A cada hora | Compara gastos, saldo e custo de aquisição. Alerta sobre falhas de medição ou risco de ultrapassar o limite, sem alterar a verba. |
| [Monitorar metas](HOUR_monitor-goals.md) | A cada 3 h | Projeta a semana com base nas vendas conciliadas. Recomenda uma intervenção se a meta estiver em risco e preserva a meta original. |
| [Revisar recuperação de vendas](HOUR_review-recovery.md) | A cada 6 h | Separa abandono de pagamento em processamento. Exclui compras recentes, descadastros e duplicatas e apresenta oportunidades agregadas, sem enviar mensagens. |
| [Analisar o resultado financeiro](DAY_review-finances.md) | Diariamente às 6h | Concilia repasses e devoluções do dia anterior por moeda e canal. Sinaliza dados ausentes e desvios de contribuição e custo de IA. |
| [Produzir conteúdo](DAY_produce-content.md) | Diariamente às 8h | Usa uma dúvida recorrente anonimizada para preencher uma lacuna do calendário. Entrega um rascunho com título, argumento, prova e chamada para ação. |
| [Preparar vídeos](DAY_produce-videos.md) | Diariamente às 10h | Transforma uma pauta aprovada em roteiro, planos de filmagem, duração e legenda. Gerar com créditos ou publicar exige autorização adicional. |
| [Revisar automações de marketing](DAY_review-marketing.md) | Diariamente às 11h | Examina entradas, saídas, descadastros, falhas e conversões. Identifica sequências em conflito e propõe um ajuste e uma forma de testá-lo. |
| [Revisar a semana da diretoria](WEEK_review-direction.md) | Segunda às 9h | Compara resultados, margem, retenção e pendências com as metas. Apresenta prioridades e decisões que cabem à direção. |
| [Planejar experimentos](WEEK_plan-experiments.md) | Terça às 9h | Desenha um teste para um gargalo mensurável, com controle, variante, distribuição, proteção e parada. Verifica conflitos sem mudar o tráfego. |
| [Revisar o produto](WEEK_review-product.md) | Quinta às 15h | Agrupa relatos de suporte e reembolsos sem identificar clientes. Propõe uma melhoria com evidência e teste de aceite e confere se já existe no Backlog. |
| [Melhorar roteiros comerciais](WEEK_improve-scripts.md) | Sexta às 14h | Analisa conversas anonimizadas e sugere como responder a uma objeção. Define como avaliar a alternativa e mantém o roteiro vigente. |

## Execução por objetivo

Estes 10 modelos podem gerar ações reais depois da autorização. Cada rodada exige meta vigente, escopo e limites aprovados. O agente escolhe uma ação permitida, verifica o resultado no destino e interrompe a rodada se houver dúvida sobre o efeito anterior.

| Modelo | Quando | Ação permitida após autorização |
|---|---|---|
| [Atender clientes](MIN_run-service.md) | A cada 30 min | Responde a uma entrada pendente pelo canal oficial, preserva o atendimento humano e confere o registro da resposta. |
| [Verificar o funil](HOUR_run-funnel.md) | A cada hora | Localiza a primeira divergência até a entrega, aplica a correção autorizada e confirma a recuperação de todo o fluxo. |
| [Fazer retorno comercial](HOUR_run-followup.md) | A cada 3 h em dias úteis | Retoma um compromisso vencido após conferir histórico, consentimento, frequência e mensagem permitida. Verifica o registro após o contato. |
| [Otimizar mídia](HOUR_run-ads.md) | A cada 4 h | Confere atribuição e limites da conta, aplica apenas a medida de contenção autorizada e verifica o estado do anúncio. |
| [Gerir campanha](HOUR_run-campaign.md) | A cada 4 h | Avalia dependências e ganho adicional, atualiza a campanha e distribui a próxima ação aprovada, sem iniciar gastos por conta própria. |
| [Recuperar vendas](HOUR_run-recovery.md) | A cada 6 h | Confere novamente o pedido e trata uma oportunidade elegível. Interrompe a sequência em caso de compra, recusa ou dúvida. |
| [Publicar conteúdo](DAY_run-editorial.md) | Diariamente às 9h | Valida direitos, marca, linguagem e conta, publica uma peça aprovada do calendário e confere o link e a visibilidade. |
| [Identificar oportunidades de receita](WEEK_run-discovery.md) | Segunda às 11h | Classifica canais e ativos, registra uma hipótese com impacto estimado e prepara a próxima validação dentro do orçamento. |
| [Conduzir teste de conversão](WEEK_run-cro.md) | Terça às 10h | Executa uma etapa de um teste aprovado, verifica a distribuição dos participantes e preserva o controle enquanto faltarem dados. |
| [Otimizar vídeo publicado](WEEK_run-video.md) | Quinta às 10h | Compara grupos de espectadores, testa uma alteração editorial autorizada e acompanha retenção e conversão. |

## Como solicitar uma rotina

1. Escolha um modelo e descreva a conta ou pasta, o resultado, os limites e o destino. Para ver uma prévia, peça “Mostre como ficaria a revisão das reuniões, sem gravar nem agendar”.
2. Para ativar, faça um pedido específico, como “Agende a revisão de pendências às segundas, às 9h de São Paulo, só para mim no Codex”. Pedir uma consulta pontual ou configurar o Drive mantém a recorrência desligada.
3. O agente prepara uma definição independente com nome e ID próprios. Para execução por objetivo, use `ativar-operacao-autonoma` e confira a prévia, as permissões e as condições de parada. O modelo original permanece inativo.
4. Confira a confirmação do agendador, incluindo frequência, fuso e destino. Para interromper, identifique a rotina pelo nome ou ID e peça a pausa. Editar o arquivo em disco não altera o agendamento por si só.
