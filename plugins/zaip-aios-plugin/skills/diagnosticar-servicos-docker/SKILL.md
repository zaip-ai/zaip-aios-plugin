---
name: diagnosticar-servicos-docker
description: "Investigue containers ausentes, reinícios, consumo, portas e dependências em Docker ou Compose sem alterar a stack."
---

# Diagnosticar serviços Docker

1. Confirme contexto Docker, host, projeto Compose, perfis, ambiente, modo ativo ou reserva e janela de operação. Compare serviços esperados com docker compose ps --all ou docker ps -a limitado ao projeto. Uma réplica parada pode ser intencional.
2. Para o serviço afetado, confira imagem e digest, estado, health, código de saída, OOMKilled e reinícios com campos seletivos de inspect. Use docker stats --no-stream para a amostra. Compare com histórico, limites, disco, inodes e eventos no intervalo. Nunca exporte inspect completo, ambiente ou Compose interpolado.
3. Siga dependências na rede correta. Verifique resolução interna, porta do processo, volume e permissão, readiness, proxy e endereço externo. Compare logs sanitizados por intervalo e limite de linhas. Diferencie serviço rodando, saudável e funcional.
4. Entregue hipótese, prova e menor intervenção. Não use down, prune, reinício global ou remoção de volume. Só com autorização específica atue no serviço pelo controlador responsável. Reconfira saúde, versão, filas e vizinhos.

[Compose ps](https://docs.docker.com/reference/cli/docker/compose/ps/)

**Use quando pedirem** “Analise o status dos serviços Docker”. Para tendências históricas consulte consultar-metricas-grafana.
