"""Inventário do manual portátil e referências de cada skill da edição Free."""

import json
import re
from pathlib import Path


ONBOARDING = "skills/entender-projeto"
MANUAL = f"{ONBOARDING}/assets/manual"
ROUTER = "skills/coordenar-trabalho/references/manual"
AREAS = {
    "canais": "channels/central.md",
    "arquitetura": "architecture/software-architecture.md",
    "desenvolvimento": "development/stack.md",
    "branding": "branding/brandbook.md",
    "design": "design/product-design.md",
    "sistema": "design/DESIGN.md",
    "marketing": "marketing/strategy.md",
    "vendas": "sales/playbook.md",
    "growth": "growth/strategy.md",
    "operacoes": "operations/playbook.md",
    "dados": "data/analysis.md",
    "governanca": "governance/policies.md",
    "produto": "product/brief.md",
}
AGENTES = (
    "agent-orchestrator",
    "agent-builder",
    "agent-task-executor",
    "agent-analyst",
    "agent-finalizer",
    "agent-reviewer",
    "agent-integrator",
    "agent-auditor",
    "agent-text-summarizer",
    "agent-data-analyst",
    "agent-refactoring-specialist",
    "agent-frontend",
    "agent-backend",
    "agent-website-developer",
    "agent-designer",
    "agent-cloud-engineer",
    "agent-security-auditor",
    "agent-marketing-analyst",
    "agent-brand-strategist",
    "agent-growth-strategist",
    "agent-sales-specialist",
    "agent-general-operations",
    "agent-governance-compliance",
)
SQUADS = (
    "squad-critical-delivery",
    "squad-product-analysis",
    "squad-design-website",
    "squad-brand-marketing",
    "squad-growth-revops",
    "squad-sales-governance",
)
ROTAS = {
    "configurar-github": ("desenvolvimento",),
    "deploy-github": ("desenvolvimento",),
    "sincronizar-documentos": ("operacoes",),
    "analisar-campanhas-google-ads": ("marketing", "dados",),
    "analisar-campanhas-meta": ("marketing", "dados",),
    "analisar-dados": ("dados",),
    "analisar-dados-ga4": ("dados", "marketing",),
    "analisar-desempenho-vendedores": ("vendas", "dados",),
    "analisar-funil": ("growth", "vendas", "dados",),
    "analisar-midia-multicanal": ("marketing", "dados", "growth",),
    "analisar-vendas": ("vendas", "dados",),
    "aplicar-identidade-de-marca": ("branding", "marketing",),
    "apoiar-decisao": ("produto", "dados", "growth",),
    "atualizar-api-http": ("desenvolvimento", "arquitetura",),
    "atualizar-apresentacao-executiva": ("operacoes", "dados",),
    "atualizar-automacao": ("operacoes", "dados",),
    "atualizar-brandbook": ("branding",),
    "atualizar-brief-de-produto": ("produto",),
    "atualizar-calendario-editorial": ("marketing", "operacoes",),
    "atualizar-conteudo-instagram": ("marketing", "design",),
    "atualizar-conteudo-linkedin": ("marketing", "branding",),
    "atualizar-copy-anuncio-meta": ("marketing", "branding",),
    "atualizar-copy-conteudo": ("marketing", "branding",),
    "atualizar-copy-site": ("marketing", "branding",),
    "atualizar-criativo-anuncio-instagram": ("marketing", "design", "branding",),
    "atualizar-dependencias": ("desenvolvimento",),
    "atualizar-documento": ("operacoes",),
    "atualizar-ensaio-fotografico": ("branding", "design",),
    "atualizar-estrategia-de-growth": ("growth",),
    "atualizar-guia-de-arquitetura": ("arquitetura",),
    "atualizar-guia-de-design": ("design",),
    "atualizar-guia-de-design-system": ("sistema",),
    "atualizar-guia-de-stack": ("desenvolvimento",),
    "atualizar-imagem": ("design", "branding",),
    "atualizar-landing-page": ("design", "desenvolvimento", "marketing",),
    "atualizar-manual-de-operacoes": ("operacoes",),
    "atualizar-matriz-de-governanca": ("governanca",),
    "atualizar-mcp-local": ("desenvolvimento", "arquitetura",),
    "atualizar-memoria-empresa": ("operacoes",),
    "atualizar-plano-anual-growth": ("growth", "dados",),
    "atualizar-plano-cro": ("growth", "design", "dados",),
    "atualizar-plano-de-analise": ("dados",),
    "atualizar-plano-de-marketing": ("marketing",),
    "atualizar-plano-de-vendas": ("vendas", "growth",),
    "atualizar-plano-testes-ab": ("growth", "dados",),
    "atualizar-plataforma-de-marca": ("branding",),
    "atualizar-playbook-de-vendas": ("vendas",),
    "atualizar-plugin": ("desenvolvimento", "operacoes",),
    "atualizar-previsao-receita": ("vendas", "dados",),
    "atualizar-processo-receita-previsivel": ("vendas", "operacoes",),
    "atualizar-relatorio": ("dados", "operacoes",),
    "atualizar-roteiro-comercial": ("vendas",),
    "atualizar-roteiro-spin-selling": ("vendas",),
    "atualizar-skill": ("operacoes",),
    "auditar-seguranca-repositorio": ("governanca", "desenvolvimento",),
    "auditar-seo": ("marketing",),
    "avaliar-prontidao-aplicacao": ("arquitetura", "operacoes",),
    "calcular-cpl-cpo-cpv": ("dados", "marketing", "vendas",),
    "checar-deploy-producao": ("operacoes", "desenvolvimento",),
    "checar-pixel-meta": ("marketing", "dados",),
    "checar-tagueamento-ga4": ("dados", "marketing",),
    "conectar-crm": ("canais",),
    "conectar-email": ("canais",),
    "conectar-facebook-messenger": ("canais",),
    "conectar-ga4": ("canais",),
    "conectar-google-ads": ("canais",),
    "conectar-instagram": ("canais",),
    "conectar-meta-ads": ("canais",),
    "conectar-servico-api-mcp": ("canais",),
    "conectar-youtube": ("canais",),
    "configurar-central-omnichannel": ("canais",),
    "configurar-ga4": ("marketing", "dados",),
    "configurar-gtm": ("marketing", "dados",),
    "consultar-documentacao-tecnica": ("operacoes",),
    "corrigir-codificacao-texto": ("desenvolvimento",),
    "criar-api-http": ("desenvolvimento", "arquitetura",),
    "criar-apresentacao-executiva": ("operacoes", "dados",),
    "criar-automacao": ("operacoes", "dados",),
    "criar-brandbook": ("branding",),
    "criar-brief-de-produto": ("produto",),
    "criar-calendario-editorial": ("marketing", "operacoes",),
    "criar-conteudo-instagram": ("marketing", "design",),
    "criar-conteudo-linkedin": ("marketing", "branding",),
    "criar-copy-anuncio-meta": ("marketing", "branding",),
    "criar-copy-conteudo": ("marketing", "branding",),
    "criar-copy-site": ("marketing", "branding",),
    "criar-criativo-anuncio-instagram": ("marketing", "design", "branding",),
    "criar-documento": ("operacoes",),
    "criar-ensaio-fotografico": ("branding", "design",),
    "criar-estrategia-de-growth": ("growth",),
    "criar-guia-de-arquitetura": ("arquitetura",),
    "criar-guia-de-design": ("design",),
    "criar-guia-de-design-system": ("sistema",),
    "criar-guia-de-stack": ("desenvolvimento",),
    "criar-imagem": ("design", "branding",),
    "criar-landing-page": ("design", "desenvolvimento", "marketing",),
    "criar-manual-de-operacoes": ("operacoes",),
    "criar-matriz-de-governanca": ("governanca",),
    "criar-mcp-local": ("desenvolvimento", "arquitetura",),
    "criar-memoria-empresa": ("operacoes",),
    "criar-plano-anual-growth": ("growth", "dados",),
    "criar-plano-cro": ("growth", "design", "dados",),
    "criar-plano-de-analise": ("dados",),
    "criar-plano-de-marketing": ("marketing",),
    "criar-plano-de-vendas": ("vendas", "growth",),
    "criar-plano-testes-ab": ("growth", "dados",),
    "criar-plataforma-de-marca": ("branding",),
    "criar-playbook-de-vendas": ("vendas",),
    "criar-plugin": ("desenvolvimento", "operacoes",),
    "criar-previsao-receita": ("vendas", "dados",),
    "criar-processo-receita-previsivel": ("vendas", "operacoes",),
    "criar-relatorio": ("dados", "operacoes",),
    "criar-roteiro-comercial": ("vendas",),
    "criar-roteiro-spin-selling": ("vendas",),
    "criar-skill": ("operacoes",),
    "definir-cache": ("arquitetura",),
    "desenhar-arquitetura": ("arquitetura", "desenvolvimento",),
    "desenvolver-frontend": ("desenvolvimento", "sistema",),
    "diagnosticar-performance-aplicacao": ("desenvolvimento",),
    "documentar-processo": ("operacoes",),
    "especialista-aaron-vendas": ("vendas", "growth",),
    "especialista-ana-auditoria": ("governanca", "dados",),
    "especialista-bia-produto": ("produto", "dados",),
    "especialista-clara-operacoes": ("operacoes", "dados",),
    "especialista-dan-infraestrutura": ("arquitetura", "operacoes",),
    "especialista-dani-integracao": ("desenvolvimento", "arquitetura",),
    "especialista-dave-coordenacao": ("produto", "operacoes",),
    "especialista-doug-frontend": ("desenvolvimento", "sistema",),
    "especialista-gabi-dados": ("dados", "growth",),
    "especialista-gui-qualidade": ("produto", "operacoes",),
    "especialista-jonny-sites": ("desenvolvimento", "design", "marketing",),
    "especialista-leo-engenharia": ("desenvolvimento", "produto",),
    "especialista-lia-redacao": ("operacoes", "produto",),
    "especialista-lucia-marketing": ("marketing", "branding",),
    "especialista-luiz-seguranca": ("governanca", "desenvolvimento",),
    "especialista-manu-design": ("design", "sistema",),
    "especialista-nanda-revisao": ("arquitetura", "desenvolvimento",),
    "especialista-rafa-lideranca-tecnica": ("arquitetura", "desenvolvimento",),
    "especialista-renata-governanca": ("governanca", "operacoes",),
    "especialista-robert-growth": ("growth", "dados",),
    "especialista-sarah-branding": ("branding", "design",),
    "especialista-tati-refatoracao": ("arquitetura", "desenvolvimento",),
    "especialista-will-backend": ("desenvolvimento", "arquitetura",),
    "estruturar-vendas-crm": ("vendas", "governanca",),
    "executar-qa-entrega": ("produto", "desenvolvimento",),
    "gerir-segredos": ("governanca",),
    "google-ads": ("marketing", "dados",),
    "implementar-backend": ("desenvolvimento", "arquitetura",),
    "implementar-uploads": ("desenvolvimento", "governanca",),
    "instrumentar-aplicacao": ("arquitetura",),
    "integrar-apis-webhooks": ("desenvolvimento",),
    "investigar-problema": ("desenvolvimento",),
    "isolar-acesso-por-conta": ("desenvolvimento", "governanca",),
    "ler-teste-ab": ("dados", "growth",),
    "medir-conversoes-google-ads": ("marketing", "dados",),
    "medir-conversoes-meta": ("marketing", "dados",),
    "melhorar-formulario-lp": ("design", "desenvolvimento", "marketing",),
    "meta-ads": ("marketing", "dados",),
    "migrar-banco": ("desenvolvimento",),
    "modelar-dados": ("desenvolvimento", "arquitetura",),
    "monitorar-comentarios-instagram": ("canais",),
    "monitorar-comentarios-youtube": ("canais",),
    "monitorar-directs-instagram": ("canais",),
    "monitorar-messenger-facebook": ("canais",),
    "operar-com-dot": ("canais",),
    "organizar-design-system": ("sistema", "design",),
    "organizar-dia-de-trabalho": ("canais",),
    "otimizar-conversao-lp": ("growth", "design",),
    "otimizar-imagens": ("desenvolvimento", "design",),
    "otimizar-midia-paga": ("marketing", "growth",),
    "otimizar-performance-web": ("desenvolvimento", "design",),
    "otimizar-site": ("design", "desenvolvimento", "marketing",),
    "planejar-campanha": ("marketing", "branding",),
    "planejar-growth-revops": ("growth", "dados",),
    "planejar-infraestrutura": ("arquitetura", "operacoes",),
    "planejar-integracao-ferramentas": ("operacoes",),
    "planejar-mensuracao": ("dados", "marketing",),
    "planejar-mudanca": ("produto", "arquitetura",),
    "planejar-recuperacao": ("operacoes", "arquitetura",),
    "planejar-testes": ("desenvolvimento", "produto",),
    "preparar-ambiente-dev": ("desenvolvimento",),
    "preparar-cloudflare": ("arquitetura", "operacoes",),
    "preparar-container": ("desenvolvimento",),
    "preparar-email": ("marketing",),
    "preparar-notas-de-versao": ("operacoes",),
    "preparar-pipeline-github": ("desenvolvimento",),
    "preparar-reuniao": ("operacoes", "produto",),
    "priorizar-carteira": ("vendas", "growth",),
    "processar-filas": ("arquitetura",),
    "publicar-instagram": ("canais",),
    "redesenhar-interface": ("design", "sistema",),
    "refatorar-projeto": ("arquitetura", "desenvolvimento",),
    "relatar-indicadores": ("dados",),
    "responder-interacao-canal": ("canais",),
    "revisar-entrega": ("desenvolvimento", "produto",),
    "revisar-integracao-meta": ("governanca", "desenvolvimento",),
    "revisar-prontidao-site": ("design", "desenvolvimento",),
    "revisar-seguranca-aplicacao": ("governanca",),
    "separar-comandos-consultas": ("arquitetura", "desenvolvimento",),
    "sincronizar-lead-crm": ("canais",),
    "triar-caixa-omnichannel": ("canais",),
}
PARES = {
    "criar-guia-de-arquitetura": "atualizar-guia-de-arquitetura",
    "criar-guia-de-stack": "atualizar-guia-de-stack",
    "criar-brandbook": "atualizar-brandbook",
    "criar-guia-de-design": "atualizar-guia-de-design",
    "criar-guia-de-design-system": "atualizar-guia-de-design-system",
    "criar-plano-de-marketing": "atualizar-plano-de-marketing",
    "criar-playbook-de-vendas": "atualizar-playbook-de-vendas",
    "criar-estrategia-de-growth": "atualizar-estrategia-de-growth",
    "criar-manual-de-operacoes": "atualizar-manual-de-operacoes",
    "criar-plano-de-analise": "atualizar-plano-de-analise",
    "criar-matriz-de-governanca": "atualizar-matriz-de-governanca",
    "criar-brief-de-produto": "atualizar-brief-de-produto",
    "criar-memoria-empresa": "atualizar-memoria-empresa",
    "criar-documento": "atualizar-documento",
    "criar-relatorio": "atualizar-relatorio",
    "criar-imagem": "atualizar-imagem",
    "criar-api-http": "atualizar-api-http",
    "criar-mcp-local": "atualizar-mcp-local",
    "criar-landing-page": "atualizar-landing-page",
    "criar-skill": "atualizar-skill",
    "criar-plataforma-de-marca": "atualizar-plataforma-de-marca",
    "criar-copy-site": "atualizar-copy-site",
    "criar-plano-anual-growth": "atualizar-plano-anual-growth",
    "criar-plano-de-vendas": "atualizar-plano-de-vendas",
    "criar-roteiro-comercial": "atualizar-roteiro-comercial",
    "criar-processo-receita-previsivel": "atualizar-processo-receita-previsivel",
    "criar-roteiro-spin-selling": "atualizar-roteiro-spin-selling",
    "criar-copy-anuncio-meta": "atualizar-copy-anuncio-meta",
    "criar-criativo-anuncio-instagram": "atualizar-criativo-anuncio-instagram",
    "criar-conteudo-linkedin": "atualizar-conteudo-linkedin",
    "criar-conteudo-instagram": "atualizar-conteudo-instagram",
    "criar-ensaio-fotografico": "atualizar-ensaio-fotografico",
    "criar-copy-conteudo": "atualizar-copy-conteudo",
    "criar-plano-testes-ab": "atualizar-plano-testes-ab",
    "criar-plano-cro": "atualizar-plano-cro",
    "criar-previsao-receita": "atualizar-previsao-receita",
    "criar-calendario-editorial": "atualizar-calendario-editorial",
    "criar-apresentacao-executiva": "atualizar-apresentacao-executiva",
    "criar-plugin": "atualizar-plugin",
    "criar-automacao": "atualizar-automacao",
}
PERFIS = {
    "especialista-dave-coordenacao": "agent-orchestrator",
    "especialista-rafa-lideranca-tecnica": "agent-builder",
    "especialista-leo-engenharia": "agent-task-executor",
    "especialista-bia-produto": "agent-analyst",
    "especialista-gui-qualidade": "agent-finalizer",
    "especialista-nanda-revisao": "agent-reviewer",
    "especialista-dani-integracao": "agent-integrator",
    "especialista-ana-auditoria": "agent-auditor",
    "especialista-lia-redacao": "agent-text-summarizer",
    "especialista-gabi-dados": "agent-data-analyst",
    "especialista-tati-refatoracao": "agent-refactoring-specialist",
    "especialista-doug-frontend": "agent-frontend",
    "especialista-will-backend": "agent-backend",
    "especialista-jonny-sites": "agent-website-developer",
    "especialista-manu-design": "agent-designer",
    "especialista-dan-infraestrutura": "agent-cloud-engineer",
    "especialista-luiz-seguranca": "agent-security-auditor",
    "especialista-lucia-marketing": "agent-marketing-analyst",
    "especialista-sarah-branding": "agent-brand-strategist",
    "especialista-robert-growth": "agent-growth-strategist",
    "especialista-aaron-vendas": "agent-sales-specialist",
    "especialista-clara-operacoes": "agent-general-operations",
    "especialista-renata-governanca": "agent-governance-compliance",
}
KIT = (
    "criar-skill",
    "atualizar-skill",
    "criar-api-http",
    "atualizar-api-http",
    "criar-mcp-local",
    "atualizar-mcp-local",
    "criar-plugin",
    "atualizar-plugin",
    "criar-automacao",
    "atualizar-automacao",
    "integrar-apis-webhooks",
    "conectar-servico-api-mcp",
)
AUTORIA = "skills/criar-skill"
KIT_BASE = ("references/padrao-autoria.md", "scripts/verificar_entrega.py")
EXEMPLOS = {
    "assets/modelo-skill.md": ("atualizar-skill", "criar-plugin", "atualizar-plugin"),
    "assets/modelo-plugin.json": ("criar-plugin", "atualizar-plugin"),
    "assets/listagem-mcp.json": ("criar-mcp-local", "atualizar-mcp-local"),
    "assets/exemplo-fluxo.json": ("criar-automacao", "atualizar-automacao", "integrar-apis-webhooks", "conectar-servico-api-mcp"),
}


MEMORIAS = ("branding", "design", "marketing", "sales", "growth", "operations",
            "development", "architecture", "data")
MODELO_WORD = "skills/criar-brandbook/assets/modelo-brandbook.docx"
SUBAGENTES = f"{ONBOARDING}/assets/subagentes"


def documentos():
    return sorted([
        "INDICE.md", "COMECE-AQUI.md", "CATALOGO.md", "MEMORIA.md", "PARES.md",
        "channels/receitas.md", "branding/itens-brandbook.md", *AREAS.values(),
        *(f"agentes/{nome}.md" for nome in AGENTES),
        *(f"squads/{nome}.md" for nome in SQUADS),
    ])


def copias():
    """Cópias tornam cada skill utilizável mesmo quando o host isola sua pasta."""
    for doc in documentos():
        yield f"{MANUAL}/{doc}", f"{ROUTER}/{doc}"
    for skill, areas in ROTAS.items():
        yield f"{MANUAL}/PARES.md", f"skills/{skill}/references/PARES.md"
        for area in areas:
            yield f"{MANUAL}/{AREAS[area]}", f"skills/{skill}/references/zaip/{area}.md"
        if "branding" in areas:
            yield f"{MANUAL}/branding/itens-brandbook.md", f"skills/{skill}/references/zaip/itens-brandbook.md"
        if "canais" in areas:
            yield f"{MANUAL}/channels/receitas.md", f"skills/{skill}/references/zaip/receitas.md"
    yield f"{ONBOARDING}/assets/empresa.md", "skills/criar-memoria-empresa/assets/empresa.md"
    yield f"{ONBOARDING}/assets/canais.md", "skills/configurar-central-omnichannel/assets/canais.md"
    yield "skills/criar-plano-anual-growth/assets/ano-trimestres-meses.md", "skills/atualizar-plano-anual-growth/assets/ano-trimestres-meses.md"
    yield "skills/criar-plano-de-marketing/assets/plano-de-canais.md", "skills/atualizar-plano-de-marketing/assets/plano-de-canais.md"
    yield "skills/criar-plano-de-vendas/assets/meta-e-carteira.md", "skills/atualizar-plano-de-vendas/assets/meta-e-carteira.md"
    for nome in ("criar-brandbook", "atualizar-brandbook"):
        yield f"{MANUAL}/branding/itens-brandbook.md", f"skills/{nome}/assets/modelo-brandbook.md"
    for nome in ("criar-memoria-empresa", "atualizar-memoria-empresa"):
        yield f"{MANUAL}/MEMORIA.md", f"skills/{nome}/references/memoria.md"
    yield MODELO_WORD, "skills/atualizar-brandbook/assets/modelo-brandbook.docx"
    for skill in KIT:
        if skill != "criar-skill":
            for nome in KIT_BASE:
                yield f"{AUTORIA}/{nome}", f"skills/{skill}/{nome}"
    for nome, skills in EXEMPLOS.items():
        for skill in skills:
            yield f"{AUTORIA}/{nome}", f"skills/{skill}/{nome}"


def modelo_de_subagente(ficha):
    titulo, *secoes = ficha.split("\n## ")
    nome, separador, especialidade = titulo.splitlines()[0].removeprefix("# ").partition(" · ")
    origem = re.search(r"^\*\*Função de origem\*\* `([a-z]+(?:_[a-z]+)*)`\s*$", titulo, re.MULTILINE)
    if not separador or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", nome) or origem is None:
        raise ValueError(f"Nome ou função de origem inválidos na ficha de {nome!r}")
    rotulo = f"{nome} {origem[1].replace('_', ' ')} zaip agent"
    identificador = rotulo.lower().replace(" ", "_")
    partes = dict(secao.split("\n", 1) for secao in secoes)
    descricao = f"{rotulo} · {especialidade}. {partes['Quando aplicar este perfil'].strip()}"
    instrucoes = "\n\n".join([
        f"Identifique sua participação como “{rotulo}”. Atue na especialidade de {especialidade}.",
        partes["Método e entrega"].strip(),
        partes["Atuação em uma demanda real"].strip(),
    ])
    # Strings básicas TOML aceitam os escapes JSON usados nas linhas de texto.
    campos = [
        f"name = {json.dumps(identificador, ensure_ascii=False)}",
        f"nickname_candidates = {json.dumps([rotulo], ensure_ascii=False)}",
        f"description = {json.dumps(descricao, ensure_ascii=False)}",
        'developer_instructions = """',
        *(json.dumps(linha, ensure_ascii=False)[1:-1] for linha in instrucoes.splitlines()),
        '"""',
    ]
    return f"{SUBAGENTES}/{nome.lower()}.toml", ("\n".join(campos) + "\n").encode("utf-8")


def perfis_de_atuacao(fonte):
    if len(PERFIS) != len(AGENTES) or set(PERFIS.values()) != set(AGENTES):
        raise ValueError("Os especialistas e as fichas do catálogo devem corresponder um a um")
    modelos = set()
    for skill, perfil in PERFIS.items():
        ficha = (fonte / MANUAL / "agentes" / f"{perfil}.md").read_text(encoding="utf-8")
        conteudo, separador, _ = ficha.partition("\n## Guias da área")
        if not separador:
            raise ValueError(f"Ficha incompleta: {perfil}")
        yield f"skills/{skill}/references/atuacao.md", (conteudo.rstrip() + "\n").encode("utf-8")
        caminho, modelo = modelo_de_subagente(conteudo)
        if caminho in modelos:
            raise ValueError(f"Subagentes com o mesmo nome no catálogo: {caminho}")
        modelos.add(caminho)
        yield caminho, modelo


def sincronizar_referencias(fonte):
    for arquivo, conteudo in perfis_de_atuacao(fonte):
        caminho = fonte / arquivo
        caminho.parent.mkdir(parents=True, exist_ok=True)
        if not caminho.exists() or caminho.read_bytes() != conteudo:
            caminho.write_bytes(conteudo)
    for origem, destino in copias():
        caminho = fonte / destino
        conteudo = (fonte / origem).read_bytes()
        if not caminho.exists() or caminho.read_bytes() != conteudo:
            caminho.parent.mkdir(parents=True, exist_ok=True)
            caminho.write_bytes(conteudo)


if __name__ == "__main__":
    sincronizar_referencias(Path(__file__).resolve().parents[1] / "plugins" / "zaip-aios-free")
