"""Create the private, self-contained, offline Brain dashboard."""
import argparse
from demo_data import example
from datetime import datetime
from base64 import b64encode
from pathlib import Path
import hashlib
import json
import re
from brain_index import SOURCE, index_bodies, read, documents
from chronology import enrich, git
from journey_snapshot import snapshot
from subprocess import SubprocessError

HERE = Path(__file__).resolve().parent
DIST = HERE / "dist"
TARGET = HERE / "index.html"

def encode(data):
    return b64encode(data).decode("ascii")

def repository():
    # Embed only owner/name. Never include remote credentials or a local path.
    try:
        url = git("config", "--local", "--get", "remote.origin.url").decode("utf8", "replace").strip()
    except (OSError, SubprocessError):
        return None
    match = re.fullmatch(r"(?:https://github\.com/|(?:ssh://)?git@github(?:\.com|-[\w-]+)[:/])([\w-]+/[\w.-]+)", url.removesuffix(".git"))
    return match[1] if match and match[1].split("/")[1] not in {".", ".."} else None

def decision_examples():
    docs = example()
    when = json.loads(docs["memories/tasks/DEMO-001.json"])["criada_em"]
    common = dict(version=1, area="growth", created_at=when, topics=["inscrições"],
                  entities=["convite"], scope="area", scope_entities=["Oficina Aurora"])
    evidence = dict(common, id="ATA-1", kind="meetings", title="Conversa da equipe de inscrições")
    base = dict(common, kind="decisions", sources=["meetings/ATA-1"], journey="J-1",
                created_by="Equipe da oficina", impact="moderate", impact_reason="Evitar filas e deslocamentos desnecessários.")
    choice = dict(base, id="D-1", title="Aviso de lotação no convite", status="approved",
                  approved_at=when, approved_by="Coordenação", effective_at=when, validity="active",
                  original="Avisar quando as vagas do encontro acabarem.", work_refs=["tasks/DEMO-001"],
                  history=[dict(action="approve", at=when, by="Coordenação", reason="Reduzir viagens sem vaga.")])
    pending = dict(base, id="D-2", title="Testar a lista de espera", status="pending",
                   original="Experimentar uma lista de espera no sábado.", complements=["D-1"], impact="unconfirmed",
                   impact_reason="", validity="inactive", history=[])
    rule = dict(common, id="R-1", kind="policies", title="Aviso antes do envio", current="decisions/D-1",
                sources=["decisions/D-1"], status="approved", level="default", approved_at=when,
                approved_by="Coordenação", effective_at=when, validity="active", text="Conferir vagas ao enviar o convite.")
    for path, row in (("memories/meetings/ATA-1",evidence),("decisions/growth/D-1",choice),
                      ("decisions/growth/D-2",pending),("context/growth/rules/R-1",rule)):
        docs[path + ".json"] = json.dumps(row, ensure_ascii=False, indent=2)
    return docs


def build(local=False):
    contents = {name: "data:image/png;base64," + encode(path.read_bytes())
                if path.suffix == ".png" else read(path)
                for name, path in documents(SOURCE)} if local else decision_examples()
    # Índice e diferenças devem usar exatamente a mesma cópia dos documentos.
    data = index_bodies((name, "" if name.endswith(".png") else body)
                        for name, body in contents.items())
    enrich(data, contents, demo=not local)
    snapshot(data, contents, SOURCE, demo=not local)
    if not contents and not data["journeyIndex"]["journeys"] and not data["journeyWork"]["milestones"]:
        raise SystemExit("Sem documentos locais. A versão anterior foi preservada.")
    data["knowledgeVersion"] = 2
    if local and (SOURCE / "work/journeys/index.json").is_file():
        data["workIndex"] = "work/journeys/index.json"
    data["demo"] = not local
    assert set(contents) == {item["path"] for item in data["files"]}
    data.update(repository=repository() if local else None, contents=contents, date=datetime.now().strftime("%d/%m/%Y às %H:%M"))
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    css = next(DIST.glob("*.css")).read_text("utf-8")
    script = re.sub("</script", r"<\\/script", (DIST / "app.js").read_text("utf-8"), flags=re.I)
    digest = encode(hashlib.sha256(script.encode()).digest())
    favicon = encode((HERE / "src/assets/favicon.png").read_bytes())
    html = f"""<!doctype html><html lang="pt-BR" data-mode="{'local' if local else 'demo'}"><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-{digest}'; img-src data:; font-src data:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" type="image/png" href="data:image/png;base64,{favicon}">
<title>Brain Zaip</title><style>{css}</style>
<div id="app"></div><script id="snapshot" type="application/json">{payload}</script>
<script>{script}</script></html>"""
    TARGET.parent.mkdir(exist_ok=True, parents=True)
    temp = TARGET.with_suffix(".tmp")
    temp.write_text(html, encoding="utf-8", newline="\n")
    temp.replace(TARGET)
    print(TARGET, len(contents), "arquivos,", len(data["nodes"]), "nós,", len(data["links"]), "conexões")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--local", action="store_true", help="Gera HTML privado com documentos do projeto")
    build(local=parser.parse_args().local)
