---
name: gerir-segredos
description: "Faça um inventário por nome e escopo de segredos, variáveis e identidades de máquina, inclusive em projetos que usam Infisical."
---

# Organizar segredos e configuração de ambiente

Para gravar no cofre siga cadastrar-segredo-infisical. Para injetar no processo siga consumir-segredo-infisical. Inventário usa apenas metadados. “Configure o Infisical” exige distinguir instância, cadastro e consumo.

Planos e respostas ficam no chat. Grave só por pedido ou reúso necessário. Respeite o formato e [confira pares alterados](./references/PARES.md).

Para dados da empresa, consulte primeiro o trecho vigente em `.agents/context/operations/`. Confira as regras aplicáveis em `rules/` de cada área. Em consultas, só leia. Use `task_queue.py mapa` e guarde o conhecimento em `knowledge/` da área, salvo pedido ou convenção. Siga a estrutura de código e configuração. Registre apenas fatos duráveis e relevantes para outras tarefas ou solicitados. Atualize a fonte da área sem duplicar históricos. Preserve fontes, registros e decisões humanas. Só crie ficha, índice ou catálogo se indispensável, na área, com contexto, fonte e vigência mínimos.

Aplique o método desta edição em [Governança de processos](./references/zaip/governanca.md). Consulte as decisões e fontes vigentes da equipe para este projeto.

Mapeie cada nome a produtor, consumidor, ambiente e operação necessária. Diferencie variável pública de build, segredo de servidor e credencial pessoal. Trabalhe com configuração de exemplo e metadados. Evite ler ou registrar conteúdos de cofres e arquivos privados para produzir o inventário.

Para Infisical ou outro cofre, defina identidade, caminho, permissões de leitura ou escrita, rotação e comportamento quando um valor falta. Planeje a transição com versões sobrepostas ou troca coordenada conforme o consumidor. Teste o contrato com valores fictícios e confirme que logs e exemplos não exibem o valor. Relate separadamente configuração local e integração atestada pelo destino.

Use o [contrato de ambientes do Supabase](../configurar-supabase-por-ambiente/SKILL.md) para inventariar referências por projeto e ambiente. Teste tanto a leitura autorizada quanto a recusa pela identidade vizinha. As chaves necessárias para restaurar o próprio cofre exigem custódia recuperável fora do host.

Execute o [ensaio de escopos do Infisical](references/escopos-vps.md) com os dois marcadores e identidades restritas do serviço.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
