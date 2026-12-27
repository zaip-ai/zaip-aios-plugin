---
name: migrar-estrutura-zaip-aios
description: "Migrar ou refatorar o Brain para a estrutura 6.2, converter PRDs e Specs, preparar políticas antigas e compatibilizar Dashboard, Brain e Mundi preservando os dados."
---

# Migrar o acervo para Trabalho, Conhecimento e Regras

No projeto preparado, consulte `python -B .agents/tools/zaip.py guia migracao-work` na raiz. Use o mesmo lançador para os comandos abaixo. Respeite o escopo do pedido, os vetos e a privacidade. Sem autorização de escrita, apresente a prévia no chat.

1. Identifique o projeto e a versão. Não mude outros repositórios. Antes de atualizar ferramentas, preserve a instalação original. Para uma atualização, use o setup normal com preservação. Evite a instalação limpa.

Para migrar apenas as subáreas, confira o campo `contexto` da prévia do setup. A atualização autorizada move os mapas e as subáreas para `context/<área>/knowledge/` e as regras identificadas para `context/<área>/rules/`. Confira as referências depois de atualizar. A cópia anterior e o manifesto ficam em `.local/zaip-aios/context-layout/`. Uma colisão exige conciliar as duas versões. Preserve os originais privados e os históricos. O mandato continua em `.agents/rules/`.

Para migrar também os registros de Trabalho, siga as etapas abaixo.

2. Envie `{}` a `curadoria prever-migracao`. Resuma a revisão, os impedimentos, os totais, as colisões e o que deve ser preservado. Não exponha a lista privada fora do projeto. Confira a origem e a alçada de cartões prontos.
3. Prossiga só com a migração autorizada, sem tarefa em execução, com revisão atual e cópia privada verificada. Siga os exemplos do guia para aplicar, retomar ou reverter. Não edite o diário. Não decida pelos responsáveis.
4. Compare cartões, vínculos, aprovações, tentativas e arquivos por hash. Revise as propostas históricas com um humano. Confira personalizações e atualize os índices e as páginas com a permissão aplicável. Registre separadamente o que foi preservado, as pendências e o resultado da validação.

A prévia inclui escolhas em decisions por área e efeitos em knowledge e rules. Compare IDs, histórico e relações. Use `action=resume` após pausa e `action=undo` para retorno com a revisão original. Preserve referências antigas e os originais externos.

Diferencie o objeto antes de mover dados. Para código com o mesmo comportamento use refatorar-projeto. Extração de módulo usa modularizar-funcionalidade. Para diretórios use refatorar-estrutura-pastas e para esquema use refatorar-banco-dados. Para métodos use atualizar-skill. No acervo ZAIP use migrar-estrutura-zaip-aios e preserve o mérito em refatorar-decisoes-antigas. Caracterize consumidores, permissões e retorno antes de escrever.
