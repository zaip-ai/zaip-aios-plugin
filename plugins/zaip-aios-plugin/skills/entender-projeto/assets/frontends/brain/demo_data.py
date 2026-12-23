"""Acervo ilustrativo da Oficina Aurora. Não lê documentos, histórico ou rede."""
import json
from datetime import datetime, timedelta, timezone

# Área, tema, decisão e resultado do ensaio fictício.
TOPICS = [
    ("technology", "Reservas por horário", "Limitar cada oficina a 12 lugares.", "A 13ª reserva entrou na lista de espera."),
    ("product", "Inscrição em família", "Agrupar participantes da mesma família em uma reserva.", "A simulação associou três participantes a um grupo."),
    ("growth", "Convites para oficinas", "Exibir apenas horários com vagas no convite.", "A prévia omitiu os dois horários lotados."),
    ("finance", "Custo dos materiais", "Separar custos fixos e variáveis por oficina.", "O relatório identificou o aluguel como custo fixo."),
    ("operations", "Preparação da sala", "Conferir a quantidade de kits antes da abertura.", "A lista exibiu um kit por lugar confirmado."),
    ("technology", "Controle de empréstimos", "Identificar cada ferramenta por um código de inventário.", "A amostra recusou uma ferramenta duplicada."),
    ("product", "Devolução acessível", "Exibir confirmação textual ao devolver uma ferramenta.", "O leitor de tela anunciou o recebimento do item."),
    ("growth", "Oficina de reparos", "Relacionar a oficina às ferramentas disponíveis.", "A ficha mostrou a lista de peças da turma."),
    ("finance", "Reserva para reposição", "Separar o valor das ferramentas que precisam de manutenção.", "O resumo agrupou as peças aguardando orçamento."),
    ("operations", "Inspeção do acervo", "Conferir o estado de cada ferramenta antes de outro empréstimo.", "A triagem separou os itens prontos para uso."),
    ("technology", "Roteiro dos encontros", "Relacionar cada encontro a uma turma ativa.", "A agenda de teste ocultou uma turma arquivada."),
    ("product", "Escolha de temas", "Permitir uma escolha por turma a cada mês.", "A prévia contabilizou uma escolha por turma."),
    ("growth", "Divulgação dos encontros", "Separar os convites por modalidade de oficina.", "A simulação agrupou convites em duas modalidades."),
    ("finance", "Bolsas de participação", "Reservar duas inscrições gratuitas por encontro.", "A planilha de teste preservou as duas vagas."),
    ("operations", "Lista de presença", "Registrar presenças por encontro sem duplicidade.", "A segunda leitura não aumentou a contagem."),
]
PROJECTS = [
    ("zaip-demo-agenda", "Agenda da oficina", "Organiza reservas e vagas das turmas."),
    ("zaip-demo-acervo", "Banco de ferramentas", "Acompanha empréstimos e devoluções."),
    ("zaip-demo-encontros", "Encontros de bairro", "Organiza a agenda de encontros da comunidade."),
]


def example():
    docs = {
        "context/business/README.md": (
            "# Oficina Aurora · Demonstração\n\n"
            "Todos os dados, datas, resultados e decisões desta oficina comunitária são fictícios. "
            "Explore as cinco áreas e abra as fontes de cada registro.\n\n"
            "[Projetos](../technology/project-catalog.md) · [Objetivos](../../goals/README.md) · "
            "[Políticas](../../policies/demo.md)\n"
        ),
        "goals/README.md": "# Objetivo de demonstração\n\nOrganizar oficinas abertas ao bairro. Ver DEC-9001 e DEC-9011.",
        "policies/demo.md": "# Política fictícia\n\nUsar somente nomes de grupos e contagens simuladas. Ver DEC-9002.",
    }
    base = datetime.now(timezone.utc).replace(hour=10, minute=0, second=0, microsecond=0) - timedelta(days=20)
    catalog = "# Portfólio fictício\n\n## Oficina Aurora\n\n"
    for number, (slug, name, description) in enumerate(PROJECTS):
        chat = f"00000000-0000-4000-8000-{number+1:012d}"
        start = base + timedelta(days=number*5)
        conversation = "memories/conversations/" + start.strftime("%Y_%m_%d_") + chat + ".md"
        header = dict(id=chat, registrada_em=start.isoformat(), area="product", assunto=name)
        docs[conversation] = "---\n" + json.dumps(header, ensure_ascii=False) + "\n---\n\n## " + name + "\n\nExemplo sintético."
        catalog += f"### {slug}\n\n**{name}** · Demonstração\n\n{description}\n\n"
        for j in range(5):
            i = number * 5 + j
            area, subject, decision, result = TOPICS[i]
            ref = f"DEMO-{i+1:03d}"
            dec = f"DEC-{9001+i}"
            related = f"DEC-{9001+(i+1)%len(TOPICS)}"
            path = f"context/{area}/{slug}.md"
            catalog += f"> [{subject}](../{area}/{slug}.md) · {ref} · {dec}\n\n"
            docs[path] = (f"# {subject}\n\nOficina Aurora · Exemplo sintético · {slug}\n\n"
                          f"- {dec} — {decision}\n\nVer também {related} e {ref}. "
                          f"[Projetos](../technology/project-catalog.md)\n")
            docs[conversation] += f"\n\n- {ref} · {subject} · {dec}"
            def time(minutes):
                return (start + timedelta(days=j, minutes=minutes)).isoformat()
            states = ["Rascunho", "Pronto", "Em execução", "Verificação", "Concluído"]
            if i == len(TOPICS)-1:
                states = states[:3]
            done = len(states) == 5
            choice = dict(fundamento=f"Simulação da oficina. {decision}", por="Equipe fictícia", resultado="aprovar")
            attempt = dict(executor="Equipe de demonstração", inicio=time(30), decisao=choice)
            if done:
                attempt.update(estado="Concluído", fim=time(60), atividade=result, resultado=result,
                               evidencias={decision:result}, referencias=[".agents/"+path])
            event = f"demo-{i+1:03d}"
            task = dict(format="zaip-task-1", id=ref, area=area, escopo=subject, projeto=slug,
                        criterios=[decision], depende=[f"DEMO-{i:03d}"] if j else [],
                        criada_em=time(0), decisao=choice, tentativas=[attempt], estado=states[-1],
                        movimentos=[dict(estado=state, em=time(k*15)) for k,state in enumerate(states)],
                        registro_memoria=dict(conversa=chat, arquivo=".agents/"+conversation,
                                              evento=event, tipo="Entrega" if done else "Decisão", task=ref))
            docs[f"memories/tasks/{ref}.json"] = json.dumps(task, ensure_ascii=False, indent=2)
            docs[f"memories/decisions/{ref}.md"] = (
                f"# Decisão fictícia\n\nChat: {chat}\nMarco: {event}-choice\nArea: {area}\n\n"
                f"{ref} · {dec} · {decision}\n\nFonte de demonstração .agents/{path}")
            if done:
                docs[f"memories/deliveries/{ref}.md"] = (
                    f"# Entrega fictícia\n\nChat: {chat}\nMarco: {event}\nArea: {area}\n\n"
                    f"{ref} · {dec} · {result}\n\nFonte de demonstração .agents/{path}")
    docs["context/technology/project-catalog.md"] = catalog
    docs["context/product/product-catalog.md"] = "# Produtos da Oficina Aurora · Demonstração\n\n## Oficinas comunitárias\n"
    for i, (slug, name, description) in enumerate(PROJECTS):
        kind = ("Produto", "Serviço", "Oferta")[i]
        action = ("Reservar uma vaga na oficina", "Retirar uma ferramenta", "Participar de um encontro")[i]
        audience = ("Famílias do bairro", "Pessoas que fazem pequenos reparos", "Voluntários da comunidade")[i]
        situation = ("Em validação", "Em uso", "Planejado")[i]
        docs["context/product/product-catalog.md"] += (
            f"\n### {name}\n\n- **Tipo** {kind}\n- **Estágio** {situation}\n"
            f"- **Público** {audience}\n- **Problema** {action} depende de uma confirmação da equipe.\n"
            f"- **Entrega** {description}\n- **Como funciona** {TOPICS[i*5][2]}\n"
            f"- **Situação** Cenário fictício de demonstração. {TOPICS[i*5][3]}\n"
            "- **Comercial** Participação gratuita na simulação.\n"
            "- **Próximo passo** Conferir a experiência com os participantes.\n"
            f"- **Projetos** `{slug}`\n- **Fontes** [DEC-{9001+i*5}](../technology/{slug}.md) · "
            "[Projetos](../technology/project-catalog.md)\n"
        )
    return docs
