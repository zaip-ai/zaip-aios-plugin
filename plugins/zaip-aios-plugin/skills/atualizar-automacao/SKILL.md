---
name: atualizar-automacao
description: "Sincronize uma automação ou agendamentos existentes com os arquivos modificados. Localize o ID e preserve o estado ativo ou pausado, salvo pedido explícito de mudança."
---

# Atualizar automação de um processo

Se a ação usar API não oficial do WhatsApp, [avise e pause antes de executar](../ativar-operacao-autonoma/references/whatsapp.md). Desaconselhe o uso, recomende a Cloud API e aguarde insistência explícita do usuário após o aviso a cada pedido. Respeite vetos e confirme o canal em caso de dúvida.

Antes de usar ferramenta com efeito externo, confira a ação, o destino e o pedido original. Transporte as restrições literais para cada delegado. Verifique cada efeito com o [verificador de limites](../coordenar-trabalho/scripts/limites.py) passando o pedido original e --efeito com a operação prevista. Uma recusa encerra essa operação. A ausência de veto ainda exige autorização para a ação. “Sem push” permite conferir a versão em leitura. “Só rascunho” termina com o texto ou, quando solicitado, o ID de rascunho. Preserve uma rotina pausada. Declare envio, publicação ou ativação somente com confirmação do destino.

Para “atualize os agendamentos conforme os arquivos” ou para ajustar uma rotina já agendada, use diretamente o [procedimento de rotinas do projeto](../criar-automacao/references/routines.md). Reutilize o cadastro no Codex pelo ID e preserve seu estado ao sincronizar. As instruções abaixo se aplicam à autoria de um fluxo.

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/operations/`, `.agents/context/growth/data/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Siga o [padrão de autoria ZAIP](./references/padrao-autoria.md). Se houver Python, a [ferramenta de conferência local](./scripts/verificar_entrega.py) aceita o modo `fluxo` seguido do caminho do material. Use o [plano com evento repetido](./assets/exemplo-fluxo.json) para exercitar a deduplicação. Informe sempre o alcance do teste.

Aplique o método desta edição em [Operações e passagem de trabalho](./references/zaip/operacoes.md), [Análise de dados e indicadores](./references/zaip/dados.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

## Escolher o modo uma única vez

Identifique finalidade, projeto, empresa e eventual período ou versão. Confira primeiro caminho indicado, memória empresarial e fontes locais, inclusive sob outros nomes. Use modelos internos úteis. Grave só se necessário no destino acordado. Preserve guias do plugin, compare a referência incluída e respeite decisões da equipe. Em dúvida sobre versões, empresas ou fontes inacessíveis, peça identificação mínima. Ilegibilidade não prova ausência.

Escolha a skill pelo estado verificado no mesmo chat. Preserve pedido, destino, evidência e restrições. Execute sem devolver o pedido. Antes de gravar, releia o destino, preserve e concilie mudanças concorrentes. Orientação é só leitura.

Se confirmar que o material ainda não existe, aplique `criar-automacao` no mesmo chat. Ao gravar, use criação exclusiva para um destino novo. Se o estado mudar, preserve a mudança concorrente. Compare com a fonte vigente e preserve partes fora do escopo. Quando o material já atende ao pedido, reutilize-o sem regravar.

## Método e entrega

Defina gatilho ou frequência com fuso, entrada, filtro, chave idempotente, ação, destino e regra de parada. Faça uma simulação com um evento novo, um repetido e um destino indisponível. Num disparo agendado, use o recurso nativo disponível e confira o identificador e o próximo horário. Para processamento por API ou webhook, separe recepção, execução, confirmação e recuperação.

Entregue o fluxo e seu estado real. Configurado não equivale a já executado. Em uma execução parcial, preserve a última posição confirmada e reconcilie efeitos antes de repetir. Ao atualizar, localize a automação vigente ou o seu ID antes de criar outra e preserve o histórico do agendador. Se o host não puder agendar, entregue a configuração preparada sem declarar monitoramento ativo.

## Diagnosticar rotinas em operação

Para localizar falhas silenciosas ou duplicidade entre fluxos, use [Auditar automações](../auditar-automacoes/SKILL.md) antes de escolher o fluxo a corrigir.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
