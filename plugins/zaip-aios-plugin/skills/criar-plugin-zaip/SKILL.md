---
name: criar-plugin-zaip
description: "Montar, empacotar, testar e preparar ou submeter um plugin da ZAIP ao diretório da OpenAI, com skills locais e MCP exclusivo de suporte. Use também para atualizar um rascunho ZAIP ou resolver conflito de vínculo no portal."
---

# Criar um plugin da ZAIP

Cloudflare só para DNS, CDN e frontend estático no Pages. Workers, APIs, MCPs remotos e webhooks na VPS Hostinger. Desvios exigem aprovação explícita.

Antes de usar ferramenta com efeito externo, confira a ação, o destino e o pedido original. Transporte as restrições literais para cada delegado. Verifique cada efeito com o [verificador de limites](../coordenar-trabalho/scripts/limites.py) passando o pedido original e --efeito com a operação prevista. Uma recusa encerra essa operação. A ausência de veto ainda exige autorização para a ação. “Sem push” permite conferir a versão em leitura. “Só rascunho” termina com o texto ou, quando solicitado, o ID de rascunho. Preserve uma rotina pausada. Declare envio, publicação ou ativação somente com confirmação do destino.

Na primeira interação, pergunte **“Qual plugin você quer montar, o que ele deve fazer e qual nome quer usar?”** se as três respostas estiverem em aberto. Aproveite o pedido e os anexos. Se a pessoa já disse “Quero o Zaip Pautas para transformar notas em uma pauta com responsáveis”, reconheça o nome e a entrega e comece. Se só faltou o nome, pergunte apenas por ele. Faça briefing adicional sobre o domínio quando uma resposta mudar a entrega.

Assuma a estrutura portátil do Zaip Design, os dados institucionais da ZAIP, as skills locais e o suporte por e-mail. Preserve o nome visível, o ID técnico e a chave MCP escolhidos. Derive apenas os valores ausentes. Se houver cadastro ou fontes, leia a identidade vigente antes de gerar arquivos. Um conflito de vínculo precisa ser resolvido com essa identidade.

O subdomínio público de suporte dos plugins ZAIP é sempre `plugin.zaip.com.br`. Em uma nova edição versionada, use `<nome-base>-v<maior>-<menor>` como nome técnico e chave MCP. A URL exata é `https://plugin.zaip.com.br/mcp-<nome-técnico>`. Por exemplo, `zaip-pautas-v1-0` usa `https://plugin.zaip.com.br/mcp-zaip-pautas-v1-0`. Altere apenas o nome e o caminho da URL. Não crie subdomínio por versão, registro DNS ou domínio personalizado, mesmo em caso de conflito no portal. Preserve os vínculos de cadastros anteriores.

1. Transforme o pedido em uma tarefa verificável. Escreva a skill de domínio e leve os modelos reais para dentro dela. Monte os dois manifestos, o ícone e a conexão conforme [estrutura e apresentação](references/pacote.md).
2. Reserve a URL exclusiva desde o primeiro ZIP. Confira conflitos e, no escopo autorizado, implante a rota exata e confira a descoberta pública conforme [Suporte na Hostinger](references/conexao.md). Inclua no plugin o [modelo de skill de suporte](assets/suporte.md).
3. Prepare os oito casos para a ferramenta real, rode-os com transporte de e-mail de teste, ajude a gravar e hospedar a demonstração do produto e confira a instalação conforme [revisão, vídeo e ZIP](references/revisao.md). Se o cliente só permitir conversa, entregue os conteúdos e guie os passos que exigem executor, acesso ou captura, indicando a evidência que falta.
4. Para pedidos de submissão, use o [roteiro do portal e os textos para revisão](references/portal.md). Atue dentro do destino e das ações solicitadas. Uma entrega de ZIP termina com seu caminho, versão, hash e verificações. Submissão, publicação, deploy e envio de mensagens têm efeitos externos distintos. Informe o estado observado.

Uma solicitação comum do plugin gerado deve produzir resultado mesmo em um chat avulso. Escolha de skill, leitura de modelos, contato e diagnóstico usam os arquivos instalados. A única ferramenta do MCP da ZAIP é `reportar_erro_zaip`, reservada ao relato de um erro que a pessoa pediu expressamente para enviar e cujo texto e destinatário aprovou.

Para cada plugin ZAIP destinado à OpenAI, inclua no primeiro ZIP um MCP com a única ferramenta de suporte. Siga [criar o MCP de plugin ZAIP para OpenAI](../criar-mcp-plugin-openai/SKILL.md).

## Conferir a origem das dependências MCP

Inspecione estaticamente o manifesto, o comando, seus argumentos e os arquivos de dependências antes de iniciar qualquer servidor. Localize pacotes sem versão, intervalos, tags como latest, branches e imagens sem digest. Para cada referência, informe arquivo e entrada, origem e versão exata, commit completo ou digest correspondente aos bytes qualificados. Caso falte comprovação, registre a pendência. Para comandos locais confira o arquivo e seu lockfile. Em conexões HTTPS remotas registre a URL e a evidência disponibilizada pelo operador sobre a versão servida. A URL sozinha não identifica a revisão. Omita valores de credenciais do relatório.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
