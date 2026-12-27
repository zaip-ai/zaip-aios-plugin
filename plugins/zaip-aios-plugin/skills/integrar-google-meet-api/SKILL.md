---
name: integrar-google-meet-api
description: "Implemente Google Meet em sistema próprio para usuários externos, com OAuth e permissões por recurso."
---

# Integrar Google Meet via API

Comece por [OAuth do Google](../configurar-google-oauth/SKILL.md). Vincule a empresa à conta, ao recurso e à autorização. Confira a [referência do serviço](https://developers.google.com/workspace/meet/api/guides/authenticate-authorize). Para o primeiro ensaio use https://www.googleapis.com/auth/meetings.space.created com o recurso de teste. Valide o escopo de cada operação adicional antes de solicitá-lo.


1. Para sala criada pelo aplicativo, leia spaces.get pelo nome do recurso. Para criar com autorização use spaces.create, preserve name e meetingUri por solicitação e confira a resposta antes de tentar novamente.
2. Diferencie sala de ocorrência. Confirme acesso aos conferenceRecords da ocorrência e percorra participantes, gravações e transcrições paginadas. Confira o escopo aceito em cada operação. Para leitura de outras salas avalie meetings.space.readonly. O acesso ao arquivo original no Drive exige autorização própria.
3. Trate artefato indisponível como pendente ou ausente. Use apenas trechos autorizados e referência privada por revisão. A consulta não dispara análise.


**Prova local e homologação.** Simule sala acessível sem transcrição e informe a ausência sem inventar ata. Teste ainda recusa de escopo, conta trocada, expiração, 429 e revogação conforme o guia de OAuth. Registre empresa de teste, operação, escopo, resultado esperado e observado sem conteúdo pessoal. Separe simulação, autenticação, leitura e escrita autorizada.

**Use quando pedirem** “Crie uma sala via Google Meet API”. Para processar atas já existentes use processar-reunioes.
