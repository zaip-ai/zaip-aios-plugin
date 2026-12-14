"""Generate a stack locally. Never access a provider, shell or Docker daemon."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from stack import VERSION, render, settings

MANIFEST='.vps-single-manifest.json'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked(root, name):
    if not isinstance(name,str) or not name or '\\' in name or ':' in name:
        raise ValueError('unsafe template path')
    path=PurePosixPath(name)
    if path.is_absolute() or any(p in ('.','..','') for p in name.split('/')):
        raise ValueError('unsafe template path')
    if path.parts[0] in ('.runtime',MANIFEST,'.vps-pair-manifest.json','.vps-generation.lock','.git'):
        raise ValueError('reserved template path')
    dest=root.joinpath(*path.parts)
    parent=root
    for part in path.parts:
        parent=parent/part
        if parent.is_symlink() or getattr(parent,'is_junction',lambda:False)():
            raise ValueError('linked destination: '+name)
        if parent!=dest and parent.exists() and not parent.is_dir():
            raise ValueError('path has a non-directory parent: '+name)
    return dest


def replace(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        name=f.name
        try:
            f.write(data);f.flush();os.fsync(f.fileno())
            os.chmod(name,0o644)
        except BaseException:
            f.close();os.unlink(name);raise
    try:
        os.replace(name,path)
    finally:
        if os.path.exists(name):os.unlink(name)


def write_managed(root, files, config, manifest_name=MANIFEST):
    domain,project,_,_=settings(config)
    root=Path(root).absolute()
    for parent in (root,*root.parents):
        if parent.is_symlink() or getattr(parent,'is_junction',lambda:False)():
            raise ValueError('linked output directory')
    root.mkdir(parents=True,exist_ok=True)
    lock=root/'.vps-generation.lock'
    try: lock.mkdir()
    except FileExistsError:raise ValueError('generation lock exists; check the running process before recovering')
    try:
        if manifest_name not in (MANIFEST,".vps-pair-manifest.json"):raise ValueError("unknown manifest")
        if any((root/m).exists() for m in (MANIFEST,".vps-pair-manifest.json") if m!=manifest_name):raise ValueError("destination already belongs to another profile")
        mf=root/manifest_name
        if mf.is_symlink() or (mf.exists() and not mf.is_file()):raise ValueError('invalid manifest')
        old=json.loads(mf.read_bytes()) if mf.exists() else {'files':{},'domain':domain,'project':project}
        if old.get('domain')!=domain or old.get('project')!=project:
            raise ValueError('destination belongs to another domain or project')
        previous=old['files']
        new={name:digest(data) for name,data in files.items()}
        planned={'write':[],'remove':[]}
        for name in sorted(set(previous)|set(new)):
            dest=checked(root,name)
            if dest.exists() and not dest.is_file():raise ValueError('not a regular file: '+name)
            actual=digest(dest.read_bytes()) if dest.exists() else None
            if name not in previous and actual is not None:raise ValueError('unmanaged file: '+name)
            if name in previous and actual!=previous[name]:
                raise ValueError('locally changed or missing managed file: '+name)
            if name not in new:planned['remove'].append(name)
            elif new[name]!=actual:planned['write'].append(name)
        nextmeta={'templateVersion':VERSION,'domain':domain,'project':project,'files':new}
        if not planned['write'] and not planned['remove'] and old==nextmeta:return planned
        changed=[]
        with tempfile.TemporaryDirectory(dir=root,prefix='.vps-transaction-') as tmp:
            stage=Path(tmp)
            try:
                for op in ('write','remove'):
                    for name in planned[op]:
                        dest=checked(root,name)
                        if dest.exists():
                            backup=stage/name;backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dest,backup)
                        if op=='write':replace(dest,files[name])
                        else:dest.unlink()
                        changed.append(name)
                replace(mf,(json.dumps(nextmeta,indent=2,sort_keys=True)+'\n').encode())
            except BaseException:
                for name in reversed(changed):
                    backup=stage/name;dest=checked(root,name)
                    if backup.exists():os.replace(backup,dest)
                    elif dest.exists():dest.unlink()
                raise
        return planned
    finally:
        lock.rmdir()


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('config',type=Path)
    cli.add_argument('destination',type=Path)
    args=cli.parse_args()
    try:
        config=json.loads(args.config.read_text(encoding='utf-8-sig'))
        result=write_managed(args.destination,render(config),config)
    except (ValueError,KeyError,TypeError,OSError) as e:
        cli.exit(2,'generation failed: '+str(e)+'\n')
    print(json.dumps({'templateVersion':VERSION,'written':len(result['write']),'removed':len(result['remove'])}))


if __name__=='__main__':
    main()
