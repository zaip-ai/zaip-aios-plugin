# Linha do tempo e mapa de integração

Preencha uma linha por evento. Acrescente data do fato, data de chegada, ID único do evento, empresa, sistema de origem, destino, responsável naquele instante, prazo combinado e prova de leitura no destino. Marque como desconhecido o que a exportação omitir.

| Evento fictício | Vínculo | Fonte de referência | O que verificar no atendimento |
| --- | --- | --- | --- |
| Primeiro contato | C1, campanha A | Formulário | Canal, origem e preferências de contato preservados |
| Oportunidade ganha | C1, O1, P1 | CRM | V1 conduziu a primeira compra |
| Pagamento em duas parcelas | P1, R1 e R2 | Financeiro | Uma compra com dois recebimentos |
| Troca de carteira | C1, V1 para V2 | CRM | Data da troca e próximo compromisso |
| Recompra | C1, O2, P2 | CRM | V2 conduz a segunda compra sem apagar O1 |
| Chamado de entrega | P2, T1 | Suporte | Estado, responsável e prazo visíveis a quem atende |

Confirme um contato, duas vendas distintas e dois recebimentos ligados apenas a P1. O pagamento de P2 segue desconhecido. Repetir R2 mantém o mesmo resultado. Se o destino exibir só V2, busque o histórico antes de atribuir P1.

Para cada integração, documente evento disparador, campos mínimos, direção, chave de repetição, tratamento de exclusão ou correção, prazo, reconciliação e responsável. Compare quantos eventos chegaram com quantos deveriam ter chegado até o corte.
