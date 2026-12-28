---
name: configurar-bull-board
description: "Instale ou revise o Bull Board para inspecionar filas e jobs BullMQ pelo navegador em filas.dominio.com. Configure o acesso de operadores e valide o isolamento entre os painéis de beta e produção em uma ou duas VPS."
---

# Configurar Bull Board para BullMQ

Confira a permissão efetiva. Operação somente leitura não libera pausar, esvaziar ou repetir jobs. Para atraso siga analisar-filas. Para um novo horário siga reagendar-retry-manual pelo controlador autorizado.

Use esta skill para instalar o painel web de filas, ligar filas BullMQ existentes ao Bull Board ou revisar o acesso de operadores a `filas.dominio.com`. Para criar produtores e workers, definir retries ou reprocessar eventos de negócio, use [processar filas](../processar-filas/SKILL.md).

## Instalação nova

1. Escolha [uma VPS](../instalar-stack-1-vps/SKILL.md) ou [duas VPS](../instalar-stack-2-vps/SKILL.md). Preencha o domínio e habilite `features.queues` e `features.bull_board` no JSON do gerador. Confira os dois serviços de Bull Board no Compose gerado. Cada um usa a rede Redis do próprio ambiente e sua credencial de consulta. O painel de contagens existente continua atendendo às métricas.
2. Revise o papel `bull_board` no [mapa de domínios](../configurar-dominios-da-stack/SKILL.md). O endereço padrão é `filas.<domínio>`. Um nome personalizado pode ser definido em `edge.hosts.bull_board`. Confira propriedade de DNS, projeto, acesso autenticado na VPS (Access somente em configuração existente autorizada), certificado e caminho até o Traefik antes de aplicar uma alteração. Para adoção de um host já ocupado, siga o [procedimento de adoção](references/adotar.md).
3. Inicie a stack pelo procedimento do perfil. No par de VPS, a reserva conserva a configuração para assumir após a promoção. Use as credenciais do operador para o ambiente correto. Mantenha o token e a senha de Redis nos arquivos privados gerados ou no cofre correspondente.
4. No navegador, abra `https://filas.dominio.com/prod/` ou `https://filas.dominio.com/beta/`, substituindo o domínio. A raiz direciona para produção. Passe pela autenticação da Cloudflare e entre no painel como `operator` com a senha do ambiente. Navegue entre as filas autorizadas e selecione um estado para inspecionar os jobs. Os dois ambientes operam em modo de consulta.

Em uma VPS, `/prod/` fica disponível continuamente. Para usar `/beta/`, abra uma janela com `sudo python3 bootstrap.py beta on`. O painel, Redis e os workers de beta compartilham o orçamento de recursos do ambiente. Ao fechar a janela, `/beta/` fica indisponível e preserva seu destino. Em duas VPS, os dois painéis ficam ativos no nó autorizado.

Para escolher as filas visíveis, acrescente este trecho ao JSON do projeto, mantendo o domínio e o perfil já definidos:

```json
{
  "features": {"queues": true, "bull_board": true},
  "bull_board": {
    "queues": {
      "beta": ["emails-beta", "stack-demo"],
      "prod": ["emails", "entregas"]
    }
  }
}
```

Use os nomes reais que seus produtores já utilizam. O padrão é `stack-demo` em cada ambiente. Mudar a lista ajusta quais filas o painel pode consultar. Os nomes configurados aparecem na tela e devem descrever a função da fila. Os jobs aparecem com um identificador protegido, estado e metadados operacionais. A aplicação restringe o acesso ao conteúdo dos jobs, resultados e logs. A senha de `operator` é o token privado do painel daquele ambiente, referenciado como `PANEL_TOKEN_FILE` no Compose.

## Aceite em homologação

- Use uma janela privada do navegador. Confira o bloqueio de quem não pertence ao grupo de operadores. Depois, com uma identidade permitida, confirme que a interface, as chamadas da API e os arquivos estáticos do painel completam a mesma jornada autenticada.
- Produza um job sintético em beta pela rotina de teste da sua fila. Localize-o na lista do estado esperado. Verifique que aparece somente no ambiente de origem e que dados pessoais, cabeçalhos, mensagens de erro e resultados do job ficam fora da resposta ao navegador.
- Confira que a credencial de beta recebe recusa na produção e que uma tentativa de alteração de job é rejeitada mesmo quando autenticada. Confira por configuração que Redis e os serviços do Bull Board ficam sem portas publicadas no host.
- Em duas VPS, confira que os painéis atendem pelo nó ativo e que o nó reserva continua sem serviços ativos após reinício. Após uma [promoção autorizada](../promover-vps-de-contingencia/SKILL.md), repita o login e confira o estado das filas recuperadas antes de concluir a troca.

Registre o domínio, nó, ambiente, revisão e respostas observadas. Diferencie a renderização local do template, o ensaio com Redis e a verificação no domínio público. O [projeto Bull Board](https://github.com/felixmosh/bull-board) documenta o adaptador BullMQ e a interface oficial.

Sem pasta ou sem setup confirmado, aplique a [dica de memória](../entender-projeto/references/mensagens-de-instalacao.md) uma vez por chat.
