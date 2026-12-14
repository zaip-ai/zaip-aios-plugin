"""Compara dois ZIPs ZAIP em leitura. Requer tiktoken e o cache local de o200k_base."""
import argparse
import ast
from collections import Counter
import hashlib
import json
import re
from zipfile import ZipFile
from pathlib import Path

PREFIX = "skills/entender-projeto/"


def measure(path, count):
    with ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError("Nomes repetidos no ZIP")
        def read(name):
            return archive.read(name).decode("utf-8-sig").replace("\r\n","\n").replace("\r","\n")
        skills = {p.split("/")[1]:read(p) for p in names if re.fullmatch(r"skills/[^/]+/SKILL\.md",p)}
        if not skills:
            raise ValueError("Nenhuma skill neste ZIP")
        blocks = Counter()
        sections = {}
        for name,text in skills.items():
            meta, split, body = text.partition("\n---\n")
            if not split or not meta.startswith("---\n"):
                raise ValueError("Cabeçalho ausente em "+name)
            sections[name] = dict(file=count(text),header=count(meta+split),body=count(body),
                                  sha256=hashlib.sha256(text.encode()).hexdigest())
            blocks.update(x.strip() for x in body.split("\n\n") if len(x)>80)
        repetitions = sorted(((count(b)*(n-1),n,hashlib.sha256(b.encode()).hexdigest()[:12])
                              for b,n in blocks.items() if n>1),reverse=True)
        tree = ast.parse(read(PREFIX+"scripts/preparar_projeto.py"))
        block = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
                     and any(isinstance(k,ast.Name) and k.id=="BLOCK" for k in n.targets))
        refs = [x for x in names if x.startswith("skills/") and "/references/" in x and x.endswith(".md")]
        return dict(version=json.loads(read("plugin.json"))["version"],
                    sha256=hashlib.sha256(path.read_bytes()).hexdigest(),skills=sections,
                    metadata_tokens=count(read("assets/skills.json")),agents=count(block),
                    workflow=count(read(PREFIX+"assets/fluxo/regra.md")),
                    references_md=sum(count(read(x)) for x in refs),
                    templates_md=sum(count(read(x)) for x in names if x.endswith("/assets/modelo-skill.md")),
                    repeated=[dict(extra_tokens=t,copies=n,block_sha=h) for t,n,h in repetitions[:8]])


def compare(before,after):
    first,second=before.pop("skills"),after.pop("skills")
    same=set(first)&set(second)
    changed={k for k in same if first[k]!=second[k]}
    for rows in (first,second):
        for row in rows.values():
            row.pop("sha256")
    def total(rows,keys,part="file"):
        return sum(rows[k][part] for k in keys)
    def pair(a,b):
        return dict(before=a,after=b,saved=a-b,percent=round(100*(a-b)/a,3) if a else None)
    return dict(before=before,after=after,counts=[len(first),len(second)],affected=len(changed),
                shared=pair(total(first,same),total(second,same)),affected_files=pair(total(first,changed),total(second,changed)),
                additions={k:second[k] for k in sorted(set(second)-same)},
                removed={k:first[k] for k in sorted(set(first)-same)},
                net=pair(total(first,first),total(second,second)),
                header=pair(total(first,first,"header"),total(second,second,"header")),
                shared_header=pair(total(first,same,"header"),total(second,same,"header")),
                body=pair(total(first,first,"body"),total(second,second,"body")))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("before",type=Path)
    cli.add_argument("after",type=Path)
    args=cli.parse_args()
    import tiktoken
    enc=tiktoken.get_encoding("o200k_base")
    def count(text):
        return len(enc.encode_ordinary(text))
    report=compare(measure(args.before,count),measure(args.after,count))
    report.update(tiktoken=tiktoken.__version__,encoding=enc.name,method="encode_ordinary, UTF-8 LF, independent files and sections")
    print(json.dumps(report,indent=2))
