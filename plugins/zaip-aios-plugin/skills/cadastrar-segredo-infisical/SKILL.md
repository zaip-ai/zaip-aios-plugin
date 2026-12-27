---
name: cadastrar-segredo-infisical
description: "Cadastre ou substitua um segredo no cofre indicado e comprove a versão sem expor o valor."
---

# Cadastrar uma chave no Infisical

1. Confirme instância, organização, projeto, ambiente, pasta, nome, tipo compartilhado ou pessoal e consumidor. Pesquise só metadados com a identidade autorizada. Ausência de permissão deixa a existência incerta. Inventário vai para gerir-segredos.
2. Diferencie criar de substituir. Se existir, preserve o valor e confira a versão e os consumidores antes de qualquer troca. Na repetição, compare a revisão da operação com o registro anterior. Uma chave nova no provedor ou revogar a anterior exige autorização própria.
3. Após autorização de escrita no destino exato, use entrada privada no painel ou uma integração autorizada que receba o valor diretamente da origem protegida. Sem canal seguro, peça o preenchimento no painel e retome pela versão. Nunca peça o valor no chat, nem o coloque em argumentos, arquivos do projeto, diffs, logs ou evidências.
4. Releia nome, escopo e versão. Em timeout confira a versão antes de repetir. Teste o consumidor com consumir-segredo-infisical. Na rotação, mantenha a versão anterior recuperável até validar a troca. Registre somente referência permitida, horário, revisão e resultado.

[Criação pela API oficial](https://infisical.com/docs/sdks/languages/node/secrets/create-secret)

**Use quando pedirem** “Cadastre a chave do serviço no Infisical”. Para apenas usá-la em execução, siga consumir-segredo-infisical.
