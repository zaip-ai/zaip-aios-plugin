"""Atualize as projeções depois do setup e da transação. Mundi continua independente."""
import subprocess
import sys

from migration_plan import digest, MARKER, read_record
from task_queue import local
from search_records import index


def refresh(root, authorized=False, brain=False):
    if authorized is not True or type(brain) is not bool:
        raise ValueError("Autorize a atualização das projeções")
    import dashboard
    from work_layout import migration_guard
    migration_guard(root)
    version,base,*_=read_record(local(root/MARKER).read_bytes(),"6.3.1")
    if version not in ("6.1.0","6.2.0","6.3.0","6.3.1"):
        raise ValueError("Conclua o setup antes da atualização")
    def known(name):
        path=local(root/name)
        return path.is_file() and digest(path.read_bytes())==base.get(name)
    counts={k:len(index(root,k,refresh=True)[0]) for k in ("context","memories","decisions","work")}
    result=dict(indexes=counts,dashboard="preserved",brain="preserved",mundi="preserved")
    if known(".agents/mundi/index.html"):
        result["mundi"]="installed"
    panel=local(root/".agents/dashboard/index.html")
    if panel.exists() and dashboard.valid_shell(panel.read_text("utf8")):
        dashboard.publish(root,version=version)
        result["dashboard"]="updated"
    if brain:
        folder=local(root/".agents/brain",True)
        files=("build.py","brain_index.py","chronology.py","change_history.py","demo_data.py",
               "journey_snapshot.py","dist/app.js","dist/style.css","src/assets/favicon.png")
        if not all(known(".agents/brain/"+f) for f in files):
            raise ValueError("Gerador local divergente. Preserve os ajustes e revise a instalação.")
        if known(".agents/brain/index.html"):
            if local(folder/"index.tmp").exists():
                raise ValueError("Confira index.tmp antes de regerar")
            process=subprocess.run([sys.executable,"-B","-E","-s","build.py","--local"],
                                   cwd=folder,capture_output=True)
            if process.returncode:
                raise ValueError("Falha ao gerar o Brain. Preserve a cópia e confira o acervo.")
            result["brain"]="updated"
    return result
