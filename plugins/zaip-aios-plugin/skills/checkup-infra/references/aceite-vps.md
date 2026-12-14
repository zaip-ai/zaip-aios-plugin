# Checkup da infraestrutura e da segurança

Na pasta da skill, execute:

```sh
python scripts/relatar_perfil.py RECIBOS --perfil single --ambiente producao --revisao COMMIT
python scripts/relatar_perfil.py RECIBOS --perfil dual --ambiente producao --revisao COMMIT
python scripts/relatar_perfil.py RECIBOS --perfil single --ambiente producao --revisao COMMIT --somente-seguranca
```

Todos os recibos precisam do mesmo ambiente, revisão, perfil e camada. A camada padrão é `implantacao`. Para um ensaio use `--camada laboratorio`. A janela padrão é de 24 horas. Para reproduzir a decisão, guarde o JSON, os bytes das provas e repita com o mesmo `--em` (valor de `avaliado_em`) e `--horas`. Use o relógio atual para atestar o estado vigente. Saída 0 indica nota máxima na escala pedida. Saída 2 indica pendências ou argumentos inválidos.

| Parcela do perfil | Pontos | Como obter |
| --- | ---: | --- |
| Dez critérios básicos | 8 cada | Todos os sinais de cada recibo passam. Obtenha os nomes com `python scripts/avaliar.py --listar`. |
| Inventário de segurança | 10 | Superfície inteira conferida e quantidades válidas de achados críticos e altos. Os achados afetam a nota de segurança. |
| Continuidade | 10 | Todos os cenários do perfil passam e RPO e RTO respeitam seus limites. |

Em `aplicacao.json`, acrescente a `sinais` os campos da topologia. Uma VPS exige `beta_desligado_no_boot`, `janela_beta_testada` e `limite_agregado_beta_conferido`. Duas exigem `beta_e_producao_no_ativo`, `reserva_sem_consumidores` e `capacidade_dos_dois_nos_conferida`. Comprove os resultados no inventário e nos registros dos hosts. Recibos básicos antigos continuam legíveis por `avaliar.py`. Reconfira sua procedência e a cobertura da topologia antes de usá-los para o aceite v4.

Apresente **nota_perfil/100**, as parcelas perdidas, o arquivo e a próxima verificação de cada pendência. Abaixo de 100, termine com a pergunta devolvida pelo comando. Diante de prova ausente, ofereça primeiro coletar a evidência. Só proponha corrigir a configuração quando a falha estiver demonstrada. Depois de uma correção autorizada, recolha recibos e repita o checkup.

**Segurança geral, 0 a 10.** Identidade e isolamento valem 2 pontos cada. Origem, recuperação, inventário completo, ausência de achados críticos, ausência de achados altos e contingência comprovada entre hosts valem 1 cada. As duas parcelas de ausência de achados exigem inventário completo. Uma VPS pode chegar a **100/100 de instalação e 9/10 de segurança**. Duas podem chegar a **10/10** com contingência demonstrada. A nota mede estes controles de infraestrutura e disponibilidade. Informe os achados e a camada ao apresentar o resultado.

Inclua na pasta `seguranca.json` e `continuidade.json`. Ambos devem identificar `ambiente`, `revisao`, `perfil`, `camada` (laboratorio ou implantacao), `fonte` (execução real e data), `arquivo_prova` diretamente em `provas/` e `sha256_prova`. Informe `observado_em` em ISO 8601 com fuso, relativo à conferência da prova atual. Use dados operacionais minimizados e verifique a origem. Nenhum recibo produzido por fixture qualifica um ambiente real. Para segurança, verifique que toda a superfície declarada foi medida antes de preencher `inventario_completo`, `criticas_abertas` e `altas_abertas`. Registre exposição, disponibilidade de correção e data da varredura na evidência.

Para continuidade, registre `rpo_segundos` como a diferença entre a última gravação aceita antes da falha e a última recuperada. Registre `rto_segundos` desde o início do cenário até o cliente conseguir concluir a jornada. Declare o cenário e os serviços exercitados na prova e compare com os objetivos escolhidos pelo operador (`limite_rpo_segundos`, `limite_rto_segundos`). Confira `restauracao_isolada`. Em duas VPS, anexe IDs distintos de `no_primario` e `no_reserva` e recibos das condições `perda_no_ativo`, `particao`, `escritor_unico`, `retorno` e `fila_sem_duplicacao`. A perda física de uma VPS permanece uma interrupção até a reposição. Meça os tempos em cenário representativo antes de assumir prazo contratual.

## Comparar o tempo de instalação

O operador registra um JSON por instalação limpa com identificador único em `instalacao`, `limpa` igual a true, `perfil`, `versao`, `classe_host` e `cenario` (laboratorio ou implantacao). Registre a hora com fuso em `inicio` e no primeiro sucesso observado de cada marco: `https`, `login`, `release` e `restore`. Colete separadamente `operador_s`, `execucao_s`, `dns_tls_s`, `perguntas`, `retomadas`, `correcoes_manuais` e `valores_fixos`. Use os logs do provedor e do laboratório para auditar as medidas. Com três ensaios comparáveis, rode `python scripts/medir_instalacoes.py rodada1.json rodada2.json rodada3.json`. Distinga a primeira instalação, a atualização e a segunda aplicação do mesmo plano. Guarde medidas de instalação real e exemplo simulado em séries distintas.
