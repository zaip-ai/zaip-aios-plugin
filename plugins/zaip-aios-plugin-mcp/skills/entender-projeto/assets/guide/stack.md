# Stack do projeto

O setup do ZAIP-AIOS prepara o contexto, a memória, os guias e os perfis dos agentes. A stack de desenvolvimento depende do que o projeto entrega. Uma equipe de marketing pode organizar campanhas e tarefas usando apenas o setup do plugin. Para construir uma landing page, entram também o runtime e as dependências do template.

## Para usar o plugin no projeto

| Dependência | Função | Versão padrão ou requisito |
| --- | --- | --- |
| Codex | Carrega as skills e os perfis locais. Oferece delegação e agendamento conforme os recursos disponíveis na sessão. | O plugin usa a instalação de Codex da equipe. |
| Python | Executa o setup e os utilitários locais de fila e memória. | Python 3.11 ou superior para o setup. |
| Sistema de arquivos local | Guarda conversas, PRDs e specs em Markdown, tarefas em JSON e as travas de execução da fila. O Kanban é calculado a partir das tarefas. | Recurso do sistema operacional. A tomada exclusiva requer que os executores compartilhem o mesmo checkout físico local. |

## Para desenvolver sites, aplicações e serviços

Na tabela, **template** identifica uma versão declarada nos arquivos da landing page que acompanha o plugin. **Referência** identifica uma escolha do manual de desenvolvimento para projetos que precisam daquela tecnologia. O setup deixa a instalação dessas dependências a cargo do projeto.

| Dependência | Função | Versão padrão ou referência |
| --- | --- | --- |
| TypeScript | Linguagem e verificação de tipos. | 7.0.2 no template |
| Vite | Servidor de desenvolvimento e build da aplicação web. | 8.1.6 no template |
| Astro | Páginas do site e geração da landing page. | 7.2.8 no template |
| React | Componentes interativos da interface. | 19.2.7 no template |
| React DOM | Renderização dos componentes React no navegador. | 19.2.7 no template |
| Node.js | Executa as ferramentas de desenvolvimento e build. Também pode executar o backend. | O template seleciona a linha 24 em `.node-version` e declara `>=22.19.0` em `engines.node`. Para backend, o manual usa 24.19.0 como referência. |
| Hono | Rotas e middleware de uma API HTTP. | 4.13.11 de referência |
| Redis (cliente JavaScript) | Conecta a aplicação ao Redis para cache e estado temporário. | 6.2.1 de referência para o pacote npm `redis`. A versão do servidor depende do ambiente. |
| BullMQ | Processa jobs em segundo plano usando Redis, com workers e tentativas de reexecução. | 6.2.0 de referência para o pacote npm `bullmq` |
| Terraform CLI | Provisiona a infraestrutura declarada pela equipe. | 1.16.1 de referência para projetos com infraestrutura gerenciada por Terraform |

## Como conferir a stack adotada

1. Em um projeto existente, leia o manifesto e o arquivo de lock da aplicação. Por exemplo, `package.json` declara as dependências e `package-lock.json` registra as versões resolvidas. Para o runtime, compare `.node-version` com `node --version` na máquina que fará o build.
2. Para uma landing page nova, consulte os arquivos em `assets/template/` da skill `criar-lp-com-template-padrao`. Para uma API ou um worker, consulte `assets/manual/development/stack.md` da skill `entender-projeto` e selecione os componentes necessários.
3. Para documentar uma escolha, execute `python .agents/tools/fila.py mapa` na raiz e localize a área de desenvolvimento. Em projetos novos, as decisões de arquitetura ficam em `.agents/context/development/architecture/`. Registre a tecnologia adotada, sua função e a fonte da versão. Na tarefa, registre o comando de teste ou build e o resultado observado.
