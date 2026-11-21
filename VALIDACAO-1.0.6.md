# ZAIP-AIOS Skills 1.0.6

Validação da configuração de equipes e da entrega no GitHub

Ao preparar o projeto, a pessoa informa a finalidade e escolhe uma, algumas ou todas as seis equipes. Essa escolha já configura os especialistas no projeto com o nome completo do ZAIP, como “Gui quality assurance lead zaip agent”.

## Escolha de equipes e retomada

A configuração reúne os integrantes das equipes escolhidas antes da pergunta sobre o primeiro foco. Um especialista compartilhado recebe um único perfil. Quem escolhe todas as equipes prepara os 23 perfis e pode começar o trabalho por uma só.

Ao continuar na mesma pasta, a skill lê a seleção salva, reutiliza os perfis equivalentes e completa os ausentes. Preserva personalizações em conflito e informa o que precisa de decisão. O Codex pode reconhecer novos perfis na próxima sessão do projeto.

## Configuração e publicação no GitHub

“Conecte esta pasta ao GitHub” aciona configurar-github. A skill confere o repositório, a identidade SSH da pasta e o destino de leitura e escrita. Usa origin e main por padrão e respeita as convenções já adotadas no projeto.

“Faça deploy no GitHub” aciona deploy-github. A skill revisa os arquivos da entrega, faz commit das mudanças, envia os commits pendentes e confere a versão recebida no GitHub. Uma entrega idêntica já publicada dispensa novo commit.

## Verificações executadas

Na extração limpa, os 998 arquivos coincidiram com as fontes. As 203 skills passaram na validação de formato. O Codex 0.145.0 reconheceu e instalou o plugin em um perfil temporário, e os arquivos instalados coincidiram com o ZIP.

A retomada foi testada em pastas de exemplo, inclusive com equipes sobrepostas, repetição da configuração e recuperação de conflito. Os dez grupos de testes de conferência entre Word e Markdown passaram.

## Distribuição

Arquivo zaip-aios-free-1.0.6.zip · 2.100.374 bytes · modalidade Skills only.

SHA-256 83c119342ad472a550f16f6facea7f34f406dabdefa6d4f116286a80d0401dec
