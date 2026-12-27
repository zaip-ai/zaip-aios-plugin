---
name: analisar-filas
description: "Investigue backlog, latência, falhas, retries e estado dos workers em leitura."
---

# Analisar filas e tentativas

1. Delimite ambiente, conta, fila, janela com fuso e versão. Identifique o motor, prefixo, dono do consumidor e se deve estar habilitado. Comece por contadores agregados do monitor e do ledger. Use Bull Board no modo de leitura. Não extraia payloads.
2. Compare duas amostras no mesmo intervalo. Separe aguardando, ativo, atrasado, pausado, dependente, falho, concluído e DLQ. Confira o job elegível mais antigo, entradas e conclusões por minuto, tentativas consumidas e próximo horário. Estime tempo para drenar apenas com vazão líquida positiva e estável.
3. Correlacione falhas com classe de erro, revisão, heartbeat, limites do provedor, tempo de processamento, Redis, memória e saturação. Confira lacuna de monitoramento. Conexão sem worker de negócio, fila vazia e amostra ausente são situações distintas.
4. Entregue por fila o sinal, hipótese, prova, risco, responsável e menor ação. Falha persistente vai para configurar-dlq, travamento para destravar-fila e reenvio individual para reagendar-retry-manual. Diagnóstico não executa ações.

**Use quando pedirem** “Analise os retries e o atraso das filas”. Para definir novas tentativas use configurar-retries-filas.
