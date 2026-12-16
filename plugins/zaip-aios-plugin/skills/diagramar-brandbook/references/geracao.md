# Produção local em A4 paisagem

Use Python 3.11+ com reportlab, Pillow e pypdf. Para QR, inclua qrcode. Em um ambiente autorizado com esses módulos, execute `python -B scripts/brandbook.py roteiro.json nova-edicao` a partir da skill. O diretório pai deve existir. O script entrega dois arquivos separados e confere paginação e destinos internos. Renomeie com marca, ano e versão ao entregar. Para outra tipografia, alfabetos fora de Windows-1252 ou projetos especiais, use um editor de design com o mesmo roteiro.

Mantenha roteiro e fontes na pasta privada do projeto. O agente prepara o JSON após ler o Word aprovado. O script verifica os bytes do Word e dos ativos. Não interpreta as decisões humanas nem compara semanticamente o conteúdo. Confira registro, textos, imagens e direitos por edição. Se algo mudou, pare e reconcilie. Use o SHA-256 hexadecimal minúsculo dos arquivos originais na mesma pasta. Somente imagens PNG ou JPEG finais, já com a marca oficial aplicada onde necessário. Um retângulo de cor com legenda não substitui um mockup.

```json
{
  "marca": "Marca de exemplo",
  "versao": "2027 / v1.0",
  "cor": "#FDD255",
  "aprovacao": {"word":"base.docx","sha256":"HASH","registro":"ID da decisão","responsavel":"Quem aprovou"},
  "logo": {"arquivo":"marca.png","sha256":"HASH","edicoes":["interna","externa"]},
  "paginas": [
    {"capitulo":1,
     "interna":{"titulo":"Como atendemos","texto":"Texto aprovado para a equipe."},
     "externa":{"titulo":"Como apresentar a marca","texto":"Orientação para parceiros."}},
    {"capitulo":2,
     "interna":{"layout":"roda","titulo":"Personalidade","texto":"Escolhas de linguagem e limites.","arquetipos":{"Sábio":null}}},
    {"capitulo":5,
     "interna":{"layout":"retrato","titulo":"IA gestora","texto":"Função e limites.",
     "imagem":{"arquivo":"retrato.png","sha256":"HASH","edicoes":["interna"]}}}
  ]
}
```

O fragmento acima ilustra a estrutura. Para capa fotográfica, acrescente no nível superior `capas` com as chaves `interna` e `externa` apontando cada uma para um objeto de imagem com os mesmos campos do logo. Confira o recorte vertical do lado direito. Complete os cinco capítulos em ordem nas duas edições. Repita seções conforme a empresa. Cada item tem um objeto por audiência liberada. Se omitir `externa`, o conteúdo só aparecerá na edição interna. Jamais reutilize registros internos por omissão. Marca, versão, cor e logo de capa são comuns e precisam estar liberados. Não inclua informação sigilosa em títulos, imagens, QR, metadados ou destinos compartilhados.

| Layout | Campos além de titulo |
|---|---|
| texto | texto com parágrafos curtos |
| retrato | texto e imagem com arquivo, sha256 e edicoes |
| galeria | imagem de aplicação já produzida e revisada |
| paleta | texto e cores, lista de até seis códigos hexadecimais |
| roda | texto e arquetipos, objeto com pesos somando 100 ou todos nulos |
| acesso | texto, url HTTPS, rotulo e verificado verdadeiro somente após validar o destino para aquele público |

O gerador não abre endereços. Confira cada destino e código com o perfil previsto. Revise visualmente cada PDF, inclusive sumário, roda e imagens. Refaça as páginas que exigirem ajustes. Distribua apenas os arquivos autorizados.
