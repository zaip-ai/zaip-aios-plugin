# Requisitos do projeto

Para usar o ZAIP-AIOS com memória na pasta, abra o projeto no Codex com o plugin habilitado. O instalador precisa de Python 3.11 ou superior e permissão de escrita. A fila exige que os executores compartilhem a mesma pasta física em disco local e que o processo mantenha a sessão aberta.

Para campanhas, análises e documentos, basta ter acesso às fontes usadas na entrega. Peça **“Instale os plugins salvos deste projeto”** para conferir as integrações recomendadas. A conexão de cada conta é individual.

## Se o projeto inclui software

| O que conferir | Fonte |
| --- | --- |
| Linguagem, bibliotecas e versões | Manifesto e arquivo de dependências resolvidas, como `package.json` e `package-lock.json`. |
| Ambiente de execução | Compare a versão declarada com a instalada na máquina de build. Em Node.js, confira `.node-version` e `node --version`. |
| Landing page nova | Consulte `assets/template/` na skill `criar-lp-com-template-padrao` para as versões de Astro, React, Vite e TypeScript. |
| API, filas ou infraestrutura | Consulte `assets/manual/development/stack.md` na skill `entender-projeto` para referências de Hono, Redis, BullMQ e Terraform. |

O instalador do ZAIP-AIOS não instala essas dependências. Para descobrir as escolhas da equipe, execute `python .agents/tools/task_queue.py mapa` e abra a fonte de `development`. Confira as regras de Tecnologia, inclusive `.agents/context/technology/rules/development/plugin-policy.md` quando aplicável. Guarde a escolha em Decisões e a arquitetura vigente em `.agents/context/technology/knowledge/architecture/` com versão e fonte. Guarde o resultado do teste na tarefa.
