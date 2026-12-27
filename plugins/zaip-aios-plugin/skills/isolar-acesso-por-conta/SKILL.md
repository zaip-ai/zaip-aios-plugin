---
name: isolar-acesso-por-conta
description: "Modele ou revise autenticação, autorização por recurso e separação de dados entre contas ou organizações da aplicação."
---

# Implementar autorização e isolamento por conta

Para múltiplos módulos confira unificar-usuarios-contas. Um login válido não substitui autorização da operação e do objeto. Cubra revogação, troca de conta e projeção atrasada.

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/development/`, `.agents/context/operations/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md), [Governança de processos](./references/zaip/governanca.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Identifique o ator autenticado, a associação dele à conta e a ação permitida sobre o recurso. Derive a conta de contexto confiável no servidor e valide a associação antes do acesso. Propague o mesmo limite para consultas, alterações, cache, arquivos e tarefas assíncronas. Registre o motivo das exceções administrativas legítimas.

Monte uma matriz de papéis, recursos e operações com usuários sintéticos. Verifique em testes de autorização do próprio projeto a permissão esperada, uma permissão ausente e o acesso após mudança de papel. Entregue os pontos de aplicação, os resultados e os limites da revisão. Mantenha segredos fora dos registros.

Use o [setup de ambientes Supabase](../configurar-supabase-por-ambiente/SKILL.md) e exercite duas organizações com usuários distintos; uma credencial privilegiada de backend não deve participar do teste RLS em nome de usuário.

Use duas contas fictícias A e B e usuários distintos. Exercite leitura autorizada em A, alteração por um editor de A, recusa de escrita para um leitor de A e recusa de acesso aos dados de B para ambos. Confirme que as listas e totais de A excluem B e que uma operação negada preserva os registros e a fila. Repita com a conta ativa trocada quando um usuário pertencer às duas organizações. Se a ação também depender do plano ou da habilitação da funcionalidade, [valide as permissões do produto](../validar-permissoes-produto/SKILL.md).

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
