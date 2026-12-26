# 06 · Perfis e velocidade

## Como equilibrar qualidade, tempo e consumo?

### Escolha o perfil

O campo `profile` começa em `Balanced`. O esforço variável sobe de baixo para médio e alto conforme a complexidade. Em `Economic`, os níveis são baixo, baixo e médio. Alguns papéis têm esforço fixo, detalhado em `R02-agent-effort.md`. `Uniform` segue o modelo e esforço do chat quando o cliente permite.

### Personalize exceções

O objeto `preferences` começa vazio. Cada chave é o ID técnico do papel. Por exemplo, em `zaip-agent-integrator`, configure `model_reasoning_effort` como `high` para Danilo. É possível ajustar `model`, o esforço ou ambos. Balanced e Economic respeitam essas exceções. Uniform as guarda sem aplicá-las.

### Diferencie velocidade e esforço

`allow-fast-mode-via-chat` começa em `true` e permite pedir Fast quando disponível. O modo acelerado pode aumentar o consumo. Com `false`, Fast e UltraFast ficam bloqueados pelo projeto. Voltar a Standard é permitido. A velocidade selecionada no chat não fica gravada no setup.

> Peça “Use o perfil Economic neste projeto”. Após editar o JSON à mão, peça para reaplicar o setup. Abra um novo chat para carregar os perfis e confira a escolha no cliente.
