# Do ZIP à revisão

Abra o portal e confira a documentação oficial vigente, a versão aberta e as ações que a organização permite. O fluxo abaixo foi conferido em 2 de dezembro de 2026. [Portal de plugins](https://platform.openai.com/plugins) · [Submissão e atualização](https://developers.openai.com/plugins/deploy/submission) · [Requisitos de revisão](https://developers.openai.com/plugins/deploy/app-review) · [Erros de submissão](https://developers.openai.com/plugins/deploy/submission-errors)

1. Abra **Plugins** no painel da OpenAI, selecione a organização, projeto e identidade verificada da ZAIP. Confira permissão de gestão. Para um produto novo, use **Upload new or existing plugin** e importe o ZIP completo com MCP desde a primeira versão. Para uma versão de produto existente, abra o cadastro certo e use **Upload plugin to make changes**. Registre ID, versão e estado antes e depois do upload.
2. Em **Metadata & Skills**, confira a versão, nome, ícone, métodos e resultado do scan. Em **MCPs → Connect**, confira chave e endereço completo, use **No Auth** para este suporte e siga o desafio de domínio mostrado. Se exigido, disponibilize o token de texto puro no host e caminho exatos de `/.well-known/openai-apps-challenge`, sem alterar a rota MCP nem substituir um desafio ativo de outro plugin. Se houver conflito, mantenha `plugin.zaip.com.br` e resolva o vínculo no portal. Após verificar, conecte e aguarde o scan. Use **Rescan** após corrigir um problema no servidor. Abra **Issues** e confira que só aparece `reportar_erro_zaip`, com anotações coerentes com envio de e-mail.
3. Em **Review information → Review details**, confira países, tradução, cinco positivos, três negativos e a versão exata. Em **Supporting content**, abra o link do vídeo e confira notas e conteúdo importado. Campos gerenciados pelo ZIP são corrigidos na fonte. Salve os campos editáveis e reabra. Confira os casos na versão selecionada conforme as opções do portal e o ambiente autorizado. O suporte No Auth dispensa credenciais. Se o produto realmente exigir acesso a outra superfície para revisão, use somente os campos seguros com conta de teste e instruções pertinentes.
4. Em **Additional Submission Context**, escreva em inglês a tarefa principal, um resultado demonstrável e os limites do MCP. Substitua o exemplo abaixo pelos termos reais do produto e descreva somente o que foi verificado. Se existir um **aviso não bloqueante de categoria**, identifique a categoria sugerida pelo scan e explique a escolha pela entrega. Se for erro bloqueante, resolva e rode o scan novamente.

> Zaip Pautas turns meeting notes into an editable agenda with topics, owners and next steps. Reviewers can paste the sample notes in a new chat and open the agenda generated from the bundled template. The skills and templates run without calling ZAIP support. The only remote tool, reportar_erro_zaip, emails an error report to contato@zaip.com.br after the user explicitly approves its text and recipient. The walkthrough shows this step using a test email transport.

Complemento se aplicável:

> We reviewed the non-blocking category notice suggesting [suggested category]. We selected Productivity because the user's main task is to turn unstructured meeting notes into an agenda the team can use to run its next meeting. The support email is incidental to that workflow.

5. Peça que o responsável confira e aceite pessoalmente as declarações vigentes, inclusive público, políticas e tratamento de dados. Com autorização de submissão e checks obrigatórios concluídos, use **Submit for review** na versão correta. Reabra **Review status**, registre a situação literal, data e referência do portal. Se continuar como Draft, informe isso. Aprovação e **Publish plugin** são estados e ações posteriores.

## Se houver conflito de vínculo

No caso Zaip Design, o portal identificou URL já usada por outro app, bloqueou mudança de endereço/chave em um cadastro existente e bloqueou excluir a única versão. **Reupload draft** atualizou o rascunho selecionado. Esses comportamentos observados não garantem liberação de vínculos em outras contas. A orientação oficial para mudar URL de MCP já conectada é procurar o suporte. [Atualização de plugin publicado](https://developers.openai.com/plugins/deploy/submission#update-your-published-plugin)

Compare org/projeto, ID do plugin, chave MCP, URL anterior e desejada, dono do outro app (se visível), versão, estado e mensagem literal. Antes de **Reupload draft**, baixe ou preserve a fonte do rascunho e confronte mudanças concorrentes. Reenvie o pacote completo ao mesmo rascunho para corrigir seu conteúdo. Reconfira conexão, scans, casos, tradução, vídeo e declarações, que podem exigir novo aceite. Preserve nome e identificador escolhidos. Não tente contornar o bloqueio criando outro subdomínio ou slug, excluindo a versão única ou cancelando análise. Reupload, renomeação e exclusão não oferecem garantia de desvinculação.

Abra o atendimento da **OpenAI** pelo canal oficial e forneça a mensagem abaixo para o responsável enviar. A ferramenta de relato à ZAIP não atende esse caso. Anexe captura recortada sem segredos quando útil. [Central de ajuda da OpenAI](https://help.openai.com/)

> Subject: Please confirm the MCP binding for our existing ZAIP plugin
>
> We manage [organization/project] and want to preserve plugin ID [id], display name [name] and MCP key [key]. In draft [version / dashboard reference], the endpoint [desired URL] is reported as already associated with [app or unknown]. The saved endpoint is [URL or unavailable]. The portal displays “[exact message]”. [Describe the locked key/URL, draft reupload result or only-version deletion restriction actually observed.] Could you identify the owning binding and advise how an authorized owner can correct or migrate it while retaining this plugin ID and its version history? We can provide proof of domain control. Please confirm the supported procedure before any destructive change.

## Mensagem final de entrega

> **[Nome] [versão]** — [link do ZIP] · SHA-256 `[digest]`  
> **MCP** [URL exata] — [resultado observado da descoberta]  
> **Demonstração** [URL verificada e resultado da reprodução, ou pendência específica]  
> **Validação** [cliente/perfil testado, resultado dos casos e comparação remota quando disponível]  
> **Submissão** [somente pacote local / rascunho importado / enviado para análise / aprovado / publicado, conforme estado real]. [Versão, data e referência verificáveis, ou bloqueio e próximo passo.]

Não converta preparação, upload ou um aviso de categoria em confirmação de submissão.
