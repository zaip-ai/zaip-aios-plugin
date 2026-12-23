---
name: atualizar-plugin
description: "Atualize o manifesto ou os componentes de um plugin portátil existente preservando identificador e compatibilidade."
---

# Atualizar plugin portátil

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/technology/development/`, `.agents/context/operations/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Para uma base mínima, use o [manifesto portátil de exemplo](./assets/modelo-plugin.json) na raiz como `plugin.json` e o [exemplo de skill](./assets/modelo-skill.md) em `skills/preparar-briefing/SKILL.md`. Isso produz um exemplo local coerente. Para envio ao diretório, complete os campos e ícones do publicador real e confira as exigências da modalidade escolhida.

Siga o [padrão de autoria ZAIP](./references/padrao-autoria.md). Se houver Python, a [ferramenta de conferência local](./scripts/verificar_entrega.py) aceita o modo `plugin` seguido do caminho do material. Informe sempre o alcance do teste.

Aplique o método desta edição em [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md), [Operações e passagem de trabalho](./references/zaip/operacoes.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

## Escolher o modo uma única vez

Identifique finalidade, projeto, empresa e eventual período ou versão. Confira primeiro caminho indicado, memória empresarial e fontes locais, inclusive sob outros nomes. Use modelos internos úteis. Grave só se necessário no destino acordado. Preserve guias do plugin, compare a referência incluída e respeite decisões da equipe. Em dúvida sobre versões, empresas ou fontes inacessíveis, peça identificação mínima. Ilegibilidade não prova ausência.

Escolha a skill pelo estado verificado no mesmo chat. Preserve pedido, destino, evidência e restrições. Execute sem devolver o pedido. Antes de gravar, releia o destino, preserve e concilie mudanças concorrentes. Orientação é só leitura.

Se confirmar que o material ainda não existe, aplique `criar-plugin` no mesmo chat. Ao gravar, use criação exclusiva para um destino novo. Se o estado mudar, preserve a mudança concorrente. Compare com a fonte vigente e preserve partes fora do escopo. Quando o material já atende ao pedido, reutilize-o sem regravar.

## Método e entrega

Para a [IA gestora de marca](../criar-ia-gestora-de-marca/SKILL.md), compare o pacote anterior e o perfil ativo. Preserve ID e vínculo com a empresa, avance a versão e gere outro ZIP com `--anterior`. Atualize as fontes externas aprovadas sem reativar permissões revogadas. Confira a descoberta, a revisão de uma peça e a negação de acesso cruzado. Mantenha a versão anterior disponível para reversão, sem recuperar fontes removidas.

Escolha o formato do host, o nome estável, versão e componentes. Para um plugin portátil de skills, mantenha plugin.json na raiz, skills em pastas próprias e recursos necessários no pacote. Use extensões de apresentação do cliente quando pertinentes. Empacote somente arquivos distribuíveis. Confirme se o plugin realmente precisa de execução local ou de um MCP; mantenha credenciais e estado pessoal fora do ZIP.

Valide manifesto e caminhos, extraia o ZIP em uma pasta limpa, confirme descoberta em perfil isolado quando suportado e percorra pelo menos um pedido real e um limítrofe. Em atualização, preserve o ID do pacote, verifique compatibilidade das entradas e gere nova versão segundo a decisão do mantenedor. Não confunda pacote local, upload e publicação.

## Conferir a origem das dependências MCP

Inspecione estaticamente o manifesto, o comando, seus argumentos e os arquivos de dependências antes de iniciar qualquer servidor. Localize pacotes sem versão, intervalos, tags como latest, branches e imagens sem digest. Para cada referência, informe arquivo e entrada, origem e versão exata, commit completo ou digest correspondente aos bytes qualificados. Caso falte comprovação, registre a pendência. Para comandos locais confira o arquivo e seu lockfile. Em conexões HTTPS remotas registre a URL e a evidência disponibilizada pelo operador sobre a versão servida. A URL sozinha não identifica a revisão. Omita valores de credenciais do relatório.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
