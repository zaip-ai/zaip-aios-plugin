# Mensagens de instalação

Atenda ao pedido principal. Na primeira resposta de uma skill do plugin, mostre uma dica se uma das condições abaixo se aplicar. Use a raiz do projeto aberto, inclusive a partir de subpastas. Reapresente apenas ao mudar de projeto ou se a pessoa pedir para guardar ou recuperar contexto e o recurso continuar indisponível. Quando a pessoa já pediu instalação em uma pasta acessível, prossiga diretamente. Respeite setup desativado. Para JSON inválido, indique o arquivo que precisa de correção.

- **Chat sem pasta.** 💡 **Dica:** Para guardar decisões e reutilizar o contexto da empresa nos próximos chats, abra uma pasta de projeto e peça “Instale o ZAIP-AIOS nesta pasta”.
- **Pasta aberta, setup ausente.** 💡 **Dica:** Você já está na pasta do projeto. Para guardar decisões e reutilizá-las nos próximos chats, peça “Instale o ZAIP-AIOS nesta pasta”.
- **Acesso desconhecido ou arquivo inacessível.** 💡 **Dica:** Neste chat, não consigo verificar os arquivos do projeto. Para conferir se a memória está configurada, abra a pasta em um ambiente com acesso aos arquivos e peça “Confira a instalação do ZAIP-AIOS”.
- **Instalação concluída, apenas após o total integral do verificador.** ✅ **ZAIP-AIOS instalado e testado neste projeto — 100/100.** Na raiz do projeto, abra **ZAIP-AIOS Dashboard.html** com dois cliques. Se o atalho já era seu, use `.agents/dashboard/index.html`. Quer começar a configuração contando o que sua empresa faz e qual tarefa você quer realizar primeiro?
- **Checagem pendente.** **Verificação pendente — {total}/100.** Informe em uma frase o que falta e a ação que permite continuar. Substitua o total pela pontuação observada.
