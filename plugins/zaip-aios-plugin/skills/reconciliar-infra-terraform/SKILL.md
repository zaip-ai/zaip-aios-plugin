---
name: reconciliar-infra-terraform
description: "Mantenha recursos existentes pelo Terraform, detecte drift, importe recursos e aplique pelo pipeline autorizado de cada ambiente."
---

# Reconciliar infraestrutura com Terraform

Para escrever módulos siga escrever-terraform. Confira autoridade do state, bloqueio e plano em cada ambiente. Preserve recursos fora da entrega. Plano não comprova saúde do serviço.

Leia o inventário da conta, workspace, backend de estado e responsáveis. Para provisionamento inicial, siga [planejar infraestrutura](../planejar-infraestrutura/SKILL.md). Declare no Git a configuração pretendida, o backend remoto com bloqueio, o lockfile dos providers e os módulos de cada ambiente. Recursos já existentes precisam de vínculo verificável com o endereço Terraform antes do primeiro apply. Mantenha segredos no cofre e proteja estado e artefatos do plano.

Execute no runner vinculado ao ambiente `terraform init -lockfile=readonly`, `terraform fmt -check`, `terraform validate` e `terraform plan -detailed-exitcode -out=plano`. Interprete 0 como convergência, 1 como erro e 2 como diferenças. Inspecione o plano no runner, incluindo valores desconhecidos e substituições. Compare endereço, provedor, ação e impacto com o mandato que já rege o ambiente. Interrompa alterações de custo, dados, identidade ou destruição que excedam esse mandato. Mudanças externas legítimas exigem reconciliação com o código.

Aplique o plano salvo no mesmo commit, destino, estado e identidade. Em falha parcial, releia estado e inventário e gere novo plano. Nunca force desbloqueio com outro executor ativo. Verifique um segundo plano convergente e o funcionamento no destino. O pipeline pode ser disparado pelo agente dentro do escopo vigente. Use providers para os recursos que eles administram. Versione Compose, OpenAPI, dashboards e configurações consumidas pelos serviços e entregue-as pelo pipeline declarado. Atribua um único responsável pela escrita em cada recurso. Registre configuração não coberta pelo provider e o adaptador idempotente usado para reconciliá-la. [Plano do Terraform](https://developer.hashicorp.com/terraform/cli/commands/plan)

Quando o projeto exige gestão integral via Terraform, modele também os recursos dos serviços pelos providers disponíveis. Declare versões, dependências, importação, atualização e remoção. O GitHub Actions executa Terraform; qualquer controlador externo recebe pelo código a revisão exata que deve reconciliar. Se um recurso não tiver suporte declarativo, apresente a lacuna e a configuração versionada necessária antes de considerar o ambiente convergente.

No [mapa de domínios da stack](../configurar-dominios-da-stack/SKILL.md), confira nomes e rotas ocupados, importe recursos sob sua gestão e reaplique o plano em ambiente de teste. Registre o segundo plano sem alterações e preserve a origem dos callbacks já usados.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
