"""Pontua recibos de observações conferidas no ambiente pelo operador ou agente."""
import argparse
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path


CRITERIOS = {
    "terraform": ["estado_remoto_protegido", "bloqueio_ativo", "plano_convergente"],
    "identidade": ["identidades_separadas", "acesso_indevido_recusado", "segredos_no_cofre"],
    "origem": ["dns_confere", "tls_valido", "origem_esperada"],
    "isolamento": ["redes_e_volumes_conferidos", "escopo_do_projeto_conferido"],
    "release": ["digest_esperado_no_destino", "pipeline_rastreavel"],
    "aplicacao": ["jornada_funcional", "servicos_do_inventario_verificados"],
    "disponibilidade": ["sonda_externa_recente", "alvos_esperados_online"],
    "metricas": ["host_recente", "servicos_identificados", "consulta_do_agente_validada"],
    "recuperacao": ["backup_integro", "restauracao_isolada_testada", "prazo_conferido"],
    "operacao": ["rollback_testado", "alerta_testado", "responsavel_identificado"],
}


def ler_recibo(arquivo, ambiente, revisao, agora, janela, perfil=None, camada=None):
    if not arquivo.is_file():
        raise ValueError("ausente")
    if arquivo.resolve() != arquivo.absolute():
        raise ValueError("recibo fora da pasta")
    registro = json.loads(arquivo.read_bytes())
    if registro["ambiente"] != ambiente or registro["revisao"] != revisao:
        raise ValueError("ambiente ou revisão divergente")
    if perfil and (registro.get("perfil") != perfil or registro.get("camada") != camada):
        raise ValueError("perfil ou camada divergente")
    instante = datetime.fromisoformat(registro["observado_em"].replace("Z", "+00:00"))
    if instante.tzinfo is None or not agora - janela <= instante <= agora:
        raise ValueError("observação fora da janela")
    if not isinstance(registro["fonte"], str) or not registro["fonte"].strip():
        raise ValueError("origem ausente")
    provas = arquivo.parent / "provas"
    nome = registro["arquivo_prova"]
    if not isinstance(nome, str) or Path(nome).name != nome:
        raise ValueError("nome da prova inválido")
    prova = provas / nome
    if prova.parent != provas or prova.resolve() != prova.absolute() or not prova.is_file():
        raise ValueError("prova local ausente ou fora do diretório de provas")
    digest = sha256()
    with prova.open("rb") as entrada:
        for bloco in iter(lambda: entrada.read(65536), b""):
            digest.update(bloco)
    if prova.stat().st_size == 0 or digest.hexdigest() != registro["sha256_prova"]:
        raise ValueError("prova vazia ou com hash divergente")
    return registro


def conferir(arquivo, sinais, ambiente, revisao, agora, janela, perfil=None, camada=None):
    try:
        registro = ler_recibo(arquivo, ambiente, revisao, agora, janela, perfil, camada)
        if not isinstance(registro["sinais"], dict):
            return "sinais inválidos"
        faltam = [nome for nome in sinais if registro["sinais"].get(nome) is not True]
        return "pendente: " + ", ".join(faltam) if faltam else "passou"
    except ValueError as erro:
        return str(erro)
    except (OSError, TypeError, AttributeError, KeyError):
        return "recibo inválido"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pasta", type=Path, nargs="?")
    p.add_argument("--listar", action="store_true")
    p.add_argument("--ambiente")
    p.add_argument("--revisao")
    p.add_argument("--horas", type=int, default=24)
    a = p.parse_args()
    if a.listar:
        print(json.dumps(CRITERIOS, indent=2))
        return 0
    if not (a.pasta and a.pasta.is_dir() and a.ambiente and a.revisao and 0 < a.horas <= 720):
        p.error("Informe pasta, ambiente, revisão e janela de 1 a 720 horas.")
    agora = datetime.now(timezone.utc)
    resultados = {nome: conferir(a.pasta / (nome + ".json"), sinais, a.ambiente, a.revisao,
                                  agora, timedelta(hours=a.horas)) for nome, sinais in CRITERIOS.items()}
    nota = 10 * sum(valor == "passou" for valor in resultados.values())
    print(json.dumps({"ambiente": a.ambiente, "revisao": a.revisao, "avaliado_em": agora.isoformat(),
                      "nota": nota, "instalacao_aprovada": nota == 100, "criterios": resultados}))
    return 0 if nota == 100 else 2


if __name__ == "__main__":
    raise SystemExit(main())
