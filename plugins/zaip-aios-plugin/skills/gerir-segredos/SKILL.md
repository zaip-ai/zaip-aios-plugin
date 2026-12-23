---
name: gerir-segredos
description: "Faça um inventário por nome e escopo de segredos, variáveis e identidades de máquina, inclusive em projetos que usam Infisical."
---

# Organizar segredos e configuração de ambiente

Planos e respostas pontuais ficam no chat, sem memória ou índice. Markdown só a pedido, para reúso necessário ou edição de arquivo existente. Planos em Word só a pedido ou por necessidade de leitura ou edição da equipe. Considere Word para brandbooks, manuais e relatórios. Respeite formatos pedidos e [reconcilie pares vigentes alterados](./references/PARES.md).

Só se faltar uma regra vigente, consulte o trecho pertinente em `.agents/context/operations/`. Em consultas, só leia. Salve na área de `task_queue.py mapa`, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Governança de processos](./references/zaip/governanca.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Mapeie cada nome a produtor, consumidor, ambiente e operação necessária. Diferencie variável pública de build, segredo de servidor e credencial pessoal. Trabalhe com configuração de exemplo e metadados. Evite ler ou registrar conteúdos de cofres e arquivos privados para produzir o inventário.

Para Infisical ou outro cofre, defina identidade, caminho, permissões de leitura ou escrita, rotação e comportamento quando um valor falta. Planeje a transição com versões sobrepostas ou troca coordenada conforme o consumidor. Teste o contrato com valores fictícios e confirme que logs e exemplos não exibem o valor. Relate separadamente configuração local e integração atestada pelo destino.

Use o [contrato de ambientes do Supabase](../configurar-supabase-por-ambiente/SKILL.md) para inventariar referências por projeto e ambiente. Teste tanto a leitura autorizada quanto a recusa pela identidade vizinha. As chaves necessárias para restaurar o próprio cofre exigem custódia recuperável fora do host.

Execute o [ensaio de escopos do Infisical](references/escopos-vps.md) com os dois marcadores e identidades restritas do serviço.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
