---
name: refatorar-banco-dados
description: "Planeje uma alteração de tabelas, colunas ou índices preservando contratos, histórico e isolamento entre clientes."
---

# Refatorar banco de dados

1. Confira a base e os consumidores por versão. Levante tipos, chaves, índices, permissões, segregação por empresa, volume e invariantes financeiros ou de negócio. Estime bloqueio e espaço. Registre o esquema inicial, as contagens por empresa e prove a restauração em cópia isolada.
2. Primeiro expanda de modo compatível. Mantenha versões coexistentes com sincronização das escritas e leitura de contingência. Preencha em lotes idempotentes com posição persistente, conferindo nulos, duplicatas e chaves em cada retomada.
3. Use [migrar banco](../migrar-banco/SKILL.md) dentro do ambiente autorizado e [validar migração](../validar-migracao-banco/SKILL.md) para comparar linhas, chaves, valores, consultas e permissões. Só troque a leitura após paridade. Adie a retirada para janela própria após desativar consumidores antigos.
4. Se divergir, suspenda o lote, volte à leitura anterior e reconcilie escritas posteriores. Não restaure sobre dados novos nem remova o campo antigo sem autorização.

**Use quando pedirem** “Refatore o schema preservando os clientes antigos”. Para apenas verificar a migração executada use validar-migracao-banco.
