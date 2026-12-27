---
name: validar-contratos-modulos
description: "Valide a compatibilidade de versões de frontend, backend e serviços na transição entre sistemas. Teste contratos de API, eventos e filas durante a convivência e o retorno ao sistema anterior."
---

# Validar contratos entre módulos

Teste produtor novo com consumidor anterior, duplicidade e evento atrasado via definir-contrato-eventos. Para identidade compartilhada confira unificar-usuarios-contas e autorização no objeto de destino.

Consulte o [mapa de dependências](../mapear-dependencias-codigo/SKILL.md). Localize o contrato público versionado, produtor, todos os consumidores e versões ainda suportadas. Inclua aplicativos em cache, trabalhadores assíncronos e retornos de fornecedores. Para testar a extração de um único módulo, use [isolamento](../validar-isolamento-modulo/SKILL.md).

1. Compare nomes, tipos, obrigatoriedade, nulabilidade, unidades, valores permitidos, autenticação, paginação, erros e semântica. Inclua eventos, repetição, ordem e idempotência onde aplicável.
2. Monte exemplos sintéticos de sucesso, vazio, erro, acesso negado e valores de limite. Rode validadores e testes dos consumidores reais em ambiente isolado. Use simuladores na fronteira externa e identifique o que ainda depende de integração real.
3. Cruze produtor antigo e novo com consumidor antigo e novo. Teste requisição e resposta em cada combinação necessária ao rollout e retorno. Justifique as combinações excluídas. Um campo opcional novo pode falhar em um leitor estrito. Valor monetário em centavos no lugar de reais pode passar no schema e romper o cálculo.
4. Para quebra, indique o primeiro consumidor afetado e proponha período de coexistência, adaptador ou versão explícita. Teste leitura de mensagens antigas e retorno da versão anterior antes de remover compatibilidade.

## Convivência e retorno

Defina qual sistema responde por cada leitura e gravação em cada fase da transição. Compare o efeito final nos dois caminhos com os mesmos IDs. Durante a troca, confira que o mesmo evento produz um único efeito. No ensaio de retorno, use também registros e mensagens criados pela versão nova. Se o leitor antigo perder informação necessária, mantenha a transição bloqueada e [planeje a reversão](../planejar-reversao-release/SKILL.md). Retire a ponte somente após confirmar a migração dos consumidores, o tratamento das filas antigas e o fim da janela de retorno.

Exemplo fictício de pedido de 250 centavos. O leitor v1 exige o campo total. O leitor v2 também entende valor. A última linha mostra uma quebra no retorno.

| Fase | Produtor | Leitor | Campos em centavos | Compatível |
| --- | --- | --- | --- | --- |
| Referência | v1 | v1 | total | Sim |
| Convivência | v1 | v2 | total | Sim |
| Convivência | v2 | v1 | total, valor | Sim |
| Nova | v2 | v2 | valor | Sim |
| Retorno | v2 | v1 | valor | Não |

Entregue matriz com versões, fixture, resultado esperado, observado e evidência. Bloqueie avanço se um par necessário falhar ou não tiver teste. Indique a ordem segura de implantação sem alterar contratos ou publicar.
