---
name: configurar-armazenamento
description: "Defina Google Drive, OneDrive ou iCloud Drive e as pastas que o projeto usa para localizar documentos e transcrições."
---

# Configurar armazenamento de referências

No projeto preparado, consulte `python -B .agents/tools/zaip.py guia drive` na raiz. Use o mesmo lançador para os comandos abaixo. Respeite o escopo do pedido, os vetos e a privacidade. Sem autorização de escrita, apresente a prévia no chat.

Consulte `curadoria armazenamento` com objeto vazio. Identifique provedor, nome e URLs das pastas. Sem preferência use Google Drive e a pasta Google Meet na raiz. Se houver outra estrutura, use `localizar-documento` para encontrar a pasta autorizada.

Confira as ferramentas do host com `curadoria capacidades`. Explique se houver apenas suporte a links. Valide que o endereço é permanente e não concede acesso pela posse de um segredo. Não altere permissões, instale conectores ou crie pastas na nuvem sem pedido específico.

Mostre a configuração completa antes da substituição. Execute `curadoria configurar-drive` com o objeto aprovado pela entrada padrão. Releia o provedor, a pasta e a quantidade de URLs. Informe a disponibilidade real de busca e de leitura separadamente. A configuração local fica em área privada e não ativa rotinas.
