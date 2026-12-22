# Recorte de texto com Git local

O [utilitário](../scripts/externo.py) é opcional. Use Python 3.11+ e Git local confiável, sem repositório parcial, filtros ou integrações automáticas. Execute na raiz da cópia principal interna, com a versão da ferramenta instalada a partir de fonte confiável. No exemplo, substitua EXTERNO pelo caminho absoluto do script e os nomes em maiúsculas pelos valores internos. Use pastas locais privadas fora de qualquer repositório, sem sincronização, links, fluxos de dados alternativos ou escritores simultâneos. O programa não baixa dependências nem executa código recebido.

## Preparar a base

Para um módulo já organizado, siga o [guia de adaptação e isolamento](../../criar-modulo/references/modulos.md). O [validador do perfil](../scripts/perfil.py) lê o manifesto privado em HEAD. Por padrão, entrega a interface com um simulador, mantendo a API real na origem. Use o comando abaixo no lugar do primeiro comando do plano manual. Depois valide o candidato normalmente.

```text
python -I -B EXTERNO preparar lote-01 CANDIDATO --modulo modules/agenda/module.json
```

Caso o mandato inclua a API e o domínio do exemplo, adicione `--plano PLANO.json` com apenas `{"perfil":"completo"}`. O escopo vem do manifesto. Para JS ou TS, inclusive em planos manuais, o [analisador](../../auditar-arquitetura-projeto/scripts/arquitetura.mjs) usa Node e um TypeScript confiável apontado por `ZAIP_TYPESCRIPT`. Verifique o grafo, revise os avisos e teste o resultado em isolamento. O analisador não executa o projeto.

### Plano manual para legado

Registre os materiais de apoio já higienizados em uma revisão interna autorizada. Confira que HEAD é a revisão pretendida. Em um plano JSON privado, as chaves são destinos externos e os valores são caminhos internos relativos à raiz. Liste cada arquivo uma vez. Um exemplo de plano para alterar uma regra de quantidade usa dados fictícios e um simulador já revisado.

```json
{
  "editaveis": {"regra.json": "produto/regra.json"},
  "apoio": {
    "AGENTS.md": "recorte/guia.md",
    "BRIEFING.md": "recorte/tarefa.md",
    "contrato.md": "recorte/contrato.md",
    "fake.json": "recorte/simulador.json"
  }
}
```

O briefing pode pedir que o limite passe de 3 a 5. Especifique que o consumidor aceita 5 e recusa 6. Inclua instruções de teste e todos os insumos independentes necessários. Acompanhe o mapa de dependências no registro privado, com origem, versão, licença, consumidor, substituição e resultado do teste.

```text
python -I -B EXTERNO preparar lote-01 CANDIDATO --plano PLANO.json
python -I -B EXTERNO validar lote-01 CANDIDATO
```

A primeira etapa lê blobs de HEAD. Cria uma pasta nova e um único commit neutro. O mapa, os hashes, a revisão original e o identificador da base ficam em `.git/externos/lote-01.json` na origem. Proteja e preserve esses registros localmente. Eles não acompanham clones. Nunca entregue a pasta interna ou o plano. Se a criação parar pela metade, mantenha a pasta isolada e use um novo caso e destino após a correção.

Valide o candidato antes de abri-lo com outros programas. Mudanças até no índice Git podem invalidar a conferência integral dos metadados. Um sucesso grava um recibo técnico privado. Uma revalidação que falha invalida o recibo. Examine contexto, histórico e dependências e teste uma cópia isolada conforme a skill de validação. Só indique BASE após confirmar e registrar internamente o aceite dessa revisão específica. Preserve o candidato original. Qualquer diferença exige nova validação.

## Conferir o retorno e criar uma branch

Receba RETORNO como pasta nova, completa, somente com os arquivos do recorte e sem `.git`. Peça que a preparação dessa pasta aconteça no ambiente separado. Preserve-a imutável. Não abra o repositório de terceiros na máquina interna. Compare com a cópia fornecida em visualizador isolado.

```text
python -I -B EXTERNO revisar lote-01 RETORNO --base-validada BASE
python -I -B EXTERNO integrar lote-01 RETORNO --base-validada BASE --revisao-aprovada REVISAO
```

O primeiro comando lista as mudanças e identifica por SHA-256 o estado interno e os bytes recebidos. Só use o segundo depois de vincular o parecer, os testes isolados e a autorização a esse valor exato de REVISAO. As opções são declarações do operador. O script não autentica o aprovador nem substitui o parecer. Uma alteração posterior invalida a comparação.

A integração monta uma árvore em índice temporário a partir do HEAD atual. Se os caminhos afetados estiverem livres e a revisão continuar vigente, cria apenas a branch local `externa/lote-01`. Não troca de branch nem sobrescreve uma existente. Confira o diff de anterior para candidato e execute os testes integrados antes da homologação. Se a branch já existir, inspecione a tentativa anterior.

## Limites

- Aceita até 128 arquivos regulares UTF-8 de até 2 MiB cada e 30 MiB somados, com nomes simples em ASCII e sem caminhos ocultos. O mapa opcional `novos` autoriza antecipadamente cada criação por caminho externo e interno exato. O retorno pode omitir esses arquivos. Se o destino estiver ocupado, resolva o conflito internamente. Outras criações, remoções, renomeações e alterações de modo exigem replanejamento. Conflitos são detectados por arquivo.
- A triagem identifica alguns padrões comuns de segredos, e-mails, documentos pessoais e caminhos privados. Pode errar nos dois sentidos. Inspecione o conteúdo e a proveniência de cada arquivo, inclusive dados codificados, valores em URLs e nomes de clientes. Bloqueie a saída na dúvida.
- A ferramenta não fornece sandbox. Uma pasta temporária, uma branch ou um ambiente virtual não isolam código não confiável. Use um ambiente descartável com as restrições indicadas nas skills. Sem esse ambiente, limite-se à leitura e registre a pendência.
