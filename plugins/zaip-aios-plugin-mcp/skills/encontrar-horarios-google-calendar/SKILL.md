---
name: encontrar-horarios-google-calendar
description: "Consulte os calendários disponíveis e proponha horários de reunião com duração e fuso explícitos."
---

# Encontrar horários em comum no Google Calendar

**Exemplo de pedido** — “Ache duas opções de 45 minutos na próxima terça para mim e para a Ana.”

Use o plugin **Google Calendar** conectado nesta sessão. Consulte a assinatura das ações disponíveis no cliente antes de executá-las.

1. Resolva a data absoluta no fuso do usuário, a duração, os participantes e as horas aceitáveis. Use `list_calendars` quando precisar identificar agendas ou salas. Reutilize os e-mails já fornecidos para os participantes.
2. Chame `get_availability` com os calendários, início e fim RFC 3339 com offset explícito e fuso IANA de resposta. Subtraia a união dos intervalos ocupados da janela aceitável e retenha apenas intervalos contínuos que comportem a duração solicitada.
3. Apresente data, início, fim e fuso de cada opção. Mostre quais agendas foram verificadas e se alguma retornou erro. Se não houver coincidência, indique a menor ampliação de janela que valha consultar. Uma busca por opções termina com as sugestões; para um pedido de agendamento, confira a disponibilidade novamente antes de `create_event`.

**Se faltar acesso** — Aceite janelas informadas pelos participantes e identifique horários como propostos. Uma agenda inacessível tem disponibilidade desconhecida.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
