"""Planeje uma rota local, sem chamar agentes nem conceder autorização."""
import argparse
import json
from pathlib import Path
from project_config import consultar

CATALOG = {
  "zaip-agent-marketing-analyst": {
    "name": "Lucia",
    "skill": "especialista-lucia-marketing",
    "tribe": "Growth",
    "squad": "squad-growth-conteudo",
    "task_name": "lucia_estrategista_de_marketing_zaip_agent"
  },
  "zaip-agent-social-community": {
    "name": "Sol",
    "skill": "especialista-sol-social-comunidade",
    "tribe": "Growth",
    "squad": "squad-growth-conteudo",
    "task_name": "sol_gestora_de_redes_sociais_e_comunidade_zaip_agent"
  },
  "zaip-agent-paid-media": {
    "name": "Enzo",
    "skill": "especialista-enzo-midia-paga",
    "tribe": "Growth",
    "squad": "squad-growth-aquisicao",
    "task_name": "enzo_especialista_em_midia_paga_zaip_agent"
  },
  "zaip-agent-cro-experimentation": {
    "name": "Iris",
    "skill": "especialista-iris-cro",
    "tribe": "Growth",
    "squad": "squad-growth-aquisicao",
    "task_name": "iris_especialista_em_otimizacao_de_conversao_zaip_agent"
  },
  "zaip-agent-sdr": {
    "name": "Dani",
    "skill": "especialista-dani-sdr",
    "tribe": "Growth",
    "squad": "squad-growth-vendas",
    "task_name": "dani_sdr_de_qualificacao_de_leads_zaip_agent"
  },
  "zaip-agent-sales-specialist": {
    "name": "Aaron",
    "skill": "especialista-aaron-vendas",
    "tribe": "Growth",
    "squad": "squad-growth-vendas",
    "task_name": "aaron_especialista_em_vendas_zaip_agent"
  },
  "zaip-agent-business-development": {
    "name": "Theo",
    "skill": "especialista-theo-parcerias",
    "tribe": "Growth",
    "squad": "squad-growth-vendas",
    "task_name": "theo_executivo_de_desenvolvimento_de_negocios_zaip_agent"
  },
  "zaip-agent-data-analyst": {
    "name": "Gabi",
    "skill": "especialista-gabi-dados",
    "tribe": "Growth",
    "squad": "squad-growth-revops",
    "task_name": "gabi_analista_de_dados_de_receita_zaip_agent"
  },
  "zaip-agent-growth-strategist": {
    "name": "Ana",
    "skill": "especialista-ana-growth",
    "tribe": "Growth",
    "squad": "squad-growth-revops",
    "task_name": "ana_diretora_de_growth_zaip_agent"
  },
  "zaip-agent-people-operations": {
    "name": "Marina",
    "skill": "especialista-marina-pessoas",
    "tribe": "Ops",
    "squad": "squad-operacoes-pessoas",
    "task_name": "marina_analista_de_recursos_humanos_zaip_agent"
  },
  "zaip-agent-service-delivery": {
    "name": "Caio",
    "skill": "especialista-caio-implantacao",
    "tribe": "Ops",
    "squad": "squad-operacoes-entrega",
    "task_name": "caio_gerente_de_implantacao_zaip_agent"
  },
  "zaip-agent-general-operations": {
    "name": "Clara",
    "skill": "especialista-clara-operacoes",
    "tribe": "Ops",
    "squad": "squad-operacoes-entrega",
    "task_name": "clara_diretora_de_operacoes_zaip_agent"
  },
  "zaip-agent-writer": {
    "name": "Lia",
    "skill": "especialista-lia-redacao",
    "tribe": "Ops",
    "squad": "squad-operacoes-entrega",
    "task_name": "lia_redatora_tecnica_zaip_agent"
  },
  "zaip-agent-customer-success": {
    "name": "Maia",
    "skill": "especialista-maia-sucesso-cliente",
    "tribe": "Ops",
    "squad": "squad-operacoes-clientes",
    "task_name": "maia_gerente_de_sucesso_do_cliente_zaip_agent"
  },
  "zaip-agent-customer-support": {
    "name": "Nina",
    "skill": "especialista-nina-atendimento",
    "tribe": "Ops",
    "squad": "squad-operacoes-clientes",
    "task_name": "nina_analista_de_suporte_ao_cliente_zaip_agent"
  },
  "zaip-agent-finalizer": {
    "name": "Gui",
    "skill": "especialista-gui-qualidade",
    "tribe": "Ops",
    "squad": "squad-operacoes-qualidade",
    "task_name": "gui_especialista_em_qualidade_de_entrega_zaip_agent"
  },
  "zaip-agent-auditor": {
    "name": "Paula",
    "skill": "especialista-paula-qualidade",
    "tribe": "Ops",
    "squad": "squad-operacoes-qualidade",
    "task_name": "paula_auditora_de_qualidade_zaip_agent"
  },
  "zaip-agent-orchestrator": {
    "name": "Manu",
    "skill": "especialista-manu-direcao-produto",
    "tribe": "Produto",
    "squad": "squad-produto-portfolio",
    "task_name": "manu_diretora_de_produto_zaip_agent"
  },
  "zaip-agent-analyst": {
    "name": "Bia",
    "skill": "especialista-bia-produto",
    "tribe": "Produto",
    "squad": "squad-produto-portfolio",
    "task_name": "bia_gerente_de_produto_zaip_agent"
  },
  "zaip-agent-brand-strategist": {
    "name": "Robert",
    "skill": "especialista-robert-branding",
    "tribe": "Produto",
    "squad": "squad-produto-branding",
    "task_name": "robert_estrategista_de_marca_zaip_agent"
  },
  "zaip-agent-brand-designer": {
    "name": "Lara",
    "skill": "especialista-lara-design-marca",
    "tribe": "Produto",
    "squad": "squad-produto-branding",
    "task_name": "lara_designer_de_marca_zaip_agent"
  },
  "zaip-agent-designer": {
    "name": "Elisa",
    "skill": "especialista-elisa-design",
    "tribe": "Produto",
    "squad": "squad-produto-experiencia",
    "task_name": "elisa_designer_de_produto_zaip_agent"
  },
  "zaip-agent-ux-researcher": {
    "name": "Ravi",
    "skill": "especialista-ravi-pesquisa-experiencia",
    "tribe": "Produto",
    "squad": "squad-produto-experiencia",
    "task_name": "ravi_pesquisador_de_experiencia_do_usuario_zaip_agent"
  },
  "zaip-agent-tracking-specialist": {
    "name": "Hugo",
    "skill": "especialista-hugo-tracking",
    "tribe": "Produto",
    "squad": "squad-produto-retencao",
    "task_name": "hugo_especialista_em_mensuracao_digital_zaip_agent"
  },
  "zaip-agent-product-retention": {
    "name": "Mel",
    "skill": "especialista-mel-ativacao-retencao",
    "tribe": "Produto",
    "squad": "squad-produto-retencao",
    "task_name": "mel_especialista_em_ativacao_e_retencao_de_produto_zaip_agent"
  },
  "zaip-agent-builder": {
    "name": "Rafa",
    "skill": "especialista-rafa-lideranca-tecnica",
    "tribe": "Tech",
    "squad": "squad-tecnologia-engenharia",
    "task_name": "rafa_diretor_de_tecnologia_zaip_agent"
  },
  "zaip-agent-reviewer": {
    "name": "Nanda",
    "skill": "especialista-nanda-engenharia",
    "tribe": "Tech",
    "squad": "squad-tecnologia-engenharia",
    "task_name": "nanda_engenheira_principal_de_software_zaip_agent"
  },
  "zaip-agent-frontend": {
    "name": "Doug",
    "skill": "especialista-doug-frontend",
    "tribe": "Tech",
    "squad": "squad-tecnologia-engenharia",
    "task_name": "doug_engenheiro_de_front_end_zaip_agent"
  },
  "zaip-agent-website-developer": {
    "name": "Jonny",
    "skill": "especialista-jonny-sites",
    "tribe": "Tech",
    "squad": "squad-tecnologia-engenharia",
    "task_name": "jonny_desenvolvedor_web_zaip_agent"
  },
  "zaip-agent-task-executor": {
    "name": "Leo",
    "skill": "especialista-leo-plataforma",
    "tribe": "Tech",
    "squad": "squad-tecnologia-plataforma",
    "task_name": "leo_engenheiro_de_plataforma_zaip_agent"
  },
  "zaip-agent-refactoring-specialist": {
    "name": "Tati",
    "skill": "especialista-tati-refatoracao",
    "tribe": "Tech",
    "squad": "squad-tecnologia-plataforma",
    "task_name": "tati_engenheira_de_refatoracao_zaip_agent"
  },
  "zaip-agent-cloud-engineer": {
    "name": "Dan",
    "skill": "especialista-dan-infraestrutura",
    "tribe": "Tech",
    "squad": "squad-tecnologia-infra",
    "task_name": "dan_engenheiro_de_infraestrutura_em_nuvem_zaip_agent"
  },
  "zaip-agent-security-auditor": {
    "name": "Luiz",
    "skill": "especialista-luiz-seguranca",
    "tribe": "Tech",
    "squad": "squad-tecnologia-infra",
    "task_name": "luiz_auditor_de_seguranca_zaip_agent"
  },
  "zaip-agent-integrator": {
    "name": "Danilo",
    "skill": "especialista-danilo-integracao-dados",
    "tribe": "Tech",
    "squad": "squad-tecnologia-dados",
    "task_name": "danilo_engenheiro_de_integracao_de_dados_zaip_agent"
  },
  "zaip-agent-backend": {
    "name": "Will",
    "skill": "especialista-will-engenharia-dados",
    "tribe": "Tech",
    "squad": "squad-tecnologia-dados",
    "task_name": "will_engenheiro_de_dados_zaip_agent"
  },
  "zaip-agent-financial-strategist": {
    "name": "John",
    "skill": "especialista-john-financas",
    "tribe": "Finance",
    "squad": "squad-gestao-estrategia",
    "task_name": "john_diretor_financeiro_zaip_agent"
  },
  "zaip-agent-chief-executive": {
    "name": "Dave",
    "skill": "especialista-dave-direcao-executiva",
    "tribe": "Finance",
    "squad": "squad-gestao-estrategia",
    "task_name": "dave_diretor_executivo_zaip_agent"
  },
  "zaip-agent-finance-operations": {
    "name": "Ivo",
    "skill": "especialista-ivo-tesouraria",
    "tribe": "Finance",
    "squad": "squad-gestao-financeiro",
    "task_name": "ivo_analista_de_tesouraria_e_faturamento_zaip_agent"
  },
  "zaip-agent-accounting-operations": {
    "name": "Cora",
    "skill": "especialista-cora-contabil-fiscal",
    "tribe": "Finance",
    "squad": "squad-gestao-financeiro",
    "task_name": "cora_analista_contabil_e_fiscal_zaip_agent"
  },
  "zaip-agent-legal-operations": {
    "name": "Helena",
    "skill": "especialista-helena-contratos",
    "tribe": "Finance",
    "squad": "squad-gestao-juridico",
    "task_name": "helena_analista_de_operacoes_juridicas_zaip_agent"
  },
  "zaip-agent-governance-compliance": {
    "name": "Renata",
    "skill": "especialista-renata-governanca",
    "tribe": "Finance",
    "squad": "squad-gestao-juridico",
    "task_name": "renata_especialista_em_governanca_e_compliance_zaip_agent"
  },
  "zaip-agent-payments-billing": {
    "name": "Vera",
    "skill": "especialista-vera-payments-billing",
    "tribe": "Finance",
    "squad": "squad-gestao-payments-billing",
    "task_name": "vera_especialista_em_pagamentos_e_assinaturas_zaip_agent"
  }
}
DIRECTORS = {"Tech": "Rafa", "Growth": "Ana", "Finance": "John", "Ops": "Clara", "Produto": "Manu"}


def plan(config, kind, roles, *, explicit=False, no_delegate=False, host="sequencial", child=False):
    mode = config["orchestration"]
    result = dict(orchestration=mode, coordenador="chat", rotas=[], papeis={}, chamadas_realizadas=0,
                  execucao="chat", autoriza_efeitos=False)
    if not config["ativo"] or child or (kind == "consulta" and not explicit):
        return result
    names = {row["name"]: key for key, row in CATALOG.items()}
    roles = list(dict.fromkeys(names.get(role, role) for role in roles))
    if not roles or any(role not in CATALOG for role in roles):
        raise ValueError("Selecione os papéis necessários pelo nome ou ID do catálogo.")
    groups = {}
    for role in roles:
        agent = CATALOG[role]
        area = "Growth" if agent["name"] == "Hugo" else agent["tribe"]
        groups.setdefault(area, []).append(agent["name"])
    ceo = not explicit and mode != "Direct"
    owner = "Dave" if ceo else "chat"
    result["coordenador"] = owner
    via = ceo and (mode == "Hierarchical" or kind != "simples" or len(groups) > 1)
    for area, people in groups.items():
        director = DIRECTORS[area]
        for person in people:
            path = [owner]
            if via and person != "Dave":
                path.append(director)
            if person not in path:
                path.append(person)
            result["rotas"].append(path + path[-2::-1])
            for name in path[1:]:
                result["papeis"][names[name]] = CATALOG[names[name]]
    if config["delegar"] and not no_delegate and host != "chat" and result["papeis"]:
        if mode != "Direct" or explicit or kind != "simples" or len(groups) > 1:
            result["execucao"] = host
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projeto", type=Path, default=Path.cwd())
    parser.add_argument("--tipo", choices=("consulta", "simples", "complexa", "estrategia", "conflito"), required=True)
    parser.add_argument("--papel", action="append", default=[])
    parser.add_argument("--explicito", action="store_true", help="Agente ou squad escolhido pela pessoa.")
    parser.add_argument("--sem-delegar", action="store_true")
    parser.add_argument("--subagente", action="store_true")
    parser.add_argument("--host", choices=("chat", "sequencial", "aninhado"), default="chat")
    args = parser.parse_args()
    try:
        route = plan(consultar(args.projeto.resolve()), args.tipo, args.papel, explicit=args.explicito,
                     no_delegate=args.sem_delegar, host=args.host, child=args.subagente)
        print(json.dumps(route, ensure_ascii=True))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Rota: {exc}\n")
