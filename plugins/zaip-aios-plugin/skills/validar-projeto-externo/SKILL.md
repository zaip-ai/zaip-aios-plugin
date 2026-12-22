---
name: validar-projeto-externo
description: "Confira antes de compartilhar a cópia de um projeto externo com IA. Bloqueie vazamentos de segredos e dados reais, histórico ou metadados privados e dependências internas."
---

# Validar projeto externo

Use antes da saída. Para código que voltou de terceiros, use [revisar a entrega](../revisar-entrega-externa/SKILL.md).

1. Recupere a lista autorizada e a base interna de [preparação](../preparar-projeto-externo/SKILL.md). Congele o candidato em local privado. Confira se os destinos reservados a criações estão ausentes da base. No modelo modular, confronte `ESCOPO.json` com o perfil aprovado no manifesto privado. Em `frontend`, exija API simulada e exclua a implementação real. Em `completo`, verifique a autorização para cada arquivo adicional de backend e domínio. Mantenha o mapa interno fora da cópia. Confira todos os caminhos, inclusive ocultos e ignorados, hashes, permissões e tipos. Recuse links, submódulos, arquivos ausentes ou extras, conteúdo cifrado e itens que não consiga inspecionar.
2. Verifique uma única raiz sem ancestrais internos, autores neutros e ausência de remotos, outras referências, objetos antigos, alternates, hooks ou configurações locais herdadas. Confira nomes, caminhos, comentários, mapas de código, anexos, metadados de documentos, logs, exemplos, instruções e memórias de agentes.
3. Procure credenciais, URLs privadas, dados pessoais ou comerciais e amostras derivadas de produção. Combine análise contextual e varredura local. Registre só categoria e localização segura do achado. Se houver exposição anterior, siga o procedimento de incidente autorizado.
4. Compare contratos, dependências transitivas, versões fixadas, origens, scripts de instalação e licenças com o mapa aprovado. Em ambiente descartável sem rede, credenciais, cache interno ou montagens da origem, reproduza a instalação com insumos aprovados e teste sucesso, erro e limites com dados fictícios. Para módulos, [confirme o isolamento](../validar-isolamento-modulo/SKILL.md) e a jornada da tela à API sem acesso real ao Core ou a serviços estratégicos. Aponte a evidência de cada critério.
5. Use a etapa `validar` do [roteiro local](../preparar-projeto-externo/references/fluxo.md) para recortes compatíveis. Registre base exata, verificações, resultado e responsável. Bloqueie a saída por qualquer diferença, dúvida ou teste ausente. Corrija na origem e gere novo candidato. Se tudo passar, informe que a base está apta para o destino autorizado. Não envie nem convide automaticamente.
