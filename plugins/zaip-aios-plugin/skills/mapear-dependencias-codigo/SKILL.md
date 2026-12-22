---
name: mapear-dependencias-codigo
description: "Mapeie consumidores e dependências diretas e transitivas do código. Identifique o impacto de mover ou extrair uma funcionalidade, incluindo arquivos, contratos, dados e serviços."
---

# Mapear dependências do código

Trabalhe em leitura. Delimite o símbolo, módulo ou jornada e fixe a revisão consultada. Consulte o [guia de módulos](../criar-modulo/references/modulos.md). Se o pedido é avaliar o projeto inteiro contra o padrão, use [auditar arquitetura](../auditar-arquitetura-projeto/SKILL.md).

1. Comece pelas entradas reais da tela, rota, tarefa ou evento. Siga chamadas e importações até os dados e serviços. No sentido inverso, liste os consumidores de cada contrato, inclusive os ainda presos ao formato antigo.
2. Resolva exports, aliases, carregamentos dinâmicos, geração de código, caminhos de arquivos estáticos, configuração, testes, scripts de build e CI. Inclua acessos diretos a tabelas, filas e efeitos externos que não apareçam nos imports. Compare manifestos e lockfiles. Identifique em cada ligação a evidência e a versão aplicável.
3. Para cada item, registre origem → destino, contrato usado, responsável pelo dado, efeito, risco e teste do consumidor. Marque dependências indiretas, ciclos e caminhos sem confirmação. Se houver vários repositórios, vincule a revisão de cada um dentro do acesso autorizado.
4. Para um recorte, classifique o que permanece interno, o que pode acompanhar o módulo, o que precisa de contrato e simulador e o que impede a separação. Por exemplo, uma tela pode precisar do resultado de uma consulta de saldo, enquanto as tabelas e o cliente privado do serviço ficam na origem.

Entregue o mapa interno e a ordem segura das mudanças. O inventário não autoriza copiar arquivos, instalar dependências nem compartilhar o mapa.
