"""Local fail-closed role operations. The independent authority fences the peer."""
import argparse
import contextlib
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parent
CFG=json.loads((ROOT/'pair-node.json').read_text())
STACK=CFG['stack']
NODE=CFG['node']
DURABLE=Path('/var/lib/stack-pair')/STACK/NODE
VOLATILE=Path('/run/stack-pair')/STACK/NODE
PROJECTS=(STACK,STACK+'-example-beta',STACK+'-example-prod')


def boot_id():
    return Path('/proc/sys/kernel/random/boot_id').read_text().strip()


def read(path):
    return json.loads(path.read_bytes()) if path.exists() else {}


def store(path,data):
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,mode='wb',delete=False) as f:
        f.write(json.dumps(data,sort_keys=True).encode());f.flush();os.fsync(f.fileno())
    os.replace(f.name,path)
    fd=os.open(path.parent,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)


def require_active():
    lease=read(VOLATILE/'active.json')
    current=read(DURABLE/'epoch.json')
    if not lease or lease!=current or lease.get('boot_id')!=boot_id() or lease['node']!=NODE:
        raise ValueError('node has no active grant for this boot')
    return lease


def capacity():
    mem=int(next(l.split()[1] for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemTotal:')))*1024
    actual={'vcpu':len(os.sched_getaffinity(0)), 'memory_gib':round(mem/(2**30),2),
            'disk_gib':round(shutil.disk_usage(ROOT).free/(2**30),2)}
    return actual,all(actual[k]>=n for k,n in CFG['minimum'].items())


def workloads():
    ids=[]
    for p in PROJECTS:
        ids+=subprocess.check_output(['docker','ps','-q','--filter','label=com.docker.compose.project='+p],text=True).split()
    return ids


def fence():
    (VOLATILE/'releases-open.json').unlink(missing_ok=True)
    (VOLATILE/'active.json').unlink(missing_ok=True)
    with (ROOT/'.bootstrap.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        running=workloads()
        if running:subprocess.run(['docker','stop','--time','30',*running],check=True,stdout=subprocess.DEVNULL,timeout=180)
        if workloads():raise RuntimeError('local workloads still running')


def check_grant(envelope,signers,now,last):
    grant=envelope['grant']
    keys={'stack','node','boot_id','epoch','operation','expires','initial','peer_fenced','recovery_verified'}
    if set(grant)!=keys or grant['stack']!=STACK or grant['node']!=NODE or grant['boot_id']!=boot_id():
        raise ValueError('grant does not match this stack, node and boot')
    if not re.fullmatch('[a-zA-Z0-9_.-]{1,100}',grant['operation']) or type(grant['epoch'])!=int or grant['epoch']<=last:
        raise ValueError('invalid operation or stale epoch')
    if type(grant['expires'])!=int or not now < grant['expires'] <= now+300:raise ValueError('grant is stale or too far in the future')
    if type(grant['initial']) is not bool or grant['peer_fenced'] is not True:raise ValueError('independent peer fence missing')
    if grant['initial']:
        if CFG['initial_role']!='active' or last:raise ValueError('initial grant can only be used once on the initial active')
    elif grant['recovery_verified'] is not True:
        raise ValueError('recovery verification missing')
    msg=json.dumps(grant,sort_keys=True,separators=(',',':')).encode()
    with tempfile.TemporaryDirectory() as work:
        sig=Path(work)/'grant.sig'
        sig.write_bytes(envelope['signature'].encode())
        subprocess.run(['ssh-keygen','-Y','verify','-f',str(signers),'-I','controller','-n','stack-pair','-s',str(sig)],
                       input=msg,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return {k:grant[k] for k in ('node','boot_id','epoch','operation')}


def activate():
    actual,ok=capacity()
    if not ok:raise ValueError('insufficient observed capacity: '+json.dumps(actual))
    raw=sys.stdin.buffer.read(8193)
    if len(raw)>8192:raise ValueError('grant exceeds limit')
    envelope=json.loads(raw)
    signers=Path(CFG['authority_signers'])
    if signers.resolve(strict=True)!=signers or signers.stat().st_uid!=0 or signers.stat().st_mode&0o022:
        raise ValueError('untrusted authority signer file')
    for directory in signers.parents:
        if directory.stat().st_uid!=0 or directory.stat().st_mode&0o022:raise ValueError('untrusted signer directory')
    old=read(DURABLE/'epoch.json')
    lease=check_grant(envelope,signers,int(time.time()),old.get('epoch',0))
    initial=envelope['grant']['initial']
    if not initial and not (ROOT/'.runtime/files.json').is_file():
        raise ValueError('restore the matching credentials and state before activating')
    if workloads():raise ValueError('workloads already running; reconcile before activation')
    (VOLATILE/'releases-open.json').unlink(missing_ok=True)
    store(DURABLE/'epoch.json',lease);store(VOLATILE/'active.json',lease)
    try:
        subprocess.run([sys.executable,'-IB',str(ROOT/'bootstrap.py'),'up' if initial else 'up-restored'],check=True)
    except BaseException:
        fence()
        raise
    return lease


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    sub=cli.add_subparsers(dest='action',required=True)
    for cmd in ('status','prepare','fence','activate','cache','close-releases'):sub.add_parser(cmd)
    reopen=sub.add_parser('open-releases')
    reopen.add_argument('--epoch',type=int,required=True)
    reopen.add_argument('--operation',required=True)
    release=sub.add_parser('release')
    release.add_argument('policy',type=Path)
    args=cli.parse_args()
    if os.geteuid()!=0:raise ValueError('use the authorized local maintenance identity')
    os.umask(0o077)
    DURABLE.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (DURABLE/'operation.lock').open('ab') as lock:
        fcntl.flock(lock,fcntl.LOCK_SH if args.action in ('status','release') else fcntl.LOCK_EX)
        if args.action=='status':
            role='standby'
            with contextlib.suppress(ValueError):
                require_active();role='active'
            actual,ok=capacity()
            out={'node':NODE,'boot_id':boot_id(),'role':role,'workloads_running':len(workloads()),
                 'capacity':actual,'capacity_ok':ok,'last_epoch':read(DURABLE/'epoch.json').get('epoch',0)}
        elif args.action=='prepare':
            actual,ok=capacity()
            if not ok:raise ValueError('insufficient capacity')
            if workloads():raise ValueError('an existing workload requires explicit adoption')
            out={'node':NODE,'prepared':True,'capacity':actual,'workloads_running':0}
        elif args.action=='cache':
            model=json.loads((ROOT/'compose.json').read_bytes())
            images=sorted({s['image'] for s in model['services'].values() if '@sha256:' in s['image']})
            for image in images:subprocess.run(['docker','pull',image],check=True,stdout=subprocess.DEVNULL)
            out={'node':NODE,'cached':len(images),'release_images':'restore by verified release digest'}
        elif args.action=='fence':
            fence();out={'node':NODE,'workloads_running':0,'local_fenced':True}
        elif args.action=='close-releases':
            (VOLATILE/'releases-open.json').unlink(missing_ok=True)
            out={'node':NODE,'releases':'closed'}
        elif args.action=='open-releases':
            lease=require_active()
            if (lease['epoch'],lease['operation'])!=(args.epoch,args.operation):
                raise ValueError('release gate does not match the active operation')
            store(VOLATILE/'releases-open.json',lease)
            out={'node':NODE,'releases':'open','epoch':lease['epoch']}
        elif args.action=='release':
            if require_active()!=read(VOLATILE/'releases-open.json'):
                raise ValueError('release gate is closed during transfer')
            subprocess.run([sys.executable,'-IB',str(ROOT/'deploy/_receiver_impl.py'),str(args.policy)],check=True)
            return
        else:
            out={'node':NODE,'grant':activate(),'role':'active'}
        print(json.dumps(out))


if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,OSError,subprocess.SubprocessError) as exc:
        raise SystemExit('node operation failed: '+str(exc))
