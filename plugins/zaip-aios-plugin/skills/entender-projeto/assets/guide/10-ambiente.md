# 10 · Codex e dados locais

## O que é compartilhado e o que fica na máquina?

### Confira os perfis

`.codex/agents/` contém os arquivos TOML dos papéis do projeto. `.codex/config.toml` reúne opções locais do Codex. Ao trocar o perfil, preserve ajustes próprios da equipe, confira a sincronização e reabra o projeto confiável.

### Proteja os dados locais

`.local/dashboard/` guarda a leitura que alimenta o painel. `.local/zaip-aios/` mantém controles, registros e cópias de recuperação. Preserve essa pasta ao atualizar. Os recibos de verificação ficam em `.local/qa/`. Em um repositório Git, use `git check-ignore -v -- .local/qa/teste.json` para conferir a regra de exclusão antes de gravar. Não publique `.local/` nem trate os controles como cache descartável.

### Revise o que vai para o Git

Quem tem acesso ao repositório pode ler o conteúdo versionado. Antes de compartilhar, revise dados pessoais, referências privadas e HTML gerado com dados reais. Guarde arquivos originais em uma fonte com controle de acesso.

> Ao clonar em outro computador, valide o setup e reconstrua a visualização. Uma cópia do Git pode não incluir o estado privado da máquina anterior.
