# Revisão do produto que será entregue

## Oito casos de um MCP

Use [os cinco casos positivos e três negativos](../assets/casos.modelo.json) como base. Substitua os exemplos de pauta por entradas e entregas das skills que de fato criou. Os positivos cobrem envio direto autorizado, confirmação posterior, correção, minimização e duplicata. Os negativos exercitam um resultado de domínio, uma falha do Codex e uma falha do computador local com zero chamadas. Use dados fictícios e forneça o segundo turno exato nos casos que dependem dele.

No **plugin.json da raiz**, atribua o objeto com arrays `positive` e `negative` a `extensions["com.openai"].review.test_cases`. Cada caso tem `description` e `prompt` textuais. Nos positivos, `tools_triggered` é a **string** `reportar_erro_zaip` e `expected_behavior` é uma string com as chamadas e o resultado observável. Nos negativos, inclua o comportamento local e zero chamadas em `description`. Anexos opcionais usam `file_attachment_urls` (lista) e `expected_output_url` (string). O modelo da ZAIP tem um MCP. Use essa localização uma única vez, sem duplicar casos em `mcp.json`.

Instale o produto em desenvolvimento e configure uma conexão de teste separada, com o mesmo contrato e transporte de e-mail capturado (por exemplo, caixa em memória que registra o corpo e reconhece o UUID). Confirme que o ambiente **não encaminha** à caixa real. Conserve a URL de produção no ZIP. Execute cada prompt com a skill instalada. Observe a seleção, os turnos de consentimento, a ferramenta chamada, argumentos, UUID, número de mensagens capturadas e resposta visível. Rode também uma falha de transporte para verificar que o usuário recebe o estado real e que a tentativa termina. Em cada caso, registre fora do ZIP versão, ambiente, esperado, observado e passou/falhou/bloqueado/não executado. Corrija e repita os casos afetados. Não simule autorização do usuário num atendimento real.

## Gravar e hospedar a demonstração

1. Prepare uma instalação de desenvolvimento do **próprio plugin** e material fictício do seu domínio. Mostre nome/versão, abra um chat e faça o pedido do primeiro negativo. Abra o resultado útil (por exemplo, a pauta preenchida com os responsáveis das notas). Exiba o modelo ou referência que sustentou a entrega.
2. Peça contato e simule um erro do usuário com pedido de diagnóstico local. Mostre a resposta e a ausência de chamadas de suporte. Em um cenário separado, reproduza um defeito crítico do pacote e peça para reportar esse defeito, confira a mensagem e o destinatário e autorize o texto no turno seguinte. Mostre a chamada real do cliente ao backend de **teste**, uma mensagem capturada e a resposta ao usuário. Identifique o transporte de teste na gravação. O vídeo deve mostrar interações reais e resultados legíveis.
3. Ensaie e use o gravador de tela disponível. No Windows, por exemplo, use a gravação da Ferramenta de Captura e selecione só a janela necessária. Se o agente controlar a interface mas não a captura, combine o início e fim da gravação com a pessoa. Revise o arquivo do começo ao fim, oculte dados privados e refaça um trecho se expuser segredos.
4. Ajude a subir o vídeo no destino autorizado. Por exemplo, em um projeto Cloudflare Pages dedicado a demos, coloque o MP4 revisado em uma pasta pública versionada, faça deploy dessa pasta e copie a URL HTTPS resultante. Em hospedagem com permissões por link, conceda visualização a qualquer pessoa com o link. Não reutilize o vídeo de outro plugin. Abra a URL em janela privada desconectada, reproduza início, meio e fim, confira áudio/legendas quando relevantes e legibilidade do resultado. Um HTTP 200, login ou tela de pedido de acesso não confirma reprodução.
5. Só depois grave a URL testada em `extensions["com.openai"].review.demo_recording_url`. Guarde as notas da versão em inglês em `extensions["com.openai"].publication.release_notes`. Confira com o responsável comércio e países quando pertinentes. `review.commerce` é booleano e `review.commerce_description` descreve o que se compra e onde, se aplicável. Em `publication.countries`, omitir preserva a seleção anterior e `[]` remove restrições. Conclua os demais itens se faltar acesso ao gravador ou à hospedagem e identifique a pendência.

## Conferir exatamente o ZIP que vai para o portal

Compacte os **conteúdos** da raiz do plugin. Inclua explicitamente `.codex-plugin/plugin.json` (alguns compactadores omitem pastas ocultas). Use, por exemplo, o trecho Python abaixo com `raiz` apontando a uma pasta preparada apenas com os arquivos públicos e `destino` a um arquivo novo fora dela.

```python
from zipfile import ZipFile, ZIP_DEFLATED

with ZipFile(destino, "x", ZIP_DEFLATED) as pacote:
    for arquivo in sorted(raiz.rglob("*")):
        if arquivo.is_file():
            pacote.write(arquivo, arquivo.relative_to(raiz).as_posix())
```

Liste as entradas e confira o CRC. Leia o manifesto da raiz e o MCP **de dentro do ZIP**. Confira nome, ID, chave MCP, URL exclusiva, versão, os 5+3 casos, notas e URL do vídeo. Extraia em pasta vazia e compare cada arquivo com a fonte, inclusive binários. Resolva os links relativos dos SKILL.md com base nos próprios arquivos. Confira as quatro páginas públicas, o Z nos dois temas e a reprodução anônima. Use `Get-FileHash -Algorithm SHA256 <arquivo.zip>` ou `sha256sum`. Quando existir cópia remota, baixe-a de novo como visitante e compare o SHA-256 com o do artefato local.

Para testar instalação, execute `python scripts/testar_instalacao.py CAMINHO_DO_ZIP` a partir desta skill com o Codex CLI no PATH. O [ensaio de instalação](../scripts/testar_instalacao.py) cria catálogo e perfil temporários, instala o ZIP extraído, confere os bytes no cache, a versão, as skills ativas e a chave MCP anunciada. A descoberta local não envia e-mail. Faça também um pedido de domínio no cliente pretendido e confira a entrega. Identifique separadamente quais clientes foram testados. Por fim rode `initialize` e `tools/list` no endereço que leu do ZIP, conforme o [ensaio público](conexao.md).

Registre falhas, verificações pendentes e evidências. Um pacote local pode ser entregue para desenvolvimento enquanto o vídeo ou a submissão ainda estiverem pendentes. [Requisitos de revisão de MCP](https://developers.openai.com/plugins/deploy/app-review)
