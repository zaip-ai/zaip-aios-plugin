"""Planeje uma rota local, sem chamar agentes nem conceder autorização."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
if sys.version_info < (3, 11):
    sys.exit("A orquestração requer Python 3.11 ou superior. Use o mesmo Python da instalação.")
from identidades import check_selected
from project_config import consultar
from registro_instalacao import MARKER, read_record
from task_queue import local
from velocidade import chat_policy, check_speed

VERSION = "6.3.1"
CATALOG = {
  "zaip-agent-marketing-analyst": {
    "name": "Lucia",
    "skill": "especialista-lucia-marketing",
    "tribe": "Growth",
    "squad": "squad-growth-conteudo",
    "task_name": "lucia_estrategista_de_marketing_zaip_agent",
    "nickname": "Lucia Estrategista de Marketing Zaip Agent",
    "file": "lucia-estrategista-de-marketing.toml",
    "aliases": [
      "Lucia",
      "agent-marketing-analyst",
      "zaip-agent-marketing-analyst",
      "lucia_marketing_analyst_zaip_agent",
      "especialista-lucia-marketing",
      "Lucia Estrategista de Marketing Zaip Agent",
      "lucia_estrategista_de_marketing_zaip_agent"
    ]
  },
  "zaip-agent-social-community": {
    "name": "Sol",
    "skill": "especialista-sol-social-comunidade",
    "tribe": "Growth",
    "squad": "squad-growth-conteudo",
    "task_name": "sol_gestora_de_redes_sociais_e_comunidade_zaip_agent",
    "nickname": "Sol Gestora de Redes Sociais e Comunidade Zaip Agent",
    "file": "sol-gestora-de-redes-sociais-e-comunidade.toml",
    "aliases": [
      "Sol",
      "agent-social-community",
      "zaip-agent-social-community",
      "sol_social_community_zaip_agent",
      "especialista-sol-social-comunidade",
      "Sol Gestora de Redes Sociais e Comunidade Zaip Agent",
      "sol_gestora_de_redes_sociais_e_comunidade_zaip_agent"
    ]
  },
  "zaip-agent-paid-media": {
    "name": "Enzo",
    "skill": "especialista-enzo-midia-paga",
    "tribe": "Growth",
    "squad": "squad-growth-aquisicao",
    "task_name": "enzo_especialista_em_midia_paga_zaip_agent",
    "nickname": "Enzo Especialista em Midia Paga Zaip Agent",
    "file": "enzo-especialista-em-midia-paga.toml",
    "aliases": [
      "Enzo",
      "agent-paid-media",
      "zaip-agent-paid-media",
      "enzo_paid_media_zaip_agent",
      "especialista-enzo-midia-paga",
      "Enzo Especialista em Midia Paga Zaip Agent",
      "enzo_especialista_em_midia_paga_zaip_agent"
    ]
  },
  "zaip-agent-cro-experimentation": {
    "name": "Iris",
    "skill": "especialista-iris-cro",
    "tribe": "Growth",
    "squad": "squad-growth-aquisicao",
    "task_name": "iris_especialista_em_otimizacao_de_conversao_zaip_agent",
    "nickname": "Iris Especialista em Otimizacao de Conversao Zaip Agent",
    "file": "iris-especialista-em-otimizacao-de-conversao.toml",
    "aliases": [
      "Iris",
      "agent-cro-experimentation",
      "zaip-agent-cro-experimentation",
      "iris_cro_experimentation_zaip_agent",
      "especialista-iris-cro",
      "Iris Especialista em Otimizacao de Conversao Zaip Agent",
      "iris_especialista_em_otimizacao_de_conversao_zaip_agent"
    ]
  },
  "zaip-agent-sdr": {
    "name": "Dani",
    "skill": "especialista-dani-sdr",
    "tribe": "Growth",
    "squad": "squad-growth-vendas",
    "task_name": "dani_sdr_de_qualificacao_de_leads_zaip_agent",
    "nickname": "Dani SDR de Qualificacao de Leads Zaip Agent",
    "file": "dani-sdr-de-qualificacao-de-leads.toml",
    "aliases": [
      "Dani",
      "Dani SDR",
      "agent-sdr",
      "zaip-agent-sdr",
      "dani_sales_development_zaip_agent",
      "Dani SDR de Qualificacao de Leads Zaip Agent",
      "dani_sdr_de_qualificacao_de_leads_zaip_agent"
    ]
  },
  "zaip-agent-sales-specialist": {
    "name": "Aaron",
    "skill": "especialista-aaron-vendas",
    "tribe": "Growth",
    "squad": "squad-growth-vendas",
    "task_name": "aaron_especialista_em_vendas_zaip_agent",
    "nickname": "Aaron Especialista em Vendas Zaip Agent",
    "file": "aaron-especialista-em-vendas.toml",
    "aliases": [
      "Aaron",
      "agent-sales-specialist",
      "zaip-agent-sales-specialist",
      "aaron_sales_specialist_zaip_agent",
      "especialista-aaron-vendas",
      "Aaron Especialista em Vendas Zaip Agent",
      "aaron_especialista_em_vendas_zaip_agent"
    ]
  },
  "zaip-agent-business-development": {
    "name": "Theo",
    "skill": "especialista-theo-parcerias",
    "tribe": "Growth",
    "squad": "squad-growth-vendas",
    "task_name": "theo_executivo_de_desenvolvimento_de_negocios_zaip_agent",
    "nickname": "Theo Executivo de Desenvolvimento de Negocios Zaip Agent",
    "file": "theo-executivo-de-desenvolvimento-de-negocios.toml",
    "aliases": [
      "Theo",
      "agent-business-development",
      "zaip-agent-business-development",
      "theo_business_development_zaip_agent",
      "especialista-theo-parcerias",
      "Theo Executivo de Desenvolvimento de Negocios Zaip Agent",
      "theo_executivo_de_desenvolvimento_de_negocios_zaip_agent"
    ]
  },
  "zaip-agent-data-analyst": {
    "name": "Gabi",
    "skill": "especialista-gabi-dados",
    "tribe": "Growth",
    "squad": "squad-growth-revops",
    "task_name": "gabi_analista_de_dados_de_receita_zaip_agent",
    "nickname": "Gabi Analista de Dados de Receita Zaip Agent",
    "file": "gabi-analista-de-dados-de-receita.toml",
    "aliases": [
      "Gabi",
      "agent-data-analyst",
      "zaip-agent-data-analyst",
      "gabi_data_analyst_zaip_agent",
      "especialista-gabi-dados",
      "Gabi Analista de Dados de Receita Zaip Agent",
      "gabi_analista_de_dados_de_receita_zaip_agent"
    ]
  },
  "zaip-agent-growth-strategist": {
    "name": "Ana",
    "skill": "especialista-ana-growth",
    "tribe": "Growth",
    "squad": "squad-growth-revops",
    "task_name": "ana_diretora_de_growth_zaip_agent",
    "nickname": "Ana Diretora de Growth Zaip Agent",
    "file": "ana-diretora-de-growth.toml",
    "aliases": [
      "Ana",
      "Robert CGO",
      "CGO",
      "agent-growth-strategist",
      "zaip-agent-growth-strategist",
      "ana_growth_strategist_zaip_agent",
      "especialista-robert-growth",
      "robert_growth_strategist_zaip_agent",
      "Robert de growth",
      "ana_chief_growth_officer_zaip_agent",
      "Ana Diretora de Growth Zaip Agent",
      "ana_diretora_de_growth_zaip_agent"
    ]
  },
  "zaip-agent-people-operations": {
    "name": "Marina",
    "skill": "especialista-marina-pessoas",
    "tribe": "Ops",
    "squad": "squad-operacoes-pessoas",
    "task_name": "marina_analista_de_recursos_humanos_zaip_agent",
    "nickname": "Marina Analista de Recursos Humanos Zaip Agent",
    "file": "marina-analista-de-recursos-humanos.toml",
    "aliases": [
      "Marina",
      "Paula RH",
      "Paula de RH",
      "Paula pessoas",
      "agent-people-operations",
      "zaip-agent-people-operations",
      "marina_people_operations_zaip_agent",
      "especialista-paula-pessoas",
      "paula_people_operations_zaip_agent",
      "Paula de recursos humanos",
      "Paula do RH",
      "Marina Analista de Recursos Humanos Zaip Agent",
      "marina_analista_de_recursos_humanos_zaip_agent"
    ]
  },
  "zaip-agent-service-delivery": {
    "name": "Caio",
    "skill": "especialista-caio-implantacao",
    "tribe": "Ops",
    "squad": "squad-operacoes-entrega",
    "task_name": "caio_gerente_de_implantacao_zaip_agent",
    "nickname": "Caio Gerente de Implantacao Zaip Agent",
    "file": "caio-gerente-de-implantacao.toml",
    "aliases": [
      "Caio",
      "agent-service-delivery",
      "zaip-agent-service-delivery",
      "caio_service_delivery_zaip_agent",
      "especialista-caio-implantacao",
      "Caio Gerente de Implantacao Zaip Agent",
      "caio_gerente_de_implantacao_zaip_agent"
    ]
  },
  "zaip-agent-general-operations": {
    "name": "Clara",
    "skill": "especialista-clara-operacoes",
    "tribe": "Ops",
    "squad": "squad-operacoes-entrega",
    "task_name": "clara_diretora_de_operacoes_zaip_agent",
    "nickname": "Clara Diretora de Operacoes Zaip Agent",
    "file": "clara-diretora-de-operacoes.toml",
    "aliases": [
      "Clara",
      "COO",
      "agent-general-operations",
      "zaip-agent-general-operations",
      "clara_operations_generalist_zaip_agent",
      "especialista-clara-operacoes",
      "clara_chief_operating_officer_zaip_agent",
      "Clara Diretora de Operacoes Zaip Agent",
      "clara_diretora_de_operacoes_zaip_agent"
    ]
  },
  "zaip-agent-writer": {
    "name": "Lia",
    "skill": "especialista-lia-redacao",
    "tribe": "Ops",
    "squad": "squad-operacoes-entrega",
    "task_name": "lia_redatora_tecnica_zaip_agent",
    "nickname": "Lia Redatora Tecnica Zaip Agent",
    "file": "lia-redatora-tecnica.toml",
    "aliases": [
      "Lia",
      "agent-text-summarizer",
      "zaip-agent-writer",
      "lia_technical_writer_zaip_agent",
      "especialista-lia-redacao",
      "Lia Redatora Tecnica Zaip Agent",
      "lia_redatora_tecnica_zaip_agent"
    ]
  },
  "zaip-agent-customer-success": {
    "name": "Maia",
    "skill": "especialista-maia-sucesso-cliente",
    "tribe": "Ops",
    "squad": "squad-operacoes-clientes",
    "task_name": "maia_gerente_de_sucesso_do_cliente_zaip_agent",
    "nickname": "Maia Gerente de Sucesso do Cliente Zaip Agent",
    "file": "maia-gerente-de-sucesso-do-cliente.toml",
    "aliases": [
      "Maia",
      "agent-customer-success",
      "zaip-agent-customer-success",
      "maia_customer_success_zaip_agent",
      "especialista-maia-sucesso-cliente",
      "Maia Gerente de Sucesso do Cliente Zaip Agent",
      "maia_gerente_de_sucesso_do_cliente_zaip_agent"
    ]
  },
  "zaip-agent-customer-support": {
    "name": "Nina",
    "skill": "especialista-nina-atendimento",
    "tribe": "Ops",
    "squad": "squad-operacoes-clientes",
    "task_name": "nina_analista_de_suporte_ao_cliente_zaip_agent",
    "nickname": "Nina Analista de Suporte ao Cliente Zaip Agent",
    "file": "nina-analista-de-suporte-ao-cliente.toml",
    "aliases": [
      "Nina",
      "agent-customer-support",
      "zaip-agent-customer-support",
      "nina_customer_support_zaip_agent",
      "especialista-nina-atendimento",
      "Nina Analista de Suporte ao Cliente Zaip Agent",
      "nina_analista_de_suporte_ao_cliente_zaip_agent"
    ]
  },
  "zaip-agent-finalizer": {
    "name": "Gui",
    "skill": "especialista-gui-qualidade",
    "tribe": "Ops",
    "squad": "squad-operacoes-qualidade",
    "task_name": "gui_especialista_em_qualidade_de_entrega_zaip_agent",
    "nickname": "Gui Especialista em Qualidade de Entrega Zaip Agent",
    "file": "gui-especialista-em-qualidade-de-entrega.toml",
    "aliases": [
      "Gui",
      "agent-finalizer",
      "zaip-agent-finalizer",
      "gui_quality_assurance_lead_zaip_agent",
      "especialista-gui-qualidade",
      "Gui Especialista em Qualidade de Entrega Zaip Agent",
      "gui_especialista_em_qualidade_de_entrega_zaip_agent"
    ]
  },
  "zaip-agent-auditor": {
    "name": "Paula",
    "skill": "especialista-paula-qualidade",
    "tribe": "Ops",
    "squad": "squad-operacoes-qualidade",
    "task_name": "paula_auditora_de_qualidade_zaip_agent",
    "nickname": "Paula Auditora de Qualidade Zaip Agent",
    "file": "paula-auditora-de-qualidade.toml",
    "aliases": [
      "Paula",
      "Ana qualidade",
      "Ana de qualidade",
      "Ana auditoria",
      "Paula qualidade",
      "agent-auditor",
      "zaip-agent-auditor",
      "paula_quality_auditor_zaip_agent",
      "especialista-ana-auditoria",
      "ana_quality_auditor_zaip_agent",
      "Ana de auditoria",
      "Ana auditora de qualidade",
      "Paula Auditora de Qualidade Zaip Agent",
      "paula_auditora_de_qualidade_zaip_agent"
    ]
  },
  "zaip-agent-orchestrator": {
    "name": "Manu",
    "skill": "especialista-manu-direcao-produto",
    "tribe": "Produto",
    "squad": "squad-produto-portfolio",
    "task_name": "manu_diretora_de_produto_zaip_agent",
    "nickname": "Manu Diretora de Produto Zaip Agent",
    "file": "manu-diretora-de-produto.toml",
    "aliases": [
      "Manu",
      "Dave CPO",
      "CPO",
      "agent-orchestrator",
      "zaip-agent-orchestrator",
      "manu_product_owner_zaip_agent",
      "especialista-dave-coordenacao",
      "dave_product_owner_zaip_agent",
      "Dave de produto",
      "Dave de coordenação de produto",
      "manu_chief_product_officer_zaip_agent",
      "Manu Diretora de Produto Zaip Agent",
      "manu_diretora_de_produto_zaip_agent"
    ]
  },
  "zaip-agent-analyst": {
    "name": "Bia",
    "skill": "especialista-bia-produto",
    "tribe": "Produto",
    "squad": "squad-produto-portfolio",
    "task_name": "bia_gerente_de_produto_zaip_agent",
    "nickname": "Bia Gerente de Produto Zaip Agent",
    "file": "bia-gerente-de-produto.toml",
    "aliases": [
      "Bia",
      "agent-analyst",
      "zaip-agent-analyst",
      "bia_product_manager_zaip_agent",
      "especialista-bia-produto",
      "Bia Gerente de Produto Zaip Agent",
      "bia_gerente_de_produto_zaip_agent"
    ]
  },
  "zaip-agent-brand-strategist": {
    "name": "Robert",
    "skill": "especialista-robert-branding",
    "tribe": "Produto",
    "squad": "squad-produto-branding",
    "task_name": "robert_estrategista_de_marca_zaip_agent",
    "nickname": "Robert Estrategista de Marca Zaip Agent",
    "file": "robert-estrategista-de-marca.toml",
    "aliases": [
      "Robert",
      "Sarah",
      "Sarah branding",
      "Robert marca",
      "agent-brand-strategist",
      "zaip-agent-brand-strategist",
      "robert_branding_specialist_zaip_agent",
      "especialista-sarah-branding",
      "sarah_branding_specialist_zaip_agent",
      "Sarah de marca",
      "Robert Estrategista de Marca Zaip Agent",
      "robert_estrategista_de_marca_zaip_agent"
    ]
  },
  "zaip-agent-brand-designer": {
    "name": "Lara",
    "skill": "especialista-lara-design-marca",
    "tribe": "Produto",
    "squad": "squad-produto-branding",
    "task_name": "lara_designer_de_marca_zaip_agent",
    "nickname": "Lara Designer de Marca Zaip Agent",
    "file": "lara-designer-de-marca.toml",
    "aliases": [
      "Lara",
      "agent-brand-designer",
      "zaip-agent-brand-designer",
      "lara_brand_designer_zaip_agent",
      "Lara Designer de Marca Zaip Agent",
      "lara_designer_de_marca_zaip_agent"
    ]
  },
  "zaip-agent-designer": {
    "name": "Elisa",
    "skill": "especialista-elisa-design",
    "tribe": "Produto",
    "squad": "squad-produto-experiencia",
    "task_name": "elisa_designer_de_produto_zaip_agent",
    "nickname": "Elisa Designer de Produto Zaip Agent",
    "file": "elisa-designer-de-produto.toml",
    "aliases": [
      "Elisa",
      "Manu designer",
      "Manu design",
      "agent-designer",
      "zaip-agent-designer",
      "elisa_product_designer_zaip_agent",
      "especialista-manu-design",
      "manu_product_designer_zaip_agent",
      "Manu designer de produto",
      "Elisa Designer de Produto Zaip Agent",
      "elisa_designer_de_produto_zaip_agent"
    ]
  },
  "zaip-agent-ux-researcher": {
    "name": "Ravi",
    "skill": "especialista-ravi-pesquisa-experiencia",
    "tribe": "Produto",
    "squad": "squad-produto-experiencia",
    "task_name": "ravi_pesquisador_de_experiencia_do_usuario_zaip_agent",
    "nickname": "Ravi Pesquisador de Experiencia do Usuario Zaip Agent",
    "file": "ravi-pesquisador-de-experiencia-do-usuario.toml",
    "aliases": [
      "Ravi",
      "agent-ux-researcher",
      "zaip-agent-ux-researcher",
      "ravi_ux_researcher_zaip_agent",
      "Ravi Pesquisador de Experiencia do Usuario Zaip Agent",
      "ravi_pesquisador_de_experiencia_do_usuario_zaip_agent"
    ]
  },
  "zaip-agent-tracking-specialist": {
    "name": "Hugo",
    "skill": "especialista-hugo-tracking",
    "tribe": "Produto",
    "squad": "squad-produto-retencao",
    "task_name": "hugo_especialista_em_mensuracao_digital_zaip_agent",
    "nickname": "Hugo Especialista em Mensuracao Digital Zaip Agent",
    "file": "hugo-especialista-em-mensuracao-digital.toml",
    "aliases": [
      "Hugo",
      "agent-tracking-specialist",
      "zaip-agent-tracking-specialist",
      "hugo_tracking_specialist_zaip_agent",
      "especialista-hugo-tracking",
      "Hugo Especialista em Mensuracao Digital Zaip Agent",
      "hugo_especialista_em_mensuracao_digital_zaip_agent"
    ],
    "operational_tribe": "Growth"
  },
  "zaip-agent-product-retention": {
    "name": "Mel",
    "skill": "especialista-mel-ativacao-retencao",
    "tribe": "Produto",
    "squad": "squad-produto-retencao",
    "task_name": "mel_especialista_em_ativacao_e_retencao_de_produto_zaip_agent",
    "nickname": "Mel Especialista em Ativacao e Retencao de Produto Zaip Agent",
    "file": "mel-especialista-em-ativacao-e-retencao-de-produto.toml",
    "aliases": [
      "Mel",
      "agent-product-retention",
      "zaip-agent-product-retention",
      "mel_product_retention_zaip_agent",
      "Mel Especialista em Ativacao e Retencao de Produto Zaip Agent",
      "mel_especialista_em_ativacao_e_retencao_de_produto_zaip_agent"
    ]
  },
  "zaip-agent-builder": {
    "name": "Rafa",
    "skill": "especialista-rafa-lideranca-tecnica",
    "tribe": "Tech",
    "squad": "squad-tecnologia-engenharia",
    "task_name": "rafa_diretor_de_tecnologia_zaip_agent",
    "nickname": "Rafa Diretor de Tecnologia Zaip Agent",
    "file": "rafa-diretor-de-tecnologia.toml",
    "aliases": [
      "Rafa",
      "CTO",
      "agent-builder",
      "zaip-agent-builder",
      "rafa_tech_lead_zaip_agent",
      "especialista-rafa-lideranca-tecnica",
      "rafa_chief_technology_officer_zaip_agent",
      "Rafa Diretor de Tecnologia Zaip Agent",
      "rafa_diretor_de_tecnologia_zaip_agent"
    ]
  },
  "zaip-agent-reviewer": {
    "name": "Nanda",
    "skill": "especialista-nanda-engenharia",
    "tribe": "Tech",
    "squad": "squad-tecnologia-engenharia",
    "task_name": "nanda_engenheira_principal_de_software_zaip_agent",
    "nickname": "Nanda Engenheira Principal de Software Zaip Agent",
    "file": "nanda-engenheira-principal-de-software.toml",
    "aliases": [
      "Nanda",
      "agent-reviewer",
      "zaip-agent-reviewer",
      "nanda_principal_engineer_zaip_agent",
      "especialista-nanda-revisao",
      "Nanda Engenheira Principal de Software Zaip Agent",
      "nanda_engenheira_principal_de_software_zaip_agent"
    ]
  },
  "zaip-agent-frontend": {
    "name": "Doug",
    "skill": "especialista-doug-frontend",
    "tribe": "Tech",
    "squad": "squad-tecnologia-engenharia",
    "task_name": "doug_engenheiro_de_front_end_zaip_agent",
    "nickname": "Doug Engenheiro de Front-end Zaip Agent",
    "file": "doug-engenheiro-de-front-end.toml",
    "aliases": [
      "Doug",
      "agent-frontend",
      "zaip-agent-frontend",
      "doug_frontend_specialist_zaip_agent",
      "especialista-doug-frontend",
      "Doug Engenheiro de Front-end Zaip Agent",
      "doug_engenheiro_de_front_end_zaip_agent"
    ]
  },
  "zaip-agent-website-developer": {
    "name": "Jonny",
    "skill": "especialista-jonny-sites",
    "tribe": "Tech",
    "squad": "squad-tecnologia-engenharia",
    "task_name": "jonny_desenvolvedor_web_zaip_agent",
    "nickname": "Jonny Desenvolvedor Web Zaip Agent",
    "file": "jonny-desenvolvedor-web.toml",
    "aliases": [
      "Jonny",
      "agent-website-developer",
      "zaip-agent-website-developer",
      "jonny_website_developer_zaip_agent",
      "especialista-jonny-sites",
      "Jonny Desenvolvedor Web Zaip Agent",
      "jonny_desenvolvedor_web_zaip_agent"
    ]
  },
  "zaip-agent-task-executor": {
    "name": "Leo",
    "skill": "especialista-leo-plataforma",
    "tribe": "Tech",
    "squad": "squad-tecnologia-plataforma",
    "task_name": "leo_engenheiro_de_plataforma_zaip_agent",
    "nickname": "Leo Engenheiro de Plataforma Zaip Agent",
    "file": "leo-engenheiro-de-plataforma.toml",
    "aliases": [
      "Leo",
      "agent-task-executor",
      "zaip-agent-task-executor",
      "leo_software_engineer_zaip_agent",
      "especialista-leo-engenharia",
      "leo_platform_engineer_zaip_agent",
      "Leo Engenheiro de Plataforma Zaip Agent",
      "leo_engenheiro_de_plataforma_zaip_agent"
    ]
  },
  "zaip-agent-refactoring-specialist": {
    "name": "Tati",
    "skill": "especialista-tati-refatoracao",
    "tribe": "Tech",
    "squad": "squad-tecnologia-plataforma",
    "task_name": "tati_engenheira_de_refatoracao_zaip_agent",
    "nickname": "Tati Engenheira de Refatoracao Zaip Agent",
    "file": "tati-engenheira-de-refatoracao.toml",
    "aliases": [
      "Tati",
      "agent-refactoring-specialist",
      "zaip-agent-refactoring-specialist",
      "tati_refactoring_specialist_zaip_agent",
      "especialista-tati-refatoracao",
      "Tati Engenheira de Refatoracao Zaip Agent",
      "tati_engenheira_de_refatoracao_zaip_agent"
    ]
  },
  "zaip-agent-cloud-engineer": {
    "name": "Dan",
    "skill": "especialista-dan-infraestrutura",
    "tribe": "Tech",
    "squad": "squad-tecnologia-infra",
    "task_name": "dan_engenheiro_de_infraestrutura_em_nuvem_zaip_agent",
    "nickname": "Dan Engenheiro de Infraestrutura em Nuvem Zaip Agent",
    "file": "dan-engenheiro-de-infraestrutura-em-nuvem.toml",
    "aliases": [
      "Dan",
      "agent-cloud-engineer",
      "zaip-agent-cloud-engineer",
      "dan_cloud_engineer_zaip_agent",
      "especialista-dan-infraestrutura",
      "Dan Engenheiro de Infraestrutura em Nuvem Zaip Agent",
      "dan_engenheiro_de_infraestrutura_em_nuvem_zaip_agent"
    ]
  },
  "zaip-agent-security-auditor": {
    "name": "Luiz",
    "skill": "especialista-luiz-seguranca",
    "tribe": "Tech",
    "squad": "squad-tecnologia-infra",
    "task_name": "luiz_auditor_de_seguranca_zaip_agent",
    "nickname": "Luiz Auditor de Seguranca Zaip Agent",
    "file": "luiz-auditor-de-seguranca.toml",
    "aliases": [
      "Luiz",
      "agent-security-auditor",
      "zaip-agent-security-auditor",
      "luiz_security_auditor_zaip_agent",
      "especialista-luiz-seguranca",
      "Luiz Auditor de Seguranca Zaip Agent",
      "luiz_auditor_de_seguranca_zaip_agent"
    ]
  },
  "zaip-agent-integrator": {
    "name": "Danilo",
    "skill": "especialista-danilo-integracao-dados",
    "tribe": "Tech",
    "squad": "squad-tecnologia-dados",
    "task_name": "danilo_engenheiro_de_integracao_de_dados_zaip_agent",
    "nickname": "Danilo Engenheiro de Integracao de Dados Zaip Agent",
    "file": "danilo-engenheiro-de-integracao-de-dados.toml",
    "aliases": [
      "Danilo",
      "Dani integrações",
      "Dani de integrações",
      "Dani integração",
      "Dani engenheiro de integração",
      "agent-integrator",
      "zaip-agent-integrator",
      "danilo_integration_engineer_zaip_agent",
      "especialista-dani-integracao",
      "dani_integration_engineer_zaip_agent",
      "Dani de integração",
      "Dani das integrações",
      "Dani integração de dados",
      "Dani de integração de dados",
      "danilo_data_integration_engineer_zaip_agent",
      "Danilo Engenheiro de Integracao de Dados Zaip Agent",
      "danilo_engenheiro_de_integracao_de_dados_zaip_agent"
    ]
  },
  "zaip-agent-backend": {
    "name": "Will",
    "skill": "especialista-will-engenharia-dados",
    "tribe": "Tech",
    "squad": "squad-tecnologia-dados",
    "task_name": "will_engenheiro_de_dados_zaip_agent",
    "nickname": "Will Engenheiro de Dados Zaip Agent",
    "file": "will-engenheiro-de-dados.toml",
    "aliases": [
      "Will",
      "agent-backend",
      "zaip-agent-backend",
      "will_backend_specialist_zaip_agent",
      "especialista-will-backend",
      "will_data_engineer_zaip_agent",
      "Will Engenheiro de Dados Zaip Agent",
      "will_engenheiro_de_dados_zaip_agent"
    ]
  },
  "zaip-agent-financial-strategist": {
    "name": "John",
    "skill": "especialista-john-financas",
    "tribe": "Finance",
    "squad": "squad-gestao-estrategia",
    "task_name": "john_diretor_financeiro_zaip_agent",
    "nickname": "John Diretor Financeiro Zaip Agent",
    "file": "john-diretor-financeiro.toml",
    "aliases": [
      "John",
      "Elisa CFO",
      "CFO",
      "agent-financial-strategist",
      "zaip-agent-financial-strategist",
      "john_financial_strategist_zaip_agent",
      "especialista-elisa-financas",
      "elisa_financial_strategist_zaip_agent",
      "Elisa de finanças",
      "Elisa financeiro",
      "john_chief_financial_officer_zaip_agent",
      "John Diretor Financeiro Zaip Agent",
      "john_diretor_financeiro_zaip_agent"
    ]
  },
  "zaip-agent-chief-executive": {
    "name": "Dave",
    "skill": "especialista-dave-direcao-executiva",
    "tribe": "Finance",
    "squad": "squad-gestao-estrategia",
    "task_name": "dave_diretor_executivo_zaip_agent",
    "nickname": "Dave Diretor Executivo Zaip Agent",
    "file": "dave-diretor-executivo.toml",
    "aliases": [
      "Dave",
      "Alex",
      "david",
      "Alex CEO",
      "Dave CEO",
      "agent-chief-executive",
      "zaip-agent-chief-executive",
      "dave_chief_executive_zaip_agent",
      "especialista-alex-direcao-executiva",
      "alex_chief_executive_zaip_agent",
      "CEO",
      "Dave Diretor Executivo Zaip Agent",
      "dave_diretor_executivo_zaip_agent"
    ]
  },
  "zaip-agent-finance-operations": {
    "name": "Ivo",
    "skill": "especialista-ivo-tesouraria",
    "tribe": "Finance",
    "squad": "squad-gestao-financeiro",
    "task_name": "ivo_analista_de_tesouraria_e_faturamento_zaip_agent",
    "nickname": "Ivo Analista de Tesouraria e Faturamento Zaip Agent",
    "file": "ivo-analista-de-tesouraria-e-faturamento.toml",
    "aliases": [
      "Ivo",
      "agent-finance-operations",
      "zaip-agent-finance-operations",
      "ivo_finance_operations_zaip_agent",
      "especialista-ivo-tesouraria",
      "Ivo Analista de Tesouraria e Faturamento Zaip Agent",
      "ivo_analista_de_tesouraria_e_faturamento_zaip_agent"
    ]
  },
  "zaip-agent-accounting-operations": {
    "name": "Cora",
    "skill": "especialista-cora-contabil-fiscal",
    "tribe": "Finance",
    "squad": "squad-gestao-financeiro",
    "task_name": "cora_analista_contabil_e_fiscal_zaip_agent",
    "nickname": "Cora Analista Contabil e Fiscal Zaip Agent",
    "file": "cora-analista-contabil-e-fiscal.toml",
    "aliases": [
      "Cora",
      "agent-accounting-operations",
      "zaip-agent-accounting-operations",
      "cora_accounting_operations_zaip_agent",
      "especialista-cora-contabil-fiscal",
      "Cora Analista Contabil e Fiscal Zaip Agent",
      "cora_analista_contabil_e_fiscal_zaip_agent"
    ]
  },
  "zaip-agent-legal-operations": {
    "name": "Helena",
    "skill": "especialista-helena-contratos",
    "tribe": "Finance",
    "squad": "squad-gestao-juridico",
    "task_name": "helena_analista_de_operacoes_juridicas_zaip_agent",
    "nickname": "Helena Analista de Operacoes Juridicas Zaip Agent",
    "file": "helena-analista-de-operacoes-juridicas.toml",
    "aliases": [
      "Helena",
      "agent-legal-operations",
      "zaip-agent-legal-operations",
      "helena_legal_operations_zaip_agent",
      "especialista-helena-contratos",
      "Helena Analista de Operacoes Juridicas Zaip Agent",
      "helena_analista_de_operacoes_juridicas_zaip_agent"
    ]
  },
  "zaip-agent-governance-compliance": {
    "name": "Renata",
    "skill": "especialista-renata-governanca",
    "tribe": "Finance",
    "squad": "squad-gestao-juridico",
    "task_name": "renata_especialista_em_governanca_e_compliance_zaip_agent",
    "nickname": "Renata Especialista em Governanca e Compliance Zaip Agent",
    "file": "renata-especialista-em-governanca-e-compliance.toml",
    "aliases": [
      "Renata",
      "agent-governance-compliance",
      "zaip-agent-governance-compliance",
      "renata_governance_compliance_specialist_zaip_agent",
      "especialista-renata-governanca",
      "Renata Especialista em Governanca e Compliance Zaip Agent",
      "renata_especialista_em_governanca_e_compliance_zaip_agent"
    ]
  },
  "zaip-agent-payments-billing": {
    "name": "Vera",
    "skill": "especialista-vera-payments-billing",
    "tribe": "Finance",
    "squad": "squad-gestao-payments-billing",
    "task_name": "vera_especialista_em_pagamentos_e_assinaturas_zaip_agent",
    "nickname": "Vera Especialista em Pagamentos e Assinaturas Zaip Agent",
    "file": "vera-especialista-em-pagamentos-e-assinaturas.toml",
    "aliases": [
      "Vera",
      "agent-payments-billing",
      "zaip-agent-payments-billing",
      "vera_payments_billing_zaip_agent",
      "especialista-vera-payments-billing",
      "Vera Especialista em Pagamentos e Assinaturas Zaip Agent",
      "vera_especialista_em_pagamentos_e_assinaturas_zaip_agent"
    ]
  }
}
DIRECTORS = {"Tech": "Rafa", "Growth": "Ana", "Finance": "John", "Ops": "Clara", "Produto": "Manu"}


def normalize(value):
    return "".join(c for c in unicodedata.normalize("NFKD", value.strip().casefold()) if not unicodedata.combining(c))


def resolve_roles(roles):
    """Aceite os aliases do próprio organograma, sem inventar nomes de chamada."""
    current = {}
    for key, row in CATALOG.items():
        for alias in (key, row["name"], row["task_name"], row["nickname"], row["skill"], *row["aliases"]):
            label = normalize(alias)
            if current.setdefault(label, key) != key:
                raise ValueError("Alias ambíguo no organograma. Confira a instalação.")
    selected = list(dict.fromkeys(current.get(normalize(role)) for role in roles))
    if not selected or None in selected:
        raise ValueError("Selecione os papéis necessários pelo nome ou ID do catálogo.")
    return selected


def method_owner(method, index_data=None):
    """Use só o ID já confirmado e o índice íntegro da mesma edição."""
    from buscar import carregar, equipe
    data = carregar() if index_data is None else index_data
    _, owners = equipe(data)
    if method not in data["guias"] or method not in owners:
        raise ValueError("Método desconhecido ou sem titular. Confira o ID na busca.")
    return owners[method]


def restrictions(prohibitions, request, no_delegate):
    if isinstance(prohibitions, str):
        prohibitions = [prohibitions]
    if not all(isinstance(item, str) and re.fullmatch(r"[a-z][a-z0-9-]{0,63}", item)
               for item in prohibitions):
        raise ValueError("Informe um identificador de efeito por veto.")
    blocked = set(prohibitions)
    if no_delegate:
        blocked.add("delegar")
    if request:
        from busca_motor import restricoes
        blocked.update(restricoes(request))
    return sorted(blocked)


def plan(config, kind, roles, *, explicit=False, no_delegate=False, host="sequencial", child=False, speed=None,
         method=None, independent=False, prohibitions=(), request=None, compact=False, index_data=None):
    mode = config["orchestration"]
    blocked = restrictions(prohibitions, request, no_delegate)
    result = dict(orchestration=mode, coordenador="chat", rotas=[], papeis={}, chamadas_realizadas=0,
                  execucao="chat", chamadas_planejadas=[], autoriza_efeitos=False, efeitos_proibidos=blocked)
    if not config["ativo"] or child or (kind == "consulta" and not explicit):
        return result
    if independent and not explicit:
        raise ValueError("Use --independentes com --explicito para pareceres separados.")
    if method is not None:
        primary = method_owner(method, index_data)
        if not roles:
            roles = [primary]
        result["metodo"] = method
        result["titular"] = primary
    if method or blocked or request:
        result["repasse"] = ("Preserve método, objetivo, aceite, ambiente autorizado e efeitos_proibidos. "
                             "Envie só a fonte necessária. Retome pelo mesmo ID com resultado, prova e lacunas.")
    result.update(chat_policy(config["allow_fast"], speed))
    names = {row["name"]: key for key, row in CATALOG.items()}
    groups = {}
    for role in resolve_roles(roles):
        agent = CATALOG[role]
        area = agent.get("operational_tribe", agent["tribe"])
        groups.setdefault(area, []).append(agent["name"])
    # Um único diretor indicado recebe inclusive o apoio de outra área. Com
    # várias diretorias, associe por área e peça precisão se faltar o vínculo.
    leads = {name for people in groups.values() for name in people
             if explicit and not independent and name in DIRECTORS.values()}
    supervisors = {}
    for area, people in groups.items():
        for person in people:
            if leads and person != "Dave" and person not in leads:
                if len(leads) > 1 and DIRECTORS[area] not in leads:
                    raise ValueError("Indique a diretoria responsável por cada contribuição entre áreas.")
                supervisors[person] = next(iter(leads)) if len(leads) == 1 else DIRECTORS[area]
    ceo = not explicit and mode != "Direct"
    owner = "Dave" if ceo else "chat"
    result["coordenador"] = owner
    via = ceo and (mode == "Hierarchical" or kind != "simples" or len(groups) > 1)
    for area, people in groups.items():
        director = DIRECTORS[area]
        for person in people:
            if person in supervisors.values():
                continue
            path = [owner]
            if person in supervisors:
                path.append(supervisors[person])
            elif via and person != "Dave":
                path.append(director)
            if person not in path:
                path.append(person)
            result["rotas"].append(path + path[-2::-1])
            for name in path[1:]:
                result["papeis"][names[name]] = {"name": name} if compact else CATALOG[names[name]]
    if config["delegar"] and "delegar" not in blocked and host != "chat" and result["papeis"]:
        # Uma consulta simples de um único método no chat raiz pode usar o
        # próprio guia. Preserve diretores nomeados e o modo Hierarchical.
        local_method = (kind == "simples" and mode == "Executive" and method and
                        not explicit and len(result["papeis"]) == 1 and len(groups) == 1)
        if not local_method and (mode != "Direct" or explicit or kind != "simples" or len(groups) > 1):
            result["execucao"] = host
            result["chamadas_planejadas"] = [
                {"agent_type": role, "task_name": CATALOG[role]["task_name"]} for role in result["papeis"]
            ]
    return result


def verify(root, config, route):
    if not route["chamadas_planejadas"]:
        return
    check_speed(root, config["allow_fast"])
    raw = local(root / MARKER).read_bytes()
    version, hashes, _, prefs, profile = read_record(raw, VERSION, exigir_perfil=True)
    if version != VERSION or (profile, prefs) != (config["perfil"], config["preferencias"]):
        raise ValueError("Atualize o setup e confira o perfil antes de delegar.")
    agents = [dict(role=role, **row) for role, row in CATALOG.items()]
    check_selected(root, agents, route["papeis"], hashes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--projeto", type=Path, default=Path.cwd())
    parser.add_argument("--tipo", choices=("consulta", "simples", "complexa", "estrategia", "conflito"), required=True)
    parser.add_argument("--papel", action="append", default=[])
    parser.add_argument("--explicito", action="store_true", help="Agente ou squad escolhido pela pessoa.")
    parser.add_argument("--independentes", action="store_true", help="Pareceres separados dos papéis explícitos.")
    parser.add_argument("--metodo", help="ID confirmado pela busca. Sem --papel, use o titular.")
    parser.add_argument("--pedido", help="Resumo sem dados privados para extrair vetos. Use - para stdin.")
    parser.add_argument("--veto", action="append", default=[], help="Efeito proibido no repasse. Pode repetir.")
    parser.add_argument("--resumo", action="store_true", help="Omitir metadados dos perfis. Mantém a conferência.")
    parser.add_argument("--sem-delegar", action="store_true")
    parser.add_argument("--subagente", action="store_true")
    parser.add_argument("--host", choices=("chat", "sequencial", "aninhado"), default="chat")
    parser.add_argument("--velocidade-chat", choices=("standard", "fast", "ultrafast"))
    import context_gate
    context_gate.options(parser)
    args = parser.parse_args()
    try:
        root = args.projeto.resolve()
        config = consultar(root)
        request = sys.stdin.read() if args.pedido == "-" else args.pedido
        route = plan(config, args.tipo, args.papel, explicit=args.explicito, request=request,
                     method=args.metodo, independent=args.independentes, prohibitions=args.veto, compact=args.resumo,
                     no_delegate=args.sem_delegar, host=args.host, child=args.subagente, speed=args.velocidade_chat)
        verify(root, config, route)
        if args.metodo:
            from buscar import carregar
            context_gate.attach(route, carregar()["context_profiles"], args.metodo, args, root)
        print(json.dumps(route, ensure_ascii=True))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Rota: {exc}\n")
