---
name: planejar-jornada-multirrepo
description: "Divida uma jornada do Brain entre projetos responsáveis com dependências, critérios e retorno à origem."
---

# Planejar uma jornada entre repositórios

1. Identifique o Brain coordenador, empresa e objetivo. Localize a jornada e as decisões vigentes por ID. Confirme em cada raiz autorizada o projeto, Git, branch, AGENTS.md, setup, vetos e fila. Não deduza destinos pelo nome de uma pasta. Projeto ausente ou sem permissão fica pendente.
2. Planeje uma linha por entrega com chave central, repositório dono, ID local se existir, contrato e revisão, dependências, responsável, teste, evidência esperada e alvo autorizado. Separe fornecedor, consumidor e aceite integrado. Bloqueie ciclos e edição concorrente do mesmo arquivo. IDs só são únicos dentro da respectiva raiz.
3. Para “só planejar” devolva a matriz e a ordem no chat. Para registro autorizado, reutilize ou crie a jornada central e um cartão de acompanhamento por entrega via criar-jornada e criar-tarefa. Crie ou vincule o cartão executor na raiz correta se autorizada. Guarde a chave da outra ponta no escopo ou memória local. Nunca use ID externo como dependência nativa local.
4. Exemplo fictício. Brain J1/C1 acompanha API/T8. Brain J1/C2 acompanha Portal/T8 e depende de C1. Libere o consumidor só após validar o contrato da API. Cada projeto conserva a própria fila e a revisão aprovada. Planejar ou cadastrar não autoriza iniciar, enviar mensagens ou publicar.

**Use quando pedirem** “Planeje a jornada do Brain em três repositórios”. Para executar em chats use coordenar-chats-projetos. Para uma raiz use criar-jornada.
