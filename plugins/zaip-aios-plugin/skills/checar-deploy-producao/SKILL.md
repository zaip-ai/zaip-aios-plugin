---
name: checar-deploy-producao
description: "Confira em leitura se a versão publicada já está no ar em produção ou no beta. Informe URL, versão, sinal funcional e limites da verificação pós-deploy, sem publicar novamente."
---

# Conferir um deploy em produção

Antes de usar ferramenta com efeito externo, confira a ação, o destino e o pedido original. Transporte as restrições literais para cada delegado. Verifique cada efeito com o [verificador de limites](../coordenar-trabalho/scripts/limites.py) passando o pedido original e --efeito com a operação prevista. Uma recusa encerra essa operação. A ausência de veto ainda exige autorização para a ação. “Sem push” permite conferir a versão em leitura. “Só rascunho” termina com o texto ou, quando solicitado, o ID de rascunho. Preserve uma rotina pausada. Declare envio, publicação ou ativação somente com confirmação do destino.

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/operations/`, `.agents/context/technology/development/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Operações e passagem de trabalho](./references/zaip/operacoes.md), [Stack e convenções de desenvolvimento](./references/zaip/desenvolvimento.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Identifique aplicação, URL, ambiente, release ou digest esperado. Confira evidência do build, artefato, implantação e versão servida. Em sites distribuídos, considere cache, região, redirecionamentos e diferença entre preview e domínio oficial.

Faça verificação de leitura no alvo autorizado usando um sinal observável da mudança e compare com a versão esperada. Uma resposta 200 prova alcance daquela rota. Entregue versão observada, teste funcional, horário e lacunas. O pedido de checagem não inicia outro deploy.

Para uma VPS compartilhada, compare a versão exposta pela API com o digest implantado e confira os serviços do projeto Compose correto. Se houver worker, acompanhe pelo identificador um job de teste autorizado pelo fluxo de deploy ou um job já processado na nova versão. Verifique seu resultado final e a continuidade do projeto vizinho. Registre quais dessas verificações tiveram evidência no destino.

Confronte o SHA da release e o digest reportado pelo [receptor da VPS](../preparar-pipeline-github/references/release-vps.md) com a jornada pelo domínio. Em pré-release prove ainda que o mesmo deploy deixou o digest de produção intacto.

## O que o teste comprova

Relate separadamente versão no domínio, prontidão das dependências, sondas técnicas e jornada autenticada. Uma tela de login acessível ainda deixa a autenticação em aberto. Em um backend assíncrono, acompanhe o mesmo identificador na API, fila, worker, persistência e leitura pela conta correta. Confira o resultado após recarregar e a ausência de duplicação. Use evidências existentes em consulta de leitura. Para gerar um evento, confirme a autorização, a conta de teste e custos ou envios envolvidos.

Informe se autenticação, banco ou provedor de IA foram simulados. Meça o tempo de aceite e o de conclusão separadamente. Se a última prova for histórica, dê sua data e revisão. Registre etapas sem evidência como pendentes e evite extrapolar capacidade de laboratório para produção.

Compare o comportamento, a taxa de erros e a latência antes e depois da publicação. Use a mesma jornada, ambiente, janela de duração equivalente e volume de tráfego comparável. Registre horários, versão, número de requisições, erros por total e percentil de latência disponível. Separe versões durante a implantação gradual. Com amostra insuficiente ou sem referência, declare o limite da comparação.

Para executar uma bateria de verificações no destino, [teste após a publicação](../testar-pos-deploy/SKILL.md) dentro da autorização recebida. Se houver degradação relevante, preserve os sinais e [analise o incidente](../analisar-incidente-producao/SKILL.md). A checagem em leitura não autoriza gerar carga, alterar tráfego ou reverter a versão.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
