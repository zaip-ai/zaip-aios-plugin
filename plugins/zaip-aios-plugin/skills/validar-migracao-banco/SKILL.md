---
name: validar-migracao-banco
description: "Ensaie uma migração de banco com dados fictícios e verifique preservação, compatibilidade, falha parcial e recuperação."
---

# Validar a migração de banco em cópia isolada

Para escrever a alteração use [migrar banco](../migrar-banco/SKILL.md). Para validá-la fixe a revisão do script, versão do motor, esquema inicial e invariantes. Confirme que a conexão aponta para uma base descartável sem dados reais, credenciais de produção ou integrações ativas. Se não puder confirmar, limite-se à revisão estática.

1. Revise alterações destrutivas, transações, ordem, bloqueios, índices, políticas de acesso e dependências das aplicações. Prepare registros sintéticos de duas contas com nulos, limites, relações e casos legados permitidos. Capture contagens por conta, chaves, totais e amostras antes da mudança.
2. Execute o migrador do projeto na cópia. Verifique conversões, chaves estrangeiras, restrições, permissões, totais e consultas representativas. Valide clientes antigos e novos durante a transição. A mesma contagem pode esconder uma troca de proprietário.
3. Repita pelo mecanismo de controle de versões. Confirme que a alteração já aplicada é ignorada ou recusada com segurança. Simule uma interrupção em outra cópia e comprove atomicidade ou retomada sem duplicar registros.
4. Teste a recuperação em cópia separada. Compare os mesmos invariantes e reconcilie gravações feitas após a mudança. Se o retorno destruir dados, documente correção progressiva e restrinja o [plano de reversão](../planejar-reversao-release/SKILL.md).

Entregue versão, comandos sanitizados, duração, diferenças e evidência de recuperação. Bloqueie com perda, vazamento entre contas ou incompatibilidade sem mitigação. Informe limites da amostra para estimar bloqueios e tempo em escala. Não aplique em produção.

Diferencie o objeto antes de mover dados. Para código com o mesmo comportamento use refatorar-projeto. Extração de módulo usa modularizar-funcionalidade. Para diretórios use refatorar-estrutura-pastas e para esquema use refatorar-banco-dados. Para métodos use atualizar-skill. No acervo ZAIP use migrar-estrutura-zaip-aios e preserve o mérito em refatorar-decisoes-antigas. Caracterize consumidores, permissões e retorno antes de escrever.
