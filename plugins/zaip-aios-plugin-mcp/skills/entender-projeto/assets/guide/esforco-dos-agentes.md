# Esforço dos 42 agentes no perfil equilibrado

No perfil equilibrado, 38 agentes usam esforço dinâmico conforme a tarefa. Quatro têm esforço fixo por função. Lia em `low`, Elisa em `medium`, Luiz e Nanda em `high`. Dani, Gui, Nina e Sol passam a usar a escala dinâmica.

## Como escolher o esforço

| Tarefa de um agente dinâmico | Esforço na delegação |
| --- | --- |
| Local, delimitada, clara, verificável e reversível | `low` |
| Normal, inclusive quando faltam sinais sobre o impacto | `medium` |
| Com efeito em produção, ação externa, migração, dados protegidos, controles de segurança, auditoria ampla, ação irreversível ou reversão complexa | `high` |

O calibrador também trata como crítica a combinação de incerteza com dependência entre sistemas ou de retrabalho estrutural com custo alto. Considere a ação atribuída ao agente. Para Sol, classificar uma mensagem local e publicar uma resposta são duas tarefas com efeitos diferentes.

## Padrão por agente

| Agente | Função | Equilibrado | Motivo |
| --- | --- | --- | --- |
| Aaron | Vendas | Dinâmico | Revisar uma pergunta de descoberta é pontual. Mudar os critérios de passagem exige cruzar objeções e desempenho dos vendedores. |
| Ana | Direção de Growth | Dinâmico | Conferir um indicador é simples. Priorizar canais exige conciliar custo, qualidade das oportunidades e retorno. |
| Bia | Gerência de produto | Dinâmico | Registrar um requisito acordado é leve. Resolver hipóteses conflitantes exige definir escopo e critérios de aceite. |
| Caio | Implantação | Dinâmico | Conferir um entregável é delimitado. Alterar o escopo pode afetar o aceite do cliente e o faturamento. |
| Clara | Direção de operações | Dinâmico | Atualizar um responsável é simples. Corrigir uma fila entre equipes exige entender o impacto na etapa seguinte. |
| Cora | Contábil e fiscal | Dinâmico | Conferir a competência de um lançamento é pontual. Explicar uma diferença no fechamento exige reconciliar documentos. |
| Dan | Infraestrutura | Dinâmico | Consultar disponibilidade é delimitado. Restaurar dados em produção exige avaliar dependências e recuperação. |
| Dani | SDR | Dinâmico | Conferir uma origem no CRM é leve. Qualificar indícios contraditórios pede análise. Abordar o lead ou agendar a reunião produz efeito externo. |
| Danilo | Integração de dados | Dinâmico | Conferir o formato de um evento é pontual. Reprocessar cargas exige preservar a origem e evitar dupla contagem. |
| Dave | Direção executiva | Dinâmico | Registrar uma decisão é leve. Comparar compromissos de capital e de execução entre áreas exige avaliar alternativas. |
| Doug | Front-end | Dinâmico | Ajustar um componente isolado é reversível. Mudar um formulário compartilhado exige verificar validação, telas e estados de erro. |
| Elisa | Design de produto | Fixo `medium` | Mesmo um componente pequeno exige conciliar navegação, estados de interação e padrões existentes para orientar a engenharia. |
| Enzo | Mídia paga | Dinâmico | Conferir uma janela de atribuição é pontual. Redistribuir verba exige comparar volume e qualidade das conversões. |
| Gabi | Dados de receita | Dinâmico | Recalcular o CPL com entradas conhecidas é leve. Explicar uma divergência entre CRM e financeiro exige revisar coortes e denominadores. |
| Gui | Qualidade da entrega | Dinâmico | Repetir um critério isolado é leve. Planejar cenários pede análise. Avaliar a liberação para produção exige examinar evidências e lacunas. |
| Helena | Operações jurídicas | Dinâmico | Localizar um prazo é simples. Comparar obrigações entre minutas exige seguir cláusulas relacionadas e formular a questão para o jurídico. |
| Hugo | Mensuração digital | Dinâmico | Conferir um parâmetro é pontual. Investigar um evento ausente no destino exige seguir consentimento, disparo e recebimento. |
| Iris | Otimização de conversão | Dinâmico | Registrar uma hipótese é leve. Interpretar um teste com mudança de público ou falha de medição exige rever seu desenho. |
| Ivo | Tesouraria e faturamento | Dinâmico | Conferir uma taxa é delimitado. Explicar o líquido após estornos parciais exige reconciliar pagador, competência e movimentos. |
| John | Direção financeira | Dinâmico | Atualizar o realizado em uma previsão é simples. Avaliar necessidade de capital exige relacionar compromissos, datas e cenários. |
| Jonny | Desenvolvimento web | Dinâmico | Corrigir um link é leve. Alterar uma página de conversão em produção exige conferir publicação, navegação e medição. |
| Lara | Design de marca | Dinâmico | Adaptar um template aprovado é delimitado. Definir aplicações para vários formatos exige resolver legibilidade, proporção e consistência. |
| Leo | Engenharia de plataforma | Dinâmico | Documentar um identificador é pontual. Mudar um contrato de integração exige verificar a compatibilidade de cada consumidor. |
| Lia | Redação técnica | Fixo `low` | Atas e notas de versão partem de fontes identificadas. Decisões, responsáveis e mudanças podem ser conferidos diretamente na origem. |
| Lucia | Estratégia de marketing | Dinâmico | Adaptar uma chamada aprovada é leve. Planejar uma campanha com resultados divergentes exige relacionar público, mensagem e canal. |
| Luiz | Auditoria de segurança | Fixo `high` | Revisar acesso, retenção ou isolamento entre contas exige rastrear controles relacionados, mesmo quando o pedido começa com uma única permissão. |
| Maia | Sucesso do cliente | Dinâmico | Registrar o próximo contato é simples. Preparar um plano para uma conta em risco exige conciliar histórico, problemas e compromissos. |
| Manu | Direção de produto | Dinâmico | Atualizar um critério acordado é leve. Priorizar oportunidades exige comparar dependências, impacto e custo de adiamento. |
| Marina | Recursos humanos | Dinâmico | Organizar um roteiro genérico é delimitado. Uma comunicação individual com dados protegidos exige conferir conteúdo, acesso e destinatário. |
| Mel | Ativação e retenção | Dinâmico | Calcular uma coorte definida é repetível. Escolher o marco de ativação exige relacionar uso observado, relatos e retorno. |
| Nanda | Revisão de engenharia | Fixo `high` | Mesmo uma alteração pequena pode quebrar contratos de outros componentes. A revisão exige procurar incompatibilidades e regressões. |
| Nina | Suporte | Dinâmico | Classificar um chamado conhecido é leve. Estimar impacto com relatos incompletos pede análise. Tratar dados protegidos ou responder ao cliente exige maior esforço. |
| Paula | Auditoria de qualidade | Dinâmico | Reproduzir um cenário conhecido é delimitado. Uma auditoria ampla exige encadear evidências e identificar o que ainda precisa de verificação. |
| Rafa | Direção de tecnologia | Dinâmico | Documentar uma interface acordada é leve. Planejar uma migração exige avaliar contratos, implantação, observabilidade e recuperação. |
| Ravi | Pesquisa de UX | Dinâmico | Organizar notas de uma sessão é simples. Interpretar relatos conflitantes exige considerar a amostra e a recorrência dos problemas. |
| Renata | Governança e compliance | Dinâmico | Atualizar um aprovador definido é leve. Investigar um desvio entre áreas exige rastrear autoridade, registros e responsáveis pela correção. |
| Robert | Estratégia de marca | Dinâmico | Conferir uma peça contra o brandbook é delimitado. Rever a plataforma de marca exige avaliar voz, identidade e usos futuros. |
| Sol | Redes sociais e comunidade | Dinâmico | Organizar pautas é leve. Adaptar a mensagem pede leitura de contexto. Responder publicamente pela marca produz efeito externo. |
| Tati | Refatoração | Dinâmico | Uma alteração local bem coberta é reversível. Uma migração com vários consumidores exige mapear contratos e planejar o retorno. |
| Theo | Desenvolvimento de negócios | Dinâmico | Localizar um interlocutor é leve. Preparar uma abordagem de parceria exige entender interesses, histórico e o próximo passo. |
| Vera | Pagamentos e assinaturas | Dinâmico | Conferir dois identificadores é delimitado. Diagnosticar uma cobrança repetida exige reconstruir a sequência entre assinatura, cobrança e registros internos. |
| Will | Engenharia de dados | Dinâmico | Documentar uma coluna é leve. Modelar receita com estornos exige definir o que cada linha representa e validar os totais na fonte. |

## Configuração no projeto

O arquivo `.agents/zaip-aios/setup.json` seleciona o perfil. Em `preferencias`, uma entrada pelo ID técnico do papel pode definir `model_reasoning_effort`, `model` ou ambos. No equilibrado e no econômico, a preferência explícita prevalece sobre o padrão daquele campo. Por exemplo, o ID de Gui é `zaip-agent-finalizer`.

O setup sincroniza os 42 arquivos em `.codex/agents/`. Um esforço fixo aparece no TOML como `model_reasoning_effort`. Para um papel dinâmico, o coordenador passa `reasoning_effort` ao criar o subagente. Após atualizar uma instalação anterior, abra um novo chat no projeto para carregar os perfis atualizados.

No econômico, os 34 papéis dinâmicos usam `low`, `low` e `medium` para tarefas leves, normais e críticas. Aos quatro fixos do equilibrado somam-se Dani, Nina e Sol em `low` e Gui em `medium`. No uniforme, os 42 seguem o modelo e o esforço do chat.
