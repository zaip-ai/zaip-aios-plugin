---
name: registrar-documento
description: "Vincule um PDF, vídeo, foto, planilha ou outro original externo ao projeto pelo link permanente e metadados mínimos."
---

# Registrar referência documental

No projeto preparado, consulte `python -B .agents/tools/zaip.py guia drive` na raiz. Use o mesmo lançador para os comandos abaixo. Respeite o escopo do pedido, os vetos e a privacidade. Sem autorização de escrita, apresente a prévia no chat.

Confirme URL, provedor, versão e permissão para registrar o título e a referência no projeto. Use `localizar-documento` se a origem ainda precisar ser identificada. Se o conteúdo existir apenas localmente, confirme a autorização e o destino antes de usar uma ferramenta de envio. Não presuma que o host permite enviar arquivos.

Confira se o link contém credencial, segredo de compartilhamento ou validade temporária. Recuse links desse tipo. Informe ao agente somente a URL de acesso que requer a conta autorizada. Mantenha binários e conteúdo integral no armazenamento escolhido.

Use `curadoria referenciar` com os metadados autorizados pela entrada padrão. Confira o ID retornado. Em caso de duplicidade, preserve a ficha. Se a revisão mudou ou a fonte ficou indisponível, informe as referências que podem precisar de nova conferência. Não altere conclusões ou políticas por inferência.

Guarde apenas referências autorizadas. A ficha fica em `.local/zaip-aios/references/documents/`. Para consultar pelo ID, use `curadoria consultar`. Fichas antigas continuam legíveis e novas revisões ficam na área privada. Confirme a leitura no provedor configurado. Consulte `guia drive`.
