"""Gera o ZIP portátil privado de uma IA gestora, sem alterar seu perfil."""
import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import struct
from zipfile import BadZipFile, ZipFile, ZipInfo, ZIP_DEFLATED
import zlib

from fontes import arquivo, consultar, perfil


BASE = Path(__file__).resolve().parent.parent
SKILL = "skills/orientar-marca"


def versao(valor):
    if not re.fullmatch(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)", valor):
        raise ValueError("Use uma versão numérica como 1.0.0.")
    return tuple(map(int, valor.split(".")))


def avatar(caminho):
    """Aceita PNG RGB/RGBA de 8 bits e conserva apenas os pixels e a estrutura."""
    if caminho.stat().st_size > 20 * 1024 * 1024:
        raise ValueError("Avatar maior que 20 MiB.")
    entrada = io.BytesIO(caminho.read_bytes())
    png = bytearray(entrada.read(8))
    if png != b"\x89PNG\r\n\x1a\n":
        raise ValueError("O avatar precisa estar em PNG.")
    pixels = bytearray()
    lado = 0
    while True:
        inicio = entrada.read(8)
        tamanho, tipo = struct.unpack(">I4s", inicio)
        corpo = entrada.read(tamanho)
        crc = entrada.read(4)
        if len(corpo) != tamanho or crc != struct.pack(">I", zlib.crc32(tipo + corpo)):
            raise ValueError("Avatar corrompido.")
        if tipo == b"IHDR" and not lado:
            lado, altura, bits, cor, comp, filtro, trama = struct.unpack(">IIBBBBB", corpo)
            if (not 1 <= lado == altura <= 2048 or bits != 8 or cor not in (2, 6)
                    or comp or filtro or trama):
                raise ValueError("Use um PNG quadrado RGB ou RGBA de 8 bits até 2048 px, sem entrelaçamento.")
        elif tipo == b"IDAT" and lado:
            pixels.extend(corpo)
        elif tipo == b"IEND" and pixels and not tamanho:
            png.extend(inicio + crc)
            break
        elif tipo[:1].islower() and tipo not in (b"acTL", b"tRNS"):
            continue
        else:
            raise ValueError("Estrutura PNG incompatível.")
        png.extend(inicio + corpo + crc)
    linha = 1 + lado * (4 if cor == 6 else 3)
    decoder = zlib.decompressobj()
    bruto = decoder.decompress(pixels, linha * lado + 1)
    if (not decoder.eof or decoder.unused_data or len(bruto) != linha * lado
            or any(b > 4 for b in bruto[::linha])):
        raise ValueError("Dados de imagem inválidos.")
    return bytes(png)


def gerar(raiz, destino, release, anterior=None):
    raiz = raiz.resolve(strict=True)
    dados, identidade = perfil(raiz)
    atual = versao(release)
    if anterior:
        with ZipFile(anterior) as pacote:
            antigo = json.loads(pacote.read("plugin.json"))
        if antigo["name"] != identidade or atual <= versao(antigo["version"]):
            raise ValueError("Preserve o ID e aumente a versão.")
    nome = dados["nome"]
    if not isinstance(nome, str) or not 1 <= len(nome.strip()) <= 48 or not nome.isprintable():
        raise ValueError("Confira o nome aprovado da gestora.")
    consultar(raiz, identidade, "brandbook")
    for chave in dados["fontes"]:
        if chave != "brandbook":
            consultar(raiz, identidade, chave)
    icone = "./assets/avatar.png"
    manifesto = {
        "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        "name": identidade, "version": release,
        "description": "Orienta a equipe e revisa peças com as fontes aprovadas da marca.",
        "extensions": {"com.openai": {
            "requires_local_executor": True, "onboardingSkill": f"./{SKILL}/SKILL.md",
            "interface": {"displayName": nome.strip(), "logo": icone, "composerIcon": icone},
        }},
    }
    arquivos = {
        "plugin.json": json.dumps(manifesto, ensure_ascii=False, indent=2).encode(),
        "assets/avatar.png": avatar(arquivo(raiz, "avatar.png")),
        f"{SKILL}/SKILL.md": (BASE / "assets/revisao.md").read_bytes(),
        f"{SKILL}/scripts/fontes.py": (BASE / "scripts/fontes.py").read_bytes(),
        f"{SKILL}/scripts/vinculo.json": json.dumps({"id": identidade}).encode(),
    }
    memoria = io.BytesIO()
    with ZipFile(memoria, "w") as pacote:
        for caminho, conteudo in arquivos.items():
            pacote.writestr(ZipInfo(caminho), conteudo, compress_type=ZIP_DEFLATED)
    resultado = memoria.getvalue()
    with destino.open("xb") as saida:
        saida.write(resultado)
    return {"id": identidade, "versao": release, "sha256": sha256(resultado).hexdigest()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("perfil", type=Path)
    parser.add_argument("destino", type=Path)
    parser.add_argument("--versao", required=True)
    parser.add_argument("--anterior", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(gerar(args.perfil, args.destino, args.versao, args.anterior)))
    except (ValueError, OSError, KeyError, TypeError, AttributeError, BadZipFile, struct.error,
            zlib.error, RuntimeError):
        parser.error("Confira perfil ativo, fontes, avatar, identidade, versão e destino novo.")
