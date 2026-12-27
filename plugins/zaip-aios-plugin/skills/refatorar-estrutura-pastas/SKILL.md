---
name: refatorar-estrutura-pastas
description: "Mova diretórios existentes preservando imports, links, instalador e compatibilidade com as versões em uso."
---

# Refatorar estrutura de pastas

1. Confirme raiz, escopo e vetos. Mapeie caminhos reais, colisões por caixa ou nomes, atalhos, permissões, arquivos personalizados, scripts, imports dinâmicos, links, CI e setup. Registre origem, destino, hash e cada consumidor em um manifesto local.
2. Caracterize o comportamento antes da mudança. Com autorização e cópia recuperável, prepare o novo caminho sem sobrescrever destino divergente. Copie, compare conteúdo e acesso, mantenha leitura compatível e atualize consumidores em lotes. Retome pelo manifesto com hashes conferidos.
3. Exercite instalação limpa, atualização e busca de referências antigas. Só retire a origem autorizada após validar os consumidores e o encerramento da janela de compatibilidade. Para reverter, interrompa escritas, reconcilie alterações posteriores, restaure consumidores e versão anterior e compare o manifesto.

**Use quando pedirem** “Mova os componentes para uma nova estrutura de pastas”. Para criar pasta vazia, use criar-estrutura-pastas. Para acervo ZAIP, use migrar-estrutura-zaip-aios.
