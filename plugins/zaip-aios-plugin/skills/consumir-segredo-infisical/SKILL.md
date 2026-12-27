---
name: consumir-segredo-infisical
description: "Disponibilize uma chave existente a um serviço ou CI por identidade restrita, sem revelar o conteúdo."
---

# Consumir segredos do Infisical em execução

1. Confirme instância, projeto, ambiente, caminho, nomes e processo. Localize o mecanismo já usado. Confira a versão da CLI e a ajuda do comando de execução ou o SDK instalado. Preserve o endpoint próprio. Nunca tente produção quando beta falhar.
2. Para automação, use a identidade de máquina do serviço com leitura mínima e credencial curta obtida por autenticação aprovada. Passe projeto e ambiente explicitamente. Mantenha a credencial inicial em armazenamento protegido separado. Não reutilize uma sessão pessoal no CI.
3. Injete somente os nomes necessários no processo servidor. Se a CLI carregar a pasta inteira, restrinja a pasta ou selecione por nome via SDK. Evite sobrescrever variáveis sem conferir precedência. Bloqueie dumps de ambiente, tracing, valores no bundle, previews, artefatos e logs. Chave obrigatória ausente interrompe a operação.
4. Teste com dados fictícios e simule ausência, expiração e ambiente vizinho negado. Com autorização, confirme uma leitura funcional sem eco. Em 403 separe acesso à rede, proxy, autenticação e permissão no caminho. Compare IPv4 e IPv6 quando aplicável. Nunca amplie a rede ou o papel para contornar falhas. Após rotação confira recarga do consumidor.

[Identidades](https://infisical.com/docs/documentation/platform/identities/universal-auth) · [CLI](https://infisical.com/docs/cli/reference)

**Use quando pedirem** “Injete uma chave do Infisical no backend”. Para criar a chave use cadastrar-segredo-infisical.
