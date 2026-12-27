---
name: configurar-armazenamento
description: "Defina Google Drive, OneDrive ou iCloud Drive e as pastas que o projeto usa para localizar documentos e transcrições."
---

# Configurar armazenamento de referências

No projeto preparado, consulte `python -B .agents/tools/zaip.py guia drive` na raiz. Use o mesmo lançador para os comandos abaixo. Respeite o escopo do pedido, os vetos e a privacidade. Sem autorização de escrita, apresente a prévia no chat.

Consulte `curadoria armazenamento` com objeto vazio. Confira provedor, conta e pastas por finalidade. Preserve o provedor escolhido. O padrão é Google Drive. Para reuniões, confira a pasta Google Meet na raiz se nenhuma outra foi indicada. Confirme a conta com o conector.

Confira as ferramentas do host com `curadoria capacidades`. Explique se houver apenas suporte a links. Valide que o endereço é permanente e não concede acesso pela posse de um segredo. Não altere permissões, instale conectores ou crie pastas na nuvem sem pedido específico.

Mostre a configuração completa antes da substituição. Execute `curadoria configurar-drive` com o objeto aprovado pela entrada padrão. Em `purposes`, informe listas de URLs HTTPS por finalidade (`documents`, `contracts`, `meetings`). Inclua as finalidades anteriores que devem continuar ativas. Confira `provider`, `account` e pastas depois de salvar. A configuração em `.local/zaip-aios/storage.json` é privada e não ativa rotinas.
