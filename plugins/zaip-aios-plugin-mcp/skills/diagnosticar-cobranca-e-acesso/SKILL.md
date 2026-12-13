---
name: diagnosticar-cobranca-e-acesso
description: "Investigue o pedido paguei e continuo sem acesso. Cruze pagamento, fatura, assinatura e direito de uso e localize a primeira divergência comprovável."
---

# Investigar pagamento confirmado e acesso bloqueado

Nina abre a investigação com o ID do chamado, a conta e o produto esperado. Vera compara as fontes. Maia acompanha o impacto no cliente quando o incidente ameaça adoção ou renovação.

1. Fixe conta empresarial, ambiente, cliente, período, moeda e instante das consultas. Comece com exportações autorizadas ou dados fornecidos. Para consultar Stripe conectado, use `conciliar-faturas-stripe` como entrada. Um recibo isolado permite localizar a transação, mas não comprova o estado atual da assinatura.
2. Reconstrua a cadeia checkout → pagamento liquidado → fatura quitada → assinatura vigente → direito de acesso ao produto. Una os IDs explícitos de cada sistema. Confira valor recebido, saldo, estorno, vigência, plano contratado e usuário ou organização beneficiária. Um mesmo e-mail pode ocorrer em contas diferentes.
3. Se dois avisos se referem ao mesmo ID de pagamento, compare os lançamentos liquidados antes de sugerir duplicidade financeira. Se uma etapa só tem dados antigos, se falta a fonte de acesso ou se há IDs contraditórios, registre a última etapa comprovada e peça a consulta específica que falta.
4. Entregue a sequência com IDs, horários e fontes, a primeira divergência, impacto e responsável pela próxima ação. Para corrigir provisionamento, encaminhe a Danilo com o ID da assinatura. Qualquer escrita, nova cobrança, liberação ou estorno depende de autorização aplicável e verificação do estado atual.
5. Nina mantém o chamado aberto até verificar o acesso ao produto correto após a correção. Se a conta continuar em risco, Maia recebe a referência do chamado e a data de revisão. Use o mesmo registro durante a passagem.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
