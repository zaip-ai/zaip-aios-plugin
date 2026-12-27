---
name: migrar-banco
description: "Escreva e valide migrações de esquema ou dados com compatibilidade de versões, verificações de integridade e estratégia de recuperação."
---

# Preparar uma migração de banco de dados

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/technology/knowledge/development/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Leia a última migração aplicada segundo a evidência disponível e os consumidores do esquema. Para mudança incompatível, separe expansão, preenchimento, troca de leitura e remoção posterior. Estime bloqueios e tamanho usando dados fornecidos. Defina como retomar um preenchimento interrompido sem processar linhas duas vezes.

Teste em uma base descartável representativa com linhas antigas, nulos e duplicatas. Compare contagens e invariantes antes e depois e confira a execução com versões de aplicação que coexistirão. Entregue a migração, a verificação e o plano de recuperação. Uma execução local só comprova o estado dessa base.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.

Diferencie o objeto antes de mover dados. Para código com o mesmo comportamento use refatorar-projeto. Extração de módulo usa modularizar-funcionalidade. Para diretórios use refatorar-estrutura-pastas e para esquema use refatorar-banco-dados. Para métodos use atualizar-skill. No acervo ZAIP use migrar-estrutura-zaip-aios e preserve o mérito em refatorar-decisoes-antigas. Caracterize consumidores, permissões e retorno antes de escrever.
