---
name: diagnosticar-saude-supabase
description: "Investigue avisos e erros recentes no Supabase por projeto, serviço e horário para orientar a próxima correção."
---

# Diagnosticar a saúde de um projeto Supabase

**Exemplo de pedido** — “O que explica o aumento de erros da Edge Function de leads ontem?”

Use o plugin **Supabase** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Identifique projeto e ambiente com `list_projects` ou com a referência fornecida. Converta a janela solicitada para horários inequívocos. Comece com `get_issues` e identifique serviços e verificações disponíveis.
2. Use `query_logs` em leitura para o serviço e o intervalo exatos. Informe começo e fim; para mais de 24 horas, divida a consulta em fatias de até 24 horas sem contar registros de fronteira duas vezes. Agrupe por horário, função e status e compare com o volume total quando houver denominador.
3. Entregue projeto, janela, impacto medido, erro predominante e próxima verificação. Cite o link de remediação retornado para um aviso relevante e suprima tokens, corpos e dados pessoais. Uma coincidência temporal isolada sustenta uma hipótese. Uma correção em produção requer escopo próprio.

**Se faltar acesso** — Use um export de logs sanitizado ou a saída dos avisos da janela indicada. Marque como indeterminadas as verificações indisponíveis.

Para confirmar o isolamento de autenticação entre beta e produção, consulte a [configuração por ambiente](../configurar-supabase-por-ambiente/SKILL.md). Registre nomes das referências e códigos de resposta sem registrar tokens, JWTs ou chaves.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
