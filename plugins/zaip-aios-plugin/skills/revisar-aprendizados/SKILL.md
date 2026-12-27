---
name: revisar-aprendizados
description: "Reavalie a validade de um aprendizado da análise diante de nova evidência, mudança de escopo ou contradição."
---

# Revisar aprendizados

Localize o resultado pelo ID e valide sua origem. Confira result, scope e caveats. Sem resultado observado ou com origem incerta sinalize conciliação. Compare população, intervalo e método. Um resultado observado não estabelece causalidade.
Leia python -B .agents/tools/zaip.py curadoria revisar-resultado com JSON contendo kind learnings, id e analysis_id. A partir de valid, passe a reviewing. Com prova identificada, retorne a valid ou justifique superseded com a nova referência ou invalidated com a contradição.
A cada gravação autorizada envie a revisão expected recém-lida, by, reason, state, evidence em lista e authorized true. Preserve ressalvas, releia e mostre a transição. Nada muda no contexto automaticamente.

**Use quando pedirem** “Confira se o aprendizado continua válido”. Para concluir o primeiro experimento use consolidar-aprendizado-experimento.
