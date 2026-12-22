# Ensaiar uma mudança de pastas

Use o [utilitário de movimentação](../scripts/mover.mjs) em uma cópia local privada, com Node.js 22 e TypeScript 5.9.3 de fonte confiável. Defina `ZAIP_TYPESCRIPT` com o caminho absoluto de `typescript/lib/typescript.js`. A ferramenta lê esse compilador e não instala pacotes.

1. Prepare uma pasta só com código autorizado em UTF-8, incluindo os consumidores e dependências locais da mudança. O recorte inteiro será copiado. Mantenha a origem e a pasta de saída sem outros escritores. Não inclua Git, dependências instaladas, configurações, segredos ou dados reais.
2. Fora da pasta, liste os movimentos em um arquivo JSON. Use caminhos relativos à raiz, com barras normais, sem alterar extensões. Por exemplo, para mover uma regra e preservar o controlador no lugar, use o mapa abaixo.

```json
{
  "movimentos": [
    {"origem": "api/frete.ts", "destino": "modules/frete/regra.ts"}
  ]
}
```

3. Na pasta da skill, simule e confira cada importação relativa e reexportação listada. Só depois de autorizar os destinos e a cópia do recorte execute a segunda linha. A pasta de destino deve ser nova, com pai existente e fora da origem.

```text
node scripts/mover.mjs RAIZ MAPA.json
node scripts/mover.mjs RAIZ MAPA.json --aplicar DESTINO
```

4. Compare a árvore resultante com a original. Confira também consumidores fora do recorte, arquivos públicos de entrada, aliases, rotas, caminhos de recursos e referências em configurações. Rode os testes de caracterização, a verificação de tipos e o build do projeto antes de integrar.

## Alcance e reversão

O script usa a árvore sintática do TypeScript para localizar imports estáticos e reexportações em arquivos `.ts`, `.tsx`, `.js` e `.jsx`. Preserva comentários e strings comuns. Resolve caminhos relativos diretos e por `index`, incluindo o caso de `.js` apontar para uma fonte TypeScript. Referências a pacotes permanecem intactas. Aliases que pareçam nomes de pacotes, caminhos calculados, acessos por sistema de arquivos e arquivos fora da pasta exigem revisão manual.

Links, colisões, fontes ausentes, referências relativas ambíguas, declarações `.d.ts`, `require` e imports dinâmicos bloqueiam a operação. Use nomes simples em ASCII. O limite é de 1.024 arquivos, com até 2 MiB por arquivo e 32 MiB no total.

A origem fica intacta. Em falha de escrita o utilitário tenta remover apenas os itens que criou. Se houver aviso de saída parcial, isole o destino e confira os arquivos antes de limpar. Para reverter um ensaio concluído, mantenha o consumo da origem e descarte somente a cópia verificada. A ferramenta não altera o Git nem comprova a equivalência funcional.
