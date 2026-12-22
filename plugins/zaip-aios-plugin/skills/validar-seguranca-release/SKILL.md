---
name: validar-seguranca-release
description: "Consolide os controles de segurança e as evidências do artefato candidato antes de liberar uma versão. Aponte bloqueios para publicação."
---

# Validar a segurança da versão candidata

Defina revisão, identificador imutável do artefato, destino e política vigente. Levante controles obrigatórios pelo risco do diff e dos dados afetados. Entregue um parecer técnico. A validação não autoriza publicar.

1. Vincule o artefato à execução que o gerou e confira a origem, o lockfile, dependências, permissões da automação e controles de integridade exigidos. Reaproveite a [auditoria do repositório](../auditar-seguranca-repositorio/SKILL.md). Se o pacote foi reconstruído, revalide o que depende do pacote.
2. Inspecione o conteúdo efetivo da distribuição em ambiente descartável, sem executar o material recebido. Procure configurações privadas, credenciais, dados reais, mapas de código e arquivos de desenvolvimento indevidos. Registre categorias e caminhos seguros, nunca valores.
3. Para mudanças no servidor, use a [revisão de aplicação](../revisar-seguranca-aplicacao/SKILL.md). Para direitos por plano ou conta, teste [permissões do produto](../validar-permissoes-produto/SKILL.md). Confira os resultados de revisão, testes negativos e recuperação exigidos para o destino.
4. Registre por controle a fonte, data, versão coberta, resultado e responsável. Teste verde de outra revisão, controle pulado e evidência vencida ficam pendentes. Justifique cada exclusão de escopo.

Bloqueie com risco crítico, exposição, controle obrigatório falho ou sem prova. Para demais riscos registre impacto e tratamento conforme a política. Indique responsável e reteste. Só dê parecer favorável ao artefato e destino verificados. Preserve a decisão de publicação com quem tem mandato.
