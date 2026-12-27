---
name: consolidar-analises
description: "Compare duas ou mais análises sem contar fontes repetidas como evidências independentes."
---

# Consolidar análises

Envie ids em lista por JSON a python -B .agents/tools/zaip.py curadoria comparar-analises. Compare perguntas, período, população e limites por ID. Confira revisões de atas e normalize manualmente diferentes nomes para a mesma fonte. Conte cada observação comum uma vez. Mantenha resultados contrários em colunas separadas com a respectiva origem e incerteza.
Apresente o que converge, o que diverge e um próximo teste. A comparação é somente leitura. Se houver pedido de nova análise, use realizar-analise com os IDs das origens e sem presumir causalidade.

**Use quando pedirem** “Compare duas análises e desconte a ata repetida”. Para revisar só uma conclusão use revisar-analise.
