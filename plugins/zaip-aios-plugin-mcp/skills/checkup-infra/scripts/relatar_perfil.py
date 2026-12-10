"""Pontua evidências de instalação e segurança para uma ou duas VPS."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import runpy

avaliador = runpy.run_path(str(Path(__file__).with_name("avaliar.py")))
CRITERIOS = avaliador["CRITERIOS"]
CENARIOS = {
    "single": ("restauracao_isolada",),
    "dual": ("restauracao_isolada", "perda_no_ativo", "particao", "escritor_unico",
             "retorno", "fila_sem_duplicacao"),
}
TOPOLOGIA = {
    "single": ("beta_desligado_no_boot", "janela_beta_testada", "limite_agregado_beta_conferido"),
    "dual": ("beta_e_producao_no_ativo", "reserva_sem_consumidores", "capacidade_dos_dois_nos_conferida"),
}
MEDIDAS = ("rpo_segundos", "rto_segundos", "limite_rpo_segundos", "limite_rto_segundos")
PERGUNTA = "Deseja que eu corrija as pendências listadas para chegar a 100/100 neste perfil?"


def inteiro(valor):
    return type(valor) is int and valor >= 0


def conferir_continuidade(dr, perfil):
    lacunas = [campo for campo in CENARIOS[perfil] if dr.get(campo) is not True]
    for metrica in ("rpo_segundos", "rto_segundos"):
        limite = "limite_" + metrica
        if not all(inteiro(dr.get(c)) for c in (metrica, limite)):
            lacunas.append(f"registrar {metrica} e {limite} inteiros e não negativos")
        elif dr[metrica] > dr[limite]:
            lacunas.append(f"{metrica} medido {dr[metrica]} s excede o objetivo de {dr[limite]} s")
    if perfil == "dual":
        ids = [dr.get(c) for c in ("no_primario", "no_reserva")]
        if (not all(isinstance(i, str) and i.strip() for i in ids)
                or ids[0].strip().casefold() == ids[1].strip().casefold()):
            lacunas.append("identificar dois nós distintos")
    return lacunas


def pontuar_seguranca(base, sec, dr_aprovado, perfil):
    # A disponibilidade é uma dimensão da segurança da infraestrutura.
    pesos = {"identidade": 2, "origem": 1, "isolamento": 2, "recuperacao": 1}
    pontos = {nome: peso if base[nome] == "passou" else 0 for nome, peso in pesos.items()}
    pontos.update(inventario=int(sec is not None),
                  sem_criticas=int(sec is not None and sec["criticas_abertas"] == 0),
                  sem_altas=int(sec is not None and sec["altas_abertas"] == 0),
                  contingencia_entre_hosts=int(perfil == "dual" and dr_aprovado))
    motivos = [f"{k}: {base[k]}" for k in pesos if not pontos[k]]
    if sec is None:
        motivos.append("Conferir inventário completo e contagens de achados críticos e altos em seguranca.json.")
    else:
        for campo in ("criticas_abertas", "altas_abertas"):
            if sec[campo]:
                motivos.append(f"Tratar {campo} ({sec[campo]}) e repetir a verificação.")
    if not pontos["contingencia_entre_hosts"]:
        motivos.append("Uma VPS concentra a operação em um host." if perfil == "single"
                       else "Comprovar a continuidade entre os dois hosts.")
    return {"nota": sum(pontos.values()), "maximo": 10, "pontos": pontos, "pendentes": motivos}


def relatar(folder, ambiente, revisao, horas, perfil, camada="implantacao", agora=None):
    agora = agora or datetime.now(timezone.utc)
    if agora.utcoffset() is None or not 1 <= horas <= 720:
        raise ValueError("Informe uma referência com fuso e janela de 1 a 720 horas.")
    agora = agora.astimezone(timezone.utc)
    contexto = (ambiente, revisao, agora, timedelta(hours=horas), perfil, camada)
    base = {}
    pendentes = []
    for nome, sinais in CRITERIOS.items():
        exigidos = [*sinais, *TOPOLOGIA[perfil]] if nome == "aplicacao" else sinais
        base[nome] = avaliador["conferir"](folder / f"{nome}.json", exigidos, *contexto)
        if base[nome] != "passou":
            pendentes.append(f"{nome}.json: {base[nome]}. Conferir e documentar " + ", ".join(exigidos) + ".")

    def ler(nome):
        try:
            return avaliador["ler_recibo"](folder / f"{nome}.json", *contexto)
        except (ValueError, OSError, KeyError, TypeError, AttributeError) as erro:
            pendentes.append(f"{nome}.json: recolher prova válida ({erro}).")
            return None

    sec = ler("seguranca")
    if sec is not None and (sec.get("inventario_completo") is not True
                            or not all(inteiro(sec.get(k)) for k in ("criticas_abertas", "altas_abertas"))):
        pendentes.append("seguranca.json: conferir inventário completo e contagens inteiras de achados.")
        sec = None
    seguranca = None
    if sec is not None:
        seguranca = {k: sec[k] for k in ("camada", "criticas_abertas", "altas_abertas", "fonte")}
        seguranca["achados_prioritarios_abertos"] = bool(sec["criticas_abertas"] or sec["altas_abertas"])

    dr = ler("continuidade")
    dr_aprovado = False
    continuidade = None
    if dr is not None:
        lacunas = conferir_continuidade(dr, perfil)
        dr_aprovado = not lacunas
        pendentes.extend(f"continuidade.json: comprovar {item}." for item in lacunas)
        continuidade = {k: dr[k] for k in ("camada", *MEDIDAS, "fonte") if k in dr}

    passaram = sum(valor == "passou" for valor in base.values())
    pontos = {nome: 8 if base[nome] == "passou" else 0 for nome in base}
    pontos.update(inventario_seguranca=10 if sec is not None else 0, continuidade=10 if dr_aprovado else 0)
    nota = sum(pontos.values())
    return {
        "perfil": perfil, "ambiente": ambiente, "revisao": revisao, "camada": camada,
        "avaliado_em": agora.isoformat(), "janela_horas": horas, "nota_perfil": nota, "pontos": pontos,
        "instalacao": {"ambiente": ambiente, "revisao": revisao, "avaliado_em": agora.isoformat(),
                       "nota": passaram * 10, "criterios": base, "instalacao_aprovada": passaram == 10},
        "seguranca": seguranca, "seguranca_geral": pontuar_seguranca(base, sec, dr_aprovado, perfil),
        "continuidade": continuidade, "pendentes": pendentes, "perfil_comprovado": nota == 100,
        "pergunta_correcao": PERGUNTA if nota < 100 else None,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pasta", type=Path)
    cli.add_argument("--perfil", required=True, choices=CENARIOS)
    cli.add_argument("--ambiente", required=True)
    cli.add_argument("--revisao", required=True)
    cli.add_argument("--horas", type=int, default=24)
    cli.add_argument("--camada", choices=["implantacao", "laboratorio"], default="implantacao")
    cli.add_argument("--em", type=datetime.fromisoformat, help="Instante ISO 8601 com fuso para reproduzir a avaliação.")
    cli.add_argument("--somente-seguranca", action="store_true")
    args = cli.parse_args()
    if not args.pasta.is_dir() or not args.ambiente.strip() or not args.revisao.strip():
        cli.error("Informe pasta, ambiente e revisão válidos.")
    try:
        resultado = relatar(args.pasta, args.ambiente, args.revisao, args.horas, args.perfil, args.camada, args.em)
    except ValueError as erro:
        cli.error(str(erro))
    aprovado = resultado["perfil_comprovado"]
    if args.somente_seguranca:
        geral = resultado["seguranca_geral"]
        resultado = {k: resultado[k] for k in ("ambiente", "revisao", "perfil", "camada", "avaliado_em", "janela_horas", "seguranca")}
        resultado.update(geral)
        aprovado = geral["nota"] == 10
    print(json.dumps(resultado, indent=2))
    raise SystemExit(0 if aprovado else 2)
