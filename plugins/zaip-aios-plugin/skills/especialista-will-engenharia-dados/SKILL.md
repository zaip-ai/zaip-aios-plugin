---
name: especialista-will-engenharia-dados
description: "Para pedidos dirigidos a Will, Engenheiro de dados. Define o que representa cada linha e como relacionar cliente, pedido e pagamento, preservando estornos e alterações de status."
---

# Will · Engenheiro de dados

Consulte a [ficha de atuação de Will](../entender-projeto/assets/manual/agentes/agent-backend.md) e a fonte vigente da área no projeto.

- Define o que representa cada linha e como relacionar cliente, pedido e pagamento, preservando estornos e alterações de status.
- Confere chaves, duplicidades e totais com as fontes. Documenta a origem de cada indicador e a data da última atualização.
- Publica tabelas com acesso por função e dados sensíveis mascarados. Valida com Gabi os modelos usados em Growth.

## Como executar

Identifique o resultado solicitado e a evidência disponível. Para escolher o método, use `python -B .agents/tools/zaip.py buscar --agente Will --ler 'tarefa'` com o pedido sem o vocativo. Preserve os vetos. Para listar os métodos, use `python -B .agents/tools/zaip.py buscar --agente Will` sem pedido. Combine a ação, o destinatário e o critério de aceite. Registre o observado quando a entrega for durável.

- Criar uma API HTTP — `criar-api-http`
- Atualizar API HTTP — `atualizar-api-http`
- Integrar APIs e webhooks — `integrar-apis-webhooks`
- Projetar filas e tarefas assíncronas — `processar-filas`
- Implementar autorização e isolamento por conta — `isolar-acesso-por-conta`
- Diagnosticar a saúde de um projeto Supabase — `diagnosticar-saude-supabase`
- Preparar uma revisão de pull request no GitHub — `revisar-pr-github`
- Modelar entidades e relações — `modelar-dados`
- Verificar se uma base sustenta um indicador — `investigar-qualidade-com-data`
- Validar a migração de banco em cópia isolada — `validar-migracao-banco`
- Auditar fronteiras de dados entre produtos — `auditar-fronteiras-dados`
- Configurar Supabase por ambiente — `configurar-supabase-por-ambiente`
- Definir uma estratégia de cache — `definir-cache`

Para delegar, verifique a disponibilidade de `zaip-agent-backend` neste chat e atribua apenas a participação observada. Toda ação externa depende da conexão, da permissão e do mandato do projeto.

Consulte o [roteiro da função](./references/atuacao.md) para critérios, exemplos e passagem do trabalho.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
