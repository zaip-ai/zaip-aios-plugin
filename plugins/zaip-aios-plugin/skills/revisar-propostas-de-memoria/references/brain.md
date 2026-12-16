# ZAIP Brain em projeto preparado

Na raiz com o setup ativo, execute `python -B .agents/tools/brain.py ACAO`. O [programa](../../entender-projeto/scripts/brain.py) recebe um objeto JSON pela entrada padrão. Use dados autorizados em memória. Não grave propostas em arquivos temporários. Confirme a empresa e a raiz antes de ler. As três primeiras ações são consultas.

## Selecionar e sintetizar

Para `selecionar`, indique explicitamente textos UTF-8 em `docs`, `.agents/context` ou `.agents/memories`. Informe o mesmo recorte junto com a propriedade `base` devolvida na rodada anterior. Reuse a base apenas no chat e para a mesma empresa e pasta. Sem base, comece pelas fontes prioritárias.

```json
{"empresa":"Lume","fontes":["docs/ata.md",".agents/context/product/README.md"]}
```

Confira `ler`, `ausentes`, `fora_do_recorte` e `bytes_lidos`. A triagem compara metadados e calcula SHA-256 ao reler. Use `"integral":true` quando precisar confirmar tudo ou suspeitar de datas preservadas. Leia PDFs, Word, sites e chats externos com as ferramentas autorizadas. Mantenha URL, página ou ID, data e versão verificável. Não copie textos inteiros para o projeto.

Em `sintetizar`, forneça afirmações extraídas e verificadas pelo agente. Para incorporar descobertas, passe a saída anterior em `anterior`. Cada assunto inclui o escopo. O programa reúne referências idênticas e sinaliza versões diferentes em `revisar`. Confira a semântica, as exceções e a validade. Uma variante antiga continua disponível para conferência.

```json
{"empresa":"Lume","novos":[{"assunto":"Piloto do produto A","texto":"Só equipe interna","vigencia":"até 30/06/2026","fontes":["Ata de 12/05/2026, p. 2"]}]}
```

## Prever e registrar

Use `prever` com o ID real do chat. Um item de `analise` ou `decisao` registra histórico. Um item de `contexto` registra uma decisão aprovada e atualiza um trecho único de um Markdown existente na pasta da área. Confira o mapa do projeto. Para criar fonte nova ou reconciliar documentos pareados, siga as skills de memória e o fluxo da área. Mostre cada destino extra e respeite o escopo aprovado.

```json
{
  "empresa":"Lume","chat":"chat-exemplo",
  "itens":[
    {"id":"A1","tipo":"contexto","area":"product","texto":"Teste restrito à equipe piloto","fonte":"Lume, ata de 12/05/2026, p. 2","origem":"docs/ata.md","arquivo":"README.md","anterior":"Teste em aberto","vigencia":"até 30/06/2026"},
    {"id":"A2","tipo":"analise","area":"growth","texto":"A oferta pública menciona o canal direto em maio.","fonte":"Lume, página de oferta consultada em 12/05/2026","versao_externa":"revisão 32"}
  ]
}
```

Confira o texto e as referências da saída. Guarde a `assinatura` de cada item no chat. Ela vincula a prévia aos dados e revisões, sem autenticar a pessoa. Para origem local, o programa relê os bytes. Para origem externa, o agente deve consultar novamente a fonte antes de registrar e fornecer a versão atual. Se faltar acesso ou a revisão tiver mudado, suspenda o item.

Após a resposta explícita da pessoa, passe a `registrar` as mesmas propriedades da prévia apenas com os itens liberados. Inclua `"por":"responsável que aprovou"` e `"aprovados":{"A1":"assinatura de A1 na prévia"}`. Use uma alteração por documento em cada rodada. Não use uma assinatura gerada depois da resposta para autorizar outro texto. Para fatos independentes, prossiga com os itens que continuam válidos.

O registro usa [os recibos da conversa](../../entender-projeto/references/conversations.md). Confira `recibos` e, se houver falha parcial, `pendente`. Cada item tem um marco próprio. Verifique `status` e conclua somente o que falta. Para uma mudança já registrada, confira o recibo existente. Não duplique a conclusão em nova tarefa ou conversa.
