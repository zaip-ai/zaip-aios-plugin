---
name: iniciar-projeto-software
description: "Inicie um produto de software do zero com estrutura de pastas, primeiro módulo e testes no padrão ZAIP-AIOS. Escolha as superfícies e a stack necessárias."
---

# Iniciar projeto de software

Confirme que o pedido é criar código novo e que o destino está livre. Para preparar ferramentas de uma aplicação existente, use [preparar ambiente](../preparar-ambiente-dev/SKILL.md). Para configurar o próprio ZAIP-AIOS, use [entender projeto](../entender-projeto/SKILL.md).

1. Escolha uma jornada mínima e um resultado observável. Identifique usuários, dados, permissões, restrições e onde o produto vai rodar. Consulte o [perfil técnico de referência](../entender-projeto/assets/manual/development/stack.md) e o [guia de módulos](../criar-modulo/references/modulos.md). Use as tecnologias aprovadas para as superfícies presentes.
2. Planeje um repositório principal por produto ou domínio. Mantenha frontend e backend juntos quando ambos existirem. Defina entradas da aplicação, módulo responsável, contrato público, testes e bibliotecas reutilizáveis. Consuma Core e serviços estratégicos isolados por contratos mínimos. Use simuladores no desenvolvimento local.
3. Para o exemplo em TypeScript com React, Node.js e Hono, na pasta desta skill use Python e o [gerador local](../criar-modulo/scripts/modulos.py) com `python -I -B ../criar-modulo/scripts/modulos.py iniciar DESTINO NOME`. Use caminho absoluto para uma pasta nova, dentro de um diretório existente, e um nome curto para o primeiro módulo, como `calculo-frete`. Pare se houver colisão. Em outro perfil, adapte o desenho à linguagem e ao build escolhidos. Não sobrescreva um projeto existente.
4. Conecte uma jornada aos pontos de entrada. Confira a árvore, versões, inicialização, testes positivos e negativos e build conforme os comandos disponíveis. O [manifesto do exemplo](../criar-modulo/assets/modelo/package.json) exige Node.js 22.13 ou superior. Verifique as versões fixadas no modelo, que podem diferir do perfil de referência. Registre o que o modelo gerou, o que foi integrado, como executar e o que ainda depende de configuração. Criar as pastas, por si só, não comprova funcionamento. Mantenha publicação e infraestrutura fora desta etapa.
