---
name: integrar-google-calendar-api
description: "Implemente Google Calendar em sistema próprio para usuários externos, com OAuth e permissões por recurso."
---

# Integrar Google Calendar via API

Comece por [OAuth do Google](../configurar-google-oauth/SKILL.md). Vincule a empresa à conta, ao recurso e à autorização. Confira a [referência do serviço](https://developers.google.com/workspace/calendar/api/auth). Para o primeiro ensaio use https://www.googleapis.com/auth/calendar.events.owned.readonly com o recurso de teste. Valide o escopo de cada operação adicional antes de solicitá-lo.


1. Leia um evento próprio via events.get e confira início, fim, fuso IANA, recorrência e organizador. Para só disponibilidade use freebusy.query com calendar.freebusy e limites explícitos. Uma resposta parcial não garante horário livre.
2. Para gravar em agenda própria use calendar.events.owned. Gere um ID de evento aceito pela API e estável por compromisso. Verifique conflito e consulte o ID antes de repetir events.insert. Defina início e fim com fuso ou datas com fim exclusivo. Autorize convidados e sendUpdates separadamente.
3. Leia todas as páginas de events.list e guarde nextSyncToken apenas ao terminar. Reutilize os mesmos filtros compatíveis. Em 410 refaça a carga completa e reconcilie cancelamentos.


**Prova local e homologação.** Confira o mesmo instante em UTC e no fuso do cliente. Repita a criação sem duplicar nem notificar convidados. Teste ainda recusa de escopo, conta trocada, expiração, 429 e revogação conforme o guia de OAuth. Registre empresa de teste, operação, escopo, resultado esperado e observado sem conteúdo pessoal. Separe simulação, autenticação, leitura e escrita autorizada.

**Use quando pedirem** “Use a API do Calendar no sistema de reservas”. Para consultar uma agenda pelo plugin use encontrar-horarios-google-calendar.
