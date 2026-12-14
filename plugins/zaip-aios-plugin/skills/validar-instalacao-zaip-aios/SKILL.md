---
name: validar-instalacao-zaip-aios
description: "Check-up de Instalação do ZAIP-AIOS. Verifique se o ZAIP-AIOS está instalado e funcionando. Use para checkup, check-up, checagem, auditoria da instalação, QA pós-instalação, teste da instalação ou validação do setup do ZAIP-AIOS. Checkout só significa check-up quando o pedido trata da instalação do ZAIP-AIOS."
---

# Check-up de Instalação do ZAIP-AIOS

**Faça um check-up da instalação do ZAIP-AIOS** inicia a checagem automática e preserva os arquivos do projeto. Aceite variações como “confere se o ZAIP-AIOS está instalado e funcionando”. Se o objeto de “checagem” ou “checkout” for ambíguo, pergunte o que a pessoa quer verificar. Git checkout, checkout de pagamento, auditoria financeira e QA de código seguem seus próprios métodos.

1. Identifique a raiz física do projeto aberto e o pacote efetivamente carregado. Se a origem ou a pasta for inacessível, explique o que falta. A partir de uma subpasta, use a raiz do projeto selecionado.
2. Tanto depois do setup quanto ao receber um pedido manual de checagem, execute com Python 3.11+ `python -B SCRIPT automatico --projeto RAIZ --pacote PACOTE`, usando o [verificador](./scripts/checkup.py). O comando inspeciona o projeto em leitura e testa o funcionamento com exemplos criados em uma pasta temporária separada. O pedido já cobre esse teste local. Após instalar ou atualizar, ou a pedido para salvar a nota, acrescente `--painel` ao automático e `--painel RAIZ` ao resumo final. Em consulta, omita essas opções. Para leitura sem ensaio, use `diagnostico`.
3. Continue os critérios disponíveis do [roteiro de ensaio](./references/ensaio.md) no mesmo ID. Se houver pacote anterior local conhecido, passe `--pacote-legado DIRETORIO` ao comando automático. Evidência de descoberta, conversas e delegação deve vir da camada indicada nos [critérios](./references/criterios.json). Registre as observações reais antes de emitir o resultado. Se o cliente impedir um teste, mantenha-o pendente.
4. Use `resumo LAB` para o resultado final. Informe no chat apenas o total, a pendência concreta e a próxima ação. Faça automaticamente as verificações locais disponíveis. Se a correção afetar arquivos personalizados, peça a decisão necessária, corrija quando autorizado e refaça a checagem. Guarde o caminho do ensaio para retomada. O relatório técnico está disponível com `relatorio LAB`.
5. Em uma instalação, use a [mensagem correspondente ao resultado](../entender-projeto/references/mensagens-de-instalacao.md). Após sucesso, encerre com a pergunta de configuração. Na checagem manual, basta o resultado e, se houver, a próxima ação.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
