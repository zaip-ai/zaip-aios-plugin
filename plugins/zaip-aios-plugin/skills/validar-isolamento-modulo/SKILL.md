---
name: validar-isolamento-modulo
description: "Verifique se um módulo funciona isolado da aplicação principal, com contratos mínimos, dados fictícios e simuladores. Identifique dependências ocultas e bloqueios para extração."
---

# Validar isolamento do módulo

Confira a revisão, o [guia de módulos](../criar-modulo/references/modulos.md), o [mapa de dependências](../mapear-dependencias-codigo/SKILL.md) e os critérios de comportamento. Se a tarefa é autorizar a saída de uma cópia para terceiros, faça também a [validação do projeto externo](../validar-projeto-externo/SKILL.md).

1. Defina o recorte de teste com os arquivos internos permitidos, pontos de entrada necessários, contratos públicos, dependências fixadas, dados inventados e simuladores. Preserve a origem. Exclua credenciais, histórico, memórias, código privado de outros módulos, Core e serviços estratégicos reais.
2. Antes de instalar dependências ou compilar no recorte, na pasta desta skill use Node.js e o [analisador](../auditar-arquitetura-projeto/scripts/arquitetura.mjs) com `node ../auditar-arquitetura-projeto/scripts/arquitetura.mjs RAIZ --isolado`. Aponte RAIZ para a pasta absoluta do recorte. Use o [compilador confiável da auditoria](../auditar-arquitetura-projeto/SKILL.md#alcance-da-ferramenta). Esse modo bloqueia `node_modules`, importações calculadas ou não resolvidas, pacotes não declarados e indícios diretos de uso de rede ou processos. Investigue cada achado antes de prosseguir. Examine também dependências de execução, aliases, rede, dados e caminhos que a inspeção estática não resolver.
3. Após revisar os insumos, reproduza o build e os testes em ambiente descartável sem rede, credenciais, caches internos ou acesso à origem. Use insumos aprovados disponíveis localmente. Exercite a jornada completa, a recusa de acesso, uma falha do simulador e a recuperação. Remova em uma cópia de teste um insumo necessário e confirme que o teste detecta sua ausência.
4. Compare com o resultado de referência no produto e registre revisão, comandos, verificações estáticas, testes executados e pendências. Se só houver inspeção em leitura, não execute código. Sem execução independente, com dependência privada ou divergência de contrato, informe qual condição impede comprovar o isolamento.

O parecer vale para os bytes examinados. Mantenha a decisão de compartilhar e os testes de integração como etapas distintas.
