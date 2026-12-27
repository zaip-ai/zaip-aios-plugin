---
name: criar-central-produtos
description: "Apresente os produtos disponíveis para a conta ativa e abra cada aplicação independente no seu subdomínio."
---

# Criar uma central de produtos modular

1. Reutilize catálogo, identidade e sistema visual existentes. Mapeie por produto ID estável, nome, ícone, resumo curto, origem HTTPS autorizada por ambiente, proprietário, estado e permissão necessária. Separe catálogo comercial de acesso contratado. Cadastro no catálogo não libera acesso.
2. Busque permissões no servidor para a conta atual. Exiba o nome da empresa, troca de conta e atalhos para Account. Separe disponíveis, acesso pendente, indisponíveis e sem produtos. Preserve o estado de retorno. Ao trocar de conta descarte o cache anterior.
3. Abra o host cadastrado pelo ID, sem aceitar URL arbitrária do cliente. Com implementar-login-unico, o destino valida identidade, empresa e autorização inclusive em acesso direto. Nunca envie tokens pelo link. Cada módulo conserva seu próprio repositório e ciclo de implantação.
4. Teste dois usuários com permissões diferentes, produto removido, URL direta negada, indisponibilidade de um módulo, troca de empresa e volta à central. Confira se adicionar um produto de teste exige apenas registro e contrato, sem duplicar telas de autenticação.

**Use quando pedirem** “Crie uma tela centralizada de produtos por subdomínio”. Para o cadastro comercial use manter-catalogo-produtos.
