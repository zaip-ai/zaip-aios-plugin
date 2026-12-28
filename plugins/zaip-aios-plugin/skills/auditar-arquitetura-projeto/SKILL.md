---
name: auditar-arquitetura-projeto
description: "Audite em leitura a estrutura de pastas, as fronteiras dos módulos e a aderência do código ao padrão de arquitetura ZAIP-AIOS. Priorize desvios com evidência por arquivo."
---

# Auditar a arquitetura do projeto

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

1. Confirme raiz, revisão, superfícies e escopo. Leia o perfil local de arquitetura e stack, manifestos, lockfiles e configuração de build. Compare com as [regras de organização modular](../criar-modulo/references/modulos.md). Registre adaptações aprovadas e diferenças entre o desenho e o código.
2. Siga uma jornada real da entrada ao dado. Verifique a direção `apps → modules → packages`, contratos públicos, dependências circulares, importações privadas, propriedade do armazenamento e separação entre leitura e escrita. Confira o isolamento do Core e dos serviços estratégicos. Aplique ao legado os limites e exceções do perfil vigente.
3. Para complementar a inspeção com Node.js, execute `node scripts/arquitetura.mjs RAIZ` na pasta desta skill, com a raiz absoluta do projeto autorizado. Confira o [analisador local](./scripts/arquitetura.mjs) e seu alcance. Examine à parte aliases, carregamento dinâmico, código gerado, consultas e configuração que a análise estática não resolver. Não execute o código do projeto em uma auditoria apenas de leitura.
4. Entregue os achados por impacto, com arquivo e linha, regra aplicável, consumidor atingido, evidência, correção mínima e como testá-la. Separe infrações confirmadas, exceções vigentes e pontos sem cobertura. Aponte o primeiro passo reversível. Preserve a árvore.

## Alcance da ferramenta

Para JavaScript e TypeScript, configure `ZAIP_TYPESCRIPT` com o caminho absoluto de `lib/typescript.js` de uma instalação confiável do TypeScript 5.9.3 ou deixe a mesma versão em `scripts/node_modules/typescript` na pasta desta skill. Use o analisador da distribuição e nunca carregue um compilador fornecido pelo projeto examinado. A versão do analisador independe da versão adotada pelo produto.

Leia os achados mesmo quando a saída for 0, que indica ausência de erros detectados. O código 1 indica violação e 2 indica falha na execução. O perfil avisa de 401 a 800 linhas e registra erro a partir de 801. Confira exceções de legado manualmente. Nomes e sintaxe dão indícios sobre domínio e CQRS. Confirme-os no comportamento real.

Para listar apenas consumidores e dependências, use [mapear dependências](../mapear-dependencias-codigo/SKILL.md). Para demonstrar que uma parte roda fora da aplicação, use [validar isolamento](../validar-isolamento-modulo/SKILL.md).
