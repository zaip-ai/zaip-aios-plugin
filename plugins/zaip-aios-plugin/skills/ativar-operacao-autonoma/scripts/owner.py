"""Somente o proprietário. Use uma cópia confiável e Python isolado no perfil protegido."""
import argparse
import getpass
import json
import sqlite3
import sys
from datetime import timedelta
from pathlib import Path
from cryptography.hazmat.primitives import serialization as ser
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

sys.path.insert(0,str(Path(__file__).resolve().parent))
import gate


def init(path, password):
    gate.require(not path.exists() and not gate.DB.exists() and len(password)>=14,"Use destino novo e senha de 14+ caracteres")
    key = Ed25519PrivateKey.generate()
    with path.open("xb") as dest:
        dest.write(key.private_bytes(ser.Encoding.PEM,ser.PrivateFormat.PKCS8,ser.BestAvailableEncryption(password)))
    pub = key.public_key().public_bytes(ser.Encoding.Raw,ser.PublicFormat.Raw)
    with gate.closing(sqlite3.connect(gate.DB)) as db, db:
        db.executescript(gate.SCHEMA)
        db.execute("INSERT INTO state VALUES(1,?,'{}',0,'[]','{}','',0)",(pub,))
    return gate.sha(pub)


def sign(command, key):
    return {"command":command,"signature":key.sign(b"ZAIP-502:"+gate.raw(command).encode()).hex()}


def choose_file(title):
    # O titular escolhe os arquivos na identidade protegida. Nenhum caminho vem do HTML.
    try:
        from tkinter import Tk, filedialog
        window=Tk()
        window.withdraw()
        try:
            selected=filedialog.askopenfilename(parent=window,title=title)
        finally:
            window.destroy()
    except (ImportError, RuntimeError) as exc:
        raise ValueError("Use --request e --key no ambiente protegido.") from exc
    gate.require(bool(selected),"Cancelado")
    return Path(selected)


def intervention(request, st):
    gate.require(set(request)=={"op","scope","authority","revision","business"}
                 and request["op"] in ("pause","resume"),"Use apenas um pedido de pausa ou retomada")
    gate.require(request["business"]==st.get("business") and request["authority"]==st["authority"]
                 and request["revision"]==st["revision"],"Empresa ou revisão divergente. Atualize a leitura")
    pause=request["op"]=="pause"
    gate.require(isinstance(request["scope"],str) and request["scope"].isprintable()
                 and (request["scope"] in st["locks"]) != pause,"Escopo ou estado divergente")
    return "PAUSAR" if pause else "RETOMAR"


def main():
    gate.require(sys.flags.isolated, "Use python -I")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("op",choices=["init","preview","approve","intervene"])
    p.add_argument("--key",type=Path)
    p.add_argument("--project",type=Path)
    p.add_argument("--rules",type=Path)
    p.add_argument("--request",type=Path)
    a=p.parse_args()
    if a.op=="init":
        return init(a.key,getpass.getpass("Nova senha da chave privada: ").encode())
    if a.op=="preview":
        root=a.project.resolve(strict=True)
        gate.require(not gate.HOME.is_relative_to(root),"Mantenha o executor fora do projeto")
        rules=json.loads(a.rules.read_bytes())
        doc=dict(**gate.sources(root),adapter=gate.sha((gate.HOME/"provider.py").read_bytes()),
                 grants=rules["grants"],channels=rules["channels"],budget=rules["budget"])
        gate.validate(doc)
        return dict(op="install",document=doc)
    if a.op=="intervene":
        a.request=a.request or choose_file("Escolha o pedido de pausa ou retomada do painel")
        gate.require(a.request.stat().st_size<=4096,"Pedido de intervenção muito grande")
    request=json.loads(a.request.read_text("utf-8-sig"))
    st=gate.run("status",{})
    if a.op=="intervene":
        action=intervention(request,st)
        print(action,ascii(st["business"]),ascii(request["scope"]),"· revisão",st["revision"],file=sys.stderr)
        print("Uma pausa não cancela envios anteriores. Retomar mantém outros limites e bloqueios.",file=sys.stderr)
    gate.require(request["op"] in ("install","increase","pause","resume"),"Ordem inválida")
    if request["op"]=="install":
        gate.validate(request["document"])
    else:
        gate.require(request["authority"]==st["authority"] and request["revision"]==st["revision"],
                     "Atualize o painel")
    command=dict(request,revision=st["revision"],authority=st["authority"],
                 expires=(gate.now()+timedelta(minutes=5)).isoformat())
    print(json.dumps(command,indent=2,ensure_ascii=True),file=sys.stderr)
    print("Confira empresa, operação, limites e vigência. Digite CONFIRMO: ",end="",file=sys.stderr,flush=True)
    gate.require(input()=="CONFIRMO","Cancelado")
    if a.op=="intervene":
        a.key=a.key or choose_file("Escolha a chave privada do titular fora do projeto")
        gate.require(not a.key.resolve(strict=True).is_relative_to(Path(st["project"])),"Mantenha a chave fora do projeto")
    key=ser.load_pem_private_key(a.key.read_bytes(),getpass.getpass("Senha: ").encode())
    result=gate.run("control",sign(command,key))
    if a.op=="intervene":
        print("Ordem aplicada no executor. Confira o estado remoto e atualize a leitura no painel.",file=sys.stderr)
        if result.get("remote")=="pending":
            print("A pausa no canal ainda não foi confirmada.",file=sys.stderr)
        return gate.run("status",{})
    return result


if __name__=="__main__":
    print(gate.raw(main()))
