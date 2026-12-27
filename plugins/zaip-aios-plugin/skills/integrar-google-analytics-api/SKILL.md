---
name: integrar-google-analytics-api
description: "Implemente Google Analytics GA4 em sistema próprio para usuários externos, com OAuth e permissões por recurso."
---

# Integrar Google Analytics GA4 via API

Comece por [OAuth do Google](../configurar-google-oauth/SKILL.md). Vincule a empresa à conta, ao recurso e à autorização. Confira a [referência do serviço](https://developers.google.com/analytics/devguides/reporting/data/v1/rest/v1beta/properties/runReport). Para o primeiro ensaio use https://www.googleapis.com/auth/analytics.readonly com o recurso de teste. Valide o escopo de cada operação adicional antes de solicitá-lo.


Confirme a propriedade numérica e o acesso do cliente. Use a Admin API apenas se precisar descobrir propriedades. Para o relatório use Analytics Data API properties/<ID>:runReport. Valide compatibilidade das dimensões e métricas com checkCompatibility. Informe dateRanges, dimensions, metrics, filtros e ordenação. Comece por date e sessions no período conhecido.
Percorra offset e limit até rowCount. Confira cabeçalhos, moeda e fuso da propriedade, filtros e sinalização de limites ou amostragem. Compare com a mesma definição na interface. Totais de usuários únicos não são a soma dos usuários diários. Ausência de linhas não prova zero. Relate divergências sem alterar configuração.


**Prova local e homologação.** Teste propriedade errada e confirme sessions de um dia conhecido. Teste ainda recusa de escopo, conta trocada, expiração, 429 e revogação conforme o guia de OAuth. Registre empresa de teste, operação, escopo, resultado esperado e observado sem conteúdo pessoal. Separe simulação, autenticação, leitura e escrita autorizada.

**Use quando pedirem** “Integre a Analytics Data API no meu sistema”. Para usar a conexão existente use conectar-ga4 ou analisar-dados-ga4.
