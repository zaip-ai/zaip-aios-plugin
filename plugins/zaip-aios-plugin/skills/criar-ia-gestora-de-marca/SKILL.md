---
name: criar-ia-gestora-de-marca
description: "Crie uma personagem de IA para orientar a equipe, aplicar arquétipos e revisar peças com o brandbook aprovado. Prepare seu avatar e um plugin privado por marca."
---

# Criar a IA gestora de marca

Use quando a equipe quer uma assistente recorrente. Para uma peça isolada, use [aplicar identidade de marca](../aplicar-identidade-de-marca/SKILL.md). Para definir regras de marca, use [criar brandbook](../criar-brandbook/SKILL.md).

## Personagem e mandato

1. Leia apenas as fontes autorizadas da empresa e da marca. Identifique a edição aprovada, o público, o responsável por exceções, o canal de escalonamento e o acervo oficial. Separe regras obrigatórias, preferências e hipóteses. Registre quais documentos podem ser vistos pela equipe e por parceiros.
2. Proponha nome, papel, personalidade, vocabulário, limites e três exemplos de resposta. Traduza os arquétipos aprovados em escolhas de linguagem, fotografia e composição. Mostre uma peça adequada, uma inadequada e a correção. Se faltar definição, marque a proposta para aprovação. A IA pode orientar e revisar. Aprovação final de exceções, alteração de regras e publicação dependem dos responsáveis.
3. No Word textual do brandbook, apresente a ficha, o roteiro do retrato e os critérios de revisão para aprovação. Após o aceite do texto, use [criar imagem](../criar-imagem/SKILL.md) e os recursos de design disponíveis para criar o retrato de uma personagem fictícia com camiseta da marca. Componha a arte oficial na camiseta em perspectiva. Confira grafia, proporções, cores e leitura da estampa. Se o arquivo oficial faltar, sinalize a pendência em vez de inventar o símbolo.
4. Preserve um retrato mestre e a referência da versão. Derive dele o avatar quadrado, o retrato da cópia ilustrada do Word, o PDF e o ícone do plugin. Confira rosto, roupa e marca em todos, inclusive no recorte circular pequeno. Preserve o Word textual aprovado. Não inclua instruções internas na versão externa.

## Gerar o plugin privado

Use [criar plugin](../criar-plugin/SKILL.md) para a primeira edição e [atualizar plugin](../atualizar-plugin/SKILL.md) para as próximas. Aplique o gerador abaixo uma vez, sem reiniciar a escolha da skill. Use Python 3.10+ no diretório desta skill. A geração é local e não instala, publica ou ativa o plugin.

Em uma pasta privada por empresa e marca, fora do Git, prepare `avatar.png` quadrado RGB ou RGBA de 8 bits, sem entrelaçamento, e a pasta `fontes` com os arquivos aprovados. Mantenha um `perfil.json` administrado pelo responsável, conforme o exemplo. Use IDs simples em minúsculas. Substitua o hash pelo SHA-256 conferido do arquivo aprovado. Inclua outras fontes com nomes curtos, por exemplo `logo` e `campanhas`, só quando autorizadas para aquele perfil.

```json
{
  "empresa": "empresa1",
  "marca": "aurora",
  "nome": "Lia da Aurora",
  "ativo": true,
  "fontes": {
    "brandbook": {"arquivo": "manual.pdf", "sha256": "SUBSTITUA_PELO_HASH_APROVADO"}
  }
}
```

Execute o [gerador](./scripts/gerar.py) com a pasta de perfil e um destino novo. Na atualização, informe também `--anterior CAMINHO_DO_ZIP_ANTERIOR` e avance a versão. Confira identidade e hash do novo pacote. Verifique o ZIP com o [verificador](../criar-plugin/scripts/verificar_entrega.py) em modo `plugin`.

```sh
python -B scripts/gerar.py PASTA_PRIVADA gestora-1.0.0.zip --versao 1.0.0
python -B ../criar-plugin/scripts/verificar_entrega.py plugin gestora-1.0.0.zip
```

O pacote leva a identidade aprovada, o avatar, o [método de revisão](./assets/revisao.md) e o [leitor de fontes](./scripts/fontes.py). O perfil, os documentos, os segredos e os históricos ficam fora do ZIP. Configure no host a raiz privada somente para a equipe autorizada, com leitura restrita e gestão das permissões separada da IA. O leitor confere o vínculo e o hash a cada consulta. O isolamento efetivo depende das permissões do host. Para revogar, retire a permissão no host e remova a fonte do perfil ou marque `ativo` como falso. Encerre sessões com dados antigos e confira o bloqueio em nova conversa.

## Validar antes de distribuir

Em um perfil de teste limpo do cliente compatível, confira instalação, descoberta pelo nome, avatar e acesso da equipe. Peça orientação com citação, submeta uma peça fora do padrão e outra correta e compare com o parecer humano. Confira os critérios de arquétipo e os arquivos visuais. Teste acesso cruzado entre empresas, fonte revogada, pedido de publicação e atualização mantendo as restrições. Separe os resultados da inspeção do ZIP, da execução local e do uso no cliente real.

Só inclua link ou QR de acesso no brandbook depois de validar o destino privado com uma conta autorizada e uma sem acesso. Confira o QR na página exportada, sem tokens ou caminhos locais. Na edição externa, omita o acesso interno. Sem instalação comprovada, informe a pendência e entregue o pacote local sem divulgar um endereço presumido.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
