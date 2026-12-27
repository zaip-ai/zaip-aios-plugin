---
name: escrever-terraform
description: "Crie ou altere HCL na raiz responsável com validação, plano revisável e proteção de estado."
---

# Escrever e editar Terraform

1. Identifique raiz, workspace, backend, conta, ambiente, variáveis e versões travadas. Confira se o recurso já pertence ao state, a outro módulo ou ao controlador da plataforma. Para adoção e divergência siga reconciliar-infra-terraform. Nunca declare o mesmo recurso em dois lugares.
2. Reutilize os módulos e providers fixados. Separe configuração por ambiente. Restrinja permissões e preserve endereços estáveis. Para renomear, avalie moved e o plano antes de recriar. Não grave segredo em HCL ou saída. Proteja state e planos mesmo com sensitive.
3. Rode terraform fmt -check -diff apenas nos arquivos pertinentes, com saída privada, e terraform validate na raiz inicializada. Em cópia isolada, init -backend=false requer dependências locais ou acesso autorizado. Não atualize providers incidentalmente.
4. Planeje no workspace autorizado com bloqueio normal e parâmetros reais. Relate contagens e impacto por endereço. Substituição, exclusão, custo ou backend inesperado interrompem a mudança. A edição termina no plano. Aplicação exige autorização e o plano revisto sem divergência. Confira saúde e segundo plano sem mudanças. Nunca force desbloqueio ou restaure state como rollback funcional.

[Validação](https://developer.hashicorp.com/terraform/cli/commands/validate) · [Plano](https://developer.hashicorp.com/terraform/cli/commands/plan)

**Use quando pedirem** “Edite o Terraform do backend”. Para conciliar infraestrutura existente use reconciliar-infra-terraform.
