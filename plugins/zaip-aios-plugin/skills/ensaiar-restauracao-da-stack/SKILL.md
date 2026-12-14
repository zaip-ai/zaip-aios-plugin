---
name: ensaiar-restauracao-da-stack
description: "Crie e autentique uma cópia cifrada da stack de uma VPS e ensaie a restauração de serviços e volumes em um Docker vazio e isolado. Confira MFA do Kuma, leitura no cofre e canários das filas."
---

# Ensaiar a restauração da stack

Use o [kit de recuperação](./assets/recovery/README.md) para capturar serviços escolhidos, autenticar a cópia no computador do operador e iniciar os serviços em um Linux descartável sem saída externa. O projeto renderizado inclui o mesmo kit em `recovery/`.

Confirme a VPS de origem, o projeto Compose, os serviços instalados, a janela de parada dos escritores, o destino externo e quem guarda a identidade de recuperação. Para cada serviço, escolha um teste funcional com resultado conhecido antes da captura. Guarde os dados desses testes em um plano privado fora do Git e do próprio cofre.

Execute a captura autorizada e a verificação offline. No ensaio, confira o ID do Docker vazio e a ausência de rota de saída. A lista de imagens, volumes, aplicações ausentes e testes pendentes acompanha o recibo. Relate a idade da cópia e o tempo observado. Trate autenticação, consulta canário e recusa de acesso como verificações distintas conforme o serviço. Se houver um leitor externo de segredos ou um Supabase gerenciado, registre o procedimento e a dependência de recuperação desse provedor.

O ensaio termina ao destruir a VM descartável. Promoção de tráfego, ativação de callbacks e agendamento são ações separadas e dependem do escopo autorizado.


Nos templates com rateio, confira `stack.json.beta_mode` e o estado do nó. Em uma VPS, o ensaio restaura os volumes do beta sob demanda e compara o SHA-256 dos arquivos em repouso. Em duas VPS, só a cópia do titular confirmado exercita os serviços dos dois ambientes no laboratório. A cópia da reserva preserva os dados e permanece fria. O recibo identifica separadamente a recuperação dos dados e a execução de uma prova funcional.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
