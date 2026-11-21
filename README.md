# ZAIP-AIOS Skills

A edição Free reúne 203 skills em português para trabalhar com a marca, o site, as campanhas, as vendas, os dados e o desenvolvimento de uma empresa. Você escolhe entre seis squads e pode começar com uma única equipe.

**[Baixar o plugin v1.0.6 em ZIP](https://github.com/zaip-ai/zaip-aios-plugin/releases/download/v1.0.6/zaip-aios-free-1.0.6.zip)** · [Ver o catálogo de tarefas](CATALOGO-1.0.6.md) · [Ler o relatório de validação](VALIDACAO-1.0.6.md)

## Primeiro uso

Com o plugin disponível e a pasta da empresa aberta no Codex, diga **“Prepare este projeto para minha empresa”**. Conte o que quer resolver e escolha as equipes. Por exemplo, “Quero organizar os pedidos de orçamento. Comece com Vendas e governança”.

Ao escolher os squads, o onboarding prepara os perfis dos especialistas na pasta do projeto. Cada perfil usa o nome completo do ZAIP, como **Gui quality assurance lead zaip agent**. Se duas equipes dividem um especialista, basta um perfil. Você pode conduzir a tarefa no mesmo chat e delegar quando fizer sentido.

Os próximos chats com acesso à pasta podem consultar a ficha da empresa e os materiais vigentes por área. Para retomar, peça **“Continue de onde paramos”**. [Guia da primeira conversa](plugins/zaip-aios-free/skills/entender-projeto/assets/manual/COMECE-AQUI.md)

## Conectar e publicar no GitHub

Peça **“Conecte esta pasta ao meu repositório no GitHub”** e informe o repositório quando necessário. O setup aproveita a identidade SSH configurada para a pasta e adota `origin` e `main` como padrões.

Depois, **“Faça deploy no GitHub”** revisa os arquivos da entrega, cria o commit quando há mudanças e faz o push. Por fim, o Codex verifica se o commit chegou à branch de destino. [Setup do GitHub](plugins/zaip-aios-free/skills/configurar-github/SKILL.md) · [Deploy para o GitHub](plugins/zaip-aios-free/skills/deploy-github/SKILL.md)

## Reproduzir a entrega

As fontes portáteis estão em [plugins/zaip-aios-free](plugins/zaip-aios-free/). O ZIP contém o manifesto na raiz e pode ser enviado na modalidade *Skills only*. Os utilitários de manutenção ficam em [tools](tools/). Para empacotar e testar esta versão, execute na raiz com Python 3.11 ou superior.

```sh
python -B tools/manual.py
python -B tools/empacotar.py
python -B tools/testar_pares.py dist/zaip-aios-free-1.0.6.zip
python -B tools/testar_retomada.py dist/zaip-aios-free-1.0.6.zip
```
