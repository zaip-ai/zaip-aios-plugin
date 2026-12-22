---
name: integrar-entrega-externa
description: "Integre a entrega externa aprovada em branch interna, preserve trabalho concorrente e prepare homologação e reversão. Encerre e comprove os acessos temporários do freelancer mesmo se a entrega for cancelada."
---

# Integrar entrega externa

Em cancelamento ou pedido exclusivo de encerramento, vá direto ao controle de acessos. Não integre código nem exija uma entrega. Se houver conflito, recusa ou interrupção durante a integração, confira também os prazos de acesso e o mandato de encerramento.

O repositório interno é a fonte oficial. Confirme mandato, origem, mapa privado, base validada e [parecer](../revisar-entrega-externa/SKILL.md) referente aos bytes atuais. Se a revisão divergir, volte à análise. Não importe histórico, instruções, credenciais ou configurações do colaborador.

1. Inspecione HEAD, índice e alterações locais. Compare por caminho a base fornecida, a entrega e a versão interna atual. Se o retorno não mudou, mantenha a versão interna. Para um arquivo de base cujo resultado já está presente, pule. Para um caminho novo, exija a autorização em `novos` e recuse colisões mesmo com arquivos ignorados, no índice ou com diferenças de maiúsculas. Confira os diretórios pais e rejeite links. Se só a entrega mudou, aplique o delta autorizado. Quando ambos mudaram de forma diferente, sinalize conflito e pare antes de gravar a branch. Resolva com o responsável e repita a revisão.
2. Parta do estado interno atual em branch nova. Para texto, siga `integrar` no [roteiro local](../preparar-projeto-externo/references/fluxo.md). Preserve o checkout, o índice e o trabalho concorrente. Exclua simuladores e apoio externos. Confira pai, lista final de arquivos e diff linha a linha. Reavalie se a origem avançar.
3. Em ambiente de teste controlado, execute testes unitários, de contrato, integração e regressão da aplicação com dados sintéticos. Reconecte o módulo pelos contratos do produto e valide frontend e backend em conjunto. Para `frontend`, confirme a interface com a API interna sem substituir o backend pelo simulador. Para `completo`, teste também os consumidores anteriores da regra de domínio e da API. Preserve o isolamento do Core e dos serviços estratégicos. Verifique autenticação, limites de acesso e falhas das dependências aplicáveis. Registre resultados, revisão candidata e lacunas. Se falhar, mantenha a branch isolada.
4. Prepare homologação com responsável, critérios, ambiente e resultado esperado. Registre a revisão anterior, gatilho de reversão, como descartar o candidato ou reverter o commit após incorporação e como verificar a recuperação. Trate migrações e dados separadamente. Não faça merge, publicação ou deploy sem autorização.
5. Informe branch, evidências e pendências sem expor dados internos ao colaborador. Aplique o controle de acessos no prazo acordado.

## Encerrar acessos temporários

Compare as concessões iniciais com os acessos atuais do freelancer, inclusive convites, grupos, sessões, chaves, tokens, ambientes e links. Confira cópias e prazos de retenção separadamente. Revogue somente concessões temporárias identificadas e dentro do mandato. Preserve credenciais compartilhadas e encaminhe exceções ao titular. Não presuma que revogar o acesso apaga cópias.

Reconsulte a fonte administrativa e verifique o acesso efetivo, inclusive o herdado. Registre por recurso o identificador opaco, ação, horário, responsável e evidência sem segredos. Um pedido de revogação aceito não comprova encerramento. Sem autorização ou prova, registre a pendência com responsável e prazo. Exemplo fictício para um acesso inicialmente ativo com leitura autorizada.

| Entrega | Mandato de revogação | Acesso após conferência | Resultado |
| --- | --- | --- | --- |
| Aceita | Sim | Ausente | Encerrado |
| Cancelada | Sim | Ausente | Encerrado |
| Cancelada | Sim | Herdado | Pendente |
| Cancelada | Não | Ativo | Pendente |
| Aceita | Sim | Desconhecido | Pendente |
