---
name: planejar-reversao-release
description: "Prepare um plano de rollback da release com gatilhos e recuperação conjunta de código, configurações, banco e filas, sem executar a reversão."
---

# Planejar reversão de uma versão

Identifique versão atual, última versão conhecida como boa, artefatos recuperáveis, ambiente, janela, responsável por decidir e operador autorizado. Descreva qual desvio justifica interromper a expansão, reverter ou corrigir para frente. Use os limites do serviço e marque os que faltarem.

1. Compare código, configurações, segredos por referência, flags, esquema, dados já gravados, caches, contratos e mensagens em trânsito. Verifique leitores antigos com gravações novas. Mapeie integrações com efeitos irreversíveis e consumidores que não podem parar.
2. Para cada etapa anote pré-condição, ação proposta, operador, tempo, prova de sucesso e condição de parada. Ordene a contenção de novas entradas, tratamento de mensagens pendentes, troca de componentes compatíveis e retomada gradual conforme as dependências. Evite reprocessar cobranças ou notificações.
3. Se a versão anterior não entende os dados novos, bloqueie a troca direta. Planeje uma ponte compatível ou correção para frente. [Valide a migração](../validar-migracao-banco/SKILL.md) e estime o que seria perdido ao restaurar uma cópia. Preserve as gravações posteriores e defina reconciliação.
4. Ensaie em ambiente descartável com dados sintéticos. Compare tempo de recuperação e perda de dados com os limites aprovados. Confira versão, jornadas, filas, integridade e erros com [testes pós-deploy](../testar-pos-deploy/SKILL.md).

Entregue a sequência, alternativas, dependências e pontos sem retorno. Identifique etapas não ensaiadas. Planejar não autoriza parar serviços, mudar flags, restaurar backups ou executar rollback em ambiente real.
