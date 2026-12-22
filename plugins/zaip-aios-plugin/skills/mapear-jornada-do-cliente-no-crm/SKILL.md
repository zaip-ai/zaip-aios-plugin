---
name: mapear-jornada-do-cliente-no-crm
description: "Mapeie a jornada da aquisição ao pós-venda e valide a visão 360° do cliente por conta no CRM. Confira a linha do tempo, identidade compartilhada, duplicados, permissões e fontes."
---

# Mapear a jornada do cliente no CRM

Descubra o que a equipe precisa responder ao abrir um cadastro. Por exemplo, de onde veio a pessoa, o que já combinou, quais pedidos foram pagos, o que recebeu e quem deve atendê-la agora. Sem vínculo entre esses fatos a equipe pode repetir uma abordagem ou ignorar um problema após a compra.

1. Delimite empresa, período, fuso, produtos, canais, acesso e finalidade. Leia as definições aprovadas no Brain. Consulte apenas fontes autorizadas, com identificadores pseudônimos. Na edição pública faça diagnóstico e planejamento interno em leitura.
2. Desenhe a jornada observada usando a [matriz de eventos](./assets/jornada.md). Preserve origem inicial, interações posteriores, etapa, responsável na data, próxima ação e prazos. Relacione contato, oportunidade, pedido, parcelas, estornos, entrega, suporte e renovação. Permita várias compras por cliente. Exija chaves comprovadas por empresa, sistema e objeto. Isole correspondências ambíguas.
3. Por transição, conte eventos elegíveis já vencidos, vínculos confirmados, ausentes e ambíguos. Confira a existência nos dois sistemas e meça atraso. Verifique se a lacuna decorre de acesso parcial, diferença de prazo ou falha de integração antes de propor correção.
4. Proponha uma visão única com acesso por função e links aos sistemas de origem. Evite copiar dados sensíveis para o CRM. Compare manter a ferramenta vigente com integrar Pipedrive, Kommo ou ZAIP CRM conforme histórico, IDs externos, permissões, custo e manutenção verificados em `conectar-crm`. Declare recursos desconhecidos e use exportações se necessário.

Entregue linha do tempo de exemplo, matriz de responsabilidades e prioridades por clientes afetados, risco e esforço. Para redesenhar etapas, use `estruturar-vendas-crm`. Para medir adesão, use `auditar-preenchimento-crm`. Proponha regras duráveis em `revisar-propostas-de-memoria` somente com aprovação antes do registro. Exclua cadastros individuais da memória.

## Validar a visão 360° por conta

Confirme como os sistemas vinculam os IDs locais à identidade compartilhada do cliente dentro da conta. Um e-mail igual não autoriza unir cadastros. Preserve o sistema de origem, o ID e os horários de ocorrência e recebimento. Ordene a linha do tempo pela ocorrência. Conte uma vez cada evento por conta, fonte e ID. Em conteúdo divergente para a mesma chave, separe as versões para conciliação.

Compare o que cada função pode ver na tela, nos totais, na exportação e nos links de origem. Se houver dúvida sobre dados de outras contas, [audite as fronteiras de dados](../auditar-fronteiras-dados/SKILL.md). No exemplo fictício, a equipe de suporte da conta A pode ver o cadastro e o pedido do cliente 7, sem acesso a pagamentos.

| Conta | Cliente | Fonte | Evento | Hora UTC no mesmo dia | Exibir no suporte de A |
| --- | --- | --- | --- | --- | --- |
| A | 7 | Pedidos | 1 | 10:15 | Sim |
| A | 7 | CRM | 1 | 10:00 | Sim |
| A | 7 | Pedidos | 1 | 10:15 | Não |
| A | 7 | Pagamentos | 2 | 10:20 | Não |
| B | 7 | CRM | 3 | 10:30 | Não |

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
