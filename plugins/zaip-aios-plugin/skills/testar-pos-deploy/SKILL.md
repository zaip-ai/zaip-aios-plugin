---
name: testar-pos-deploy
description: "Execute testes automatizados pós-deploy nas jornadas publicadas e compare erros, resultados e latência com a versão anterior."
---

# Testar jornadas após o deploy

Para apenas confirmar a versão ativa, use [checar o deploy](../checar-deploy-producao/SKILL.md). Para testar jornadas, identifique ambiente, região, versão esperada e observada, janela do rollout e grupo de usuários. Se o destino ou a versão divergir, interrompa e relate o alcance observado.

1. Obtenha a referência anterior e critérios de parada do projeto. Use a mesma jornada, população, janela comparável e definição de erro. Em implantação gradual separe por versão. Sem referência, descreva o estado atual e marque a comparação pendente.
2. Inspecione os testes do projeto e os destinos de cada integração. Em homologação, use dados fictícios e simuladores. Em produção execute apenas sondas autorizadas de baixo volume e leitura segura. Uma jornada que grava, envia, cobra ou gera custo exige autorização para os efeitos, conta sintética e limpeza combinada. Na dúvida, faça a parte segura e registre a lacuna.
3. Execute a suíte automatizada aprovada. Confira conteúdo, contrato, navegação e efeito final, inclusive processamento assíncrono. Uma página de erro com HTTP 200 deve falhar. Registre o comando sem credenciais e o ID sanitizado da execução. Separe execução manual, simulação e resultado real.
4. Compare sucessos, erros por tentativa, latência p95 e filas com o período de referência. Informe amostra e limites. Trate ausência de tráfego ou telemetria como inconclusiva.

Interrompa ao primeiro efeito inesperado ou gatilho crítico. Entregue evidências por jornada, versão e ambiente. Indique [análise de incidente](../analisar-incidente-producao/SKILL.md) e [plano de reversão](../planejar-reversao-release/SKILL.md) quando necessário. Não republique nem reverta automaticamente.

Para uma conta ou usuário demo, use [preparar demonstração](../preparar-demonstracao-sistema/SKILL.md). Reuse o cadastro e o login existentes. Se a modalidade estiver incerta, esclareça antes de alterar dados ou criar infraestrutura.
