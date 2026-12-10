"""Project-scoped beta window. Mutations run under the bootstrap/release lock."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import stat
import tempfile
import time

SLICE_UNIT="""[Unit]
Description=Aggregate budget for project beta services

[Slice]
CPUWeight=20
CPUQuota=100%
CPUQuotaPeriodSec=100ms
MemoryHigh=1536M
MemoryMax=2G
"""

def slice_name(project):
    return 'system-beta'+hashlib.sha256(project.encode()).hexdigest()[:16]+'.slice'


def boot_id():
    return Path('/proc/sys/kernel/random/boot_id').read_text().strip()


def window_path(project):
    return Path('/run/stack-beta')/project/'open.json'


def window_open(project):
    try:
        path=window_path(project)
        if path.resolve(strict=True)!=path:return False
        meta=path.stat()
        if not stat.S_ISREG(meta.st_mode) or meta.st_uid!=0 or meta.st_mode&0o022:return False
        if any(p.stat().st_uid!=0 or p.stat().st_mode&0o022 for p in (path.parent,path.parent.parent)):return False
        return json.loads(path.read_bytes())=={'project':project,'boot_id':boot_id()}
    except (FileNotFoundError,ValueError):
        return False


def mark(project,opened):
    path=window_path(project)
    if not opened:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
        tmp.write(json.dumps({'project':project,'boot_id':boot_id()}).encode())
        tmp.flush();os.fsync(tmp.fileno())
    os.replace(tmp.name,path)


def ensure_slice(project):
    driver=subprocess.check_output(['docker','info','--format','{{.CgroupDriver}}/{{.CgroupVersion}}'],text=True).strip()
    if driver!='systemd/2':
        raise RuntimeError('beta requires Docker systemd cgroup driver and cgroup v2')
    unit=slice_name(project)
    target=Path('/etc/systemd/system')/unit
    if target.is_symlink():
        raise RuntimeError('existing beta slice is a symbolic link')
    if target.exists():
        if target.read_text()!=SLICE_UNIT:raise RuntimeError('existing beta slice has local changes')
    else:
        with tempfile.NamedTemporaryFile(dir=target.parent,mode='w',delete=False) as tmp:
            tmp.write(SLICE_UNIT);tmp.flush();os.fsync(tmp.fileno());os.fchmod(tmp.fileno(),0o644)
        try:os.link(tmp.name,target)
        finally:os.unlink(tmp.name)
    subprocess.run(['systemctl','daemon-reload'],check=True)
    subprocess.run(['systemctl','start',unit],check=True)
    path=Path('/sys/fs/cgroup/system.slice')/unit
    expected={'cpu.max':'100000 100000','cpu.weight':'20','memory.high':'1610612736','memory.max':'2147483648'}
    if any((path/name).read_text().strip()!=v for name,v in expected.items()):
        raise RuntimeError('effective beta resource ceiling differs from generated policy')


def docker(args,*,env=None,stdin=None):
    return subprocess.check_output(['docker',*args],text=True,env=env,input=stdin,timeout=120).strip()


def known(root,cfg):
    model=json.loads((root/'compose.json').read_bytes())
    services={s:(cfg['project'],s) for s in model['services'] if s.endswith('-beta')}
    if cfg['features']['example']:
        services['example-beta']=(cfg['project']+'-example-beta','example')
    return services


def inspect_services(root,cfg):
    result={}
    for name,(prj,svc) in known(root,cfg).items():
        ids=docker(['ps','-aq','--filter','label=com.docker.compose.project='+prj,
                    '--filter','label=com.docker.compose.service='+svc]).split()
        if len(ids)>1:raise RuntimeError('ambiguous beta service: '+name)
        if ids:
            fmt='[{{json .Id}},{{json .Image}},{{json .State.Running}},{{with index .State "Health"}}{{json .Status}}{{else}}null{{end}},{{json .HostConfig.CgroupParent}},{{json .HostConfig.RestartPolicy.Name}}]'
            cid,image,live,health,parent,policy=json.loads(docker(['inspect','--format',fmt,ids[0]]))
            state={'Running':live}
            if health is not None:state['Health']={'Status':health}
            result[name]={'Id':cid,'Image':image,'State':state,
                          'HostConfig':{'CgroupParent':parent,'RestartPolicy':{'Name':policy}}}
    return result


def running(items):
    return {name:v['Id'] for name,v in items.items() if v['State']['Running']}


def status(root,cfg):
    resources=inspect_services(root,cfg)
    live=running(resources)
    services={k:k in live for k in known(root,cfg)}
    dual=cfg['profile']=='dual'
    enabled=window_open(cfg['project'])
    if dual:
        from runpy import run_path
        try:run_path(str(root/'node.py'))['require_active']();enabled=True
        except ValueError:enabled=False
    health={name:(resources[name]['State'].get('Health',{}).get('Status','running') if active else
                  'stopped' if name in resources else 'absent') for name,active in services.items()}
    expected=set(services)
    if ('example-beta' not in resources and not (root/'.runtime/demo-image-id').exists()
            and not (Path('/var/lib')/cfg['project']/'releases/beta-example/release.json').exists()):
        expected.discard('example-beta')
    if enabled:
        state='on' if all(health[n] in ('healthy','running') for n in expected) else 'degraded'
    else:
        state='unexpected-running' if live else 'standby' if dual else 'off'
    return {'mode':cfg['beta_mode'],'enabled':enabled,'state':state,'services':services,'health':health,
            'slice':None if dual else slice_name(cfg['project'])}


def check_queues(root,cfg,items):
    if not cfg['features']['queues']:return
    if 'queue-beta' not in running(items):
        raise RuntimeError('beta Redis must be running for a drain check')
    board=cfg['features'].get('bull_board')
    names=set(cfg.get('bullBoard',{}).get('beta',{}).get('queues',[])) if board else set()
    names.add('stack-demo')
    for name in sorted(names):
        # The existing viewer covers the built-in worker queue even if the board omits it.
        viewer=name=='stack-demo'
        source='beta-queue-viewer' if viewer else 'bull-board/beta.token'
        role='viewer' if viewer else 'board'
        auth={**os.environ,'REDISCLI_AUTH':(root/'.runtime'/source).read_text().strip()}
        commands=[op+' bull:'+name+':'+state for op,states in [
            ('LLEN',('wait','active','paused')),('ZCARD',('delayed','prioritized','waiting-children','repeat'))] for state in states]
        rows=docker(['exec','-i','-e','REDISCLI_AUTH',items['queue-beta']['Id'],'redis-cli','--raw','-e',
                     '--user',role],env=auth,stdin='\n'.join(commands)+'\n').splitlines()
        if len(rows)!=len(commands) or any(v!='0' for v in rows):
            raise RuntimeError('beta queue contains pending or scheduled work, or is unreadable: '+name)


def close_window(root,cfg):
    project=cfg['project']
    items=inspect_services(root,cfg);live=running(items)
    # A legacy beta with an automatic restart policy must not wake after the next reboot.
    for item in items.values():
        if item['HostConfig']['RestartPolicy']['Name']!='no':
            docker(['update','--restart=no',item['Id']])
    if not live:
        mark(project,False);return
    check_queues(root,cfg,items)
    opened=window_open(project)
    mark(project,False)
    try:
        clients=[v for k,v in live.items() if k not in ('worker-beta','queue-beta')]
        for group in (clients,[live['worker-beta']] if 'worker-beta' in live else []):
            if group:docker(['stop','-t','30',*group])
        check_queues(root,cfg,items)
        if 'queue-beta' in live:
            docker(['stop','-t','90',live['queue-beta']])
            if docker(['inspect','--format','{{.State.ExitCode}}',live['queue-beta']])!='0':
                raise RuntimeError('beta Redis stopped uncleanly')
        if running(inspect_services(root,cfg)):raise RuntimeError('beta services still running')
    except BaseException:
        recover_running(live)
        if opened:
            verify(root,cfg,'example-beta' in live,120);mark(project,True)
        raise


def recover_running(previous):
    # Start stores before consumers and do not depend on a stale container ID.
    ids=[previous[k] for k in sorted(previous,key=lambda k:(k!='queue-beta',k=='worker-beta',k))]
    if ids:docker(['start',*ids])


def verify(root,cfg,require_example,wait_seconds=0):
    expected=set(known(root,cfg))
    if not require_example:expected.discard('example-beta')
    deadline=time.monotonic()+wait_seconds
    while True:
        live=inspect_services(root,cfg)
        pending=[]
        for name in expected:
            item=live.get(name,{})
            state=item.get('State',{})
            host=item.get('HostConfig',{})
            health=state.get('Health',{}).get('Status','healthy')
            if (not state.get('Running') or host.get('CgroupParent')!=slice_name(cfg['project'])
                    or host.get('RestartPolicy',{}).get('Name')!='no' or health not in ('healthy','starting')):
                raise RuntimeError('beta service lacks healthy state or resource isolation: '+name)
            if health=='starting':pending.append(name)
        if not pending:return
        remaining=deadline-time.monotonic()
        if remaining<=0:raise RuntimeError('beta health deadline exceeded: '+', '.join(sorted(pending)))
        time.sleep(min(1,remaining))


def activate_example(root,cfg,run):
    project=cfg['project']
    if not cfg['features']['example']:return False
    policy=Path('/etc')/project/'releases/beta/policy.json'
    if policy.exists():
        from runpy import run_path
        handler=root/'deploy/receber_release.py'
        result=run_path(str(handler))['activate_desired'](policy)
        if result['outcome']=='active':return True
    marker=root/'.runtime/demo-image-id'
    if marker.is_file():
        image=marker.read_text().strip()
        from re import fullmatch
        if not fullmatch('sha256:[a-f0-9]{64}',image):raise ValueError('invalid demo image ID')
        run(['docker','compose','-f',str(root/'deploy/beta/example/compose.json'),'--profile','beta',
             'up','-d','--pull','never','--wait','--wait-timeout','120','example'],
            env={**os.environ,'RELEASE_IMAGE':image})
        return True
    return False


def operate(action,root,cfg,run):
    if action=='status':return status(root,cfg)
    if os.geteuid()!=0:raise ValueError('use the local maintenance identity')
    if cfg['profile']!='single':
        raise ValueError('both environments follow the verified active node in dual mode')
    if action=='check-queues':
        check_queues(root,cfg,inspect_services(root,cfg));return {'queues':'clear'}
    if action=='off':
        close_window(root,cfg);return status(root,cfg)
    if action!='on':raise ValueError('invalid beta action')
    project=cfg['project']
    if not known(root,cfg):raise ValueError('this configuration contains no beta services')
    previous=inspect_services(root,cfg)
    old=running(previous)
    was_open=window_open(project)
    slice_ok=False
    if was_open:mark(project,False)
    try:
        ensure_slice(project)
        slice_ok=True
        services=[k for k in known(root,cfg) if k!='example-beta']
        if services:
            run(['docker','compose','-f',str(root/'compose.json'),'--profile','beta','up','-d','--wait','--wait-timeout','240',*services])
        installed=activate_example(root,cfg,run)
        verify(root,cfg,installed)
        mark(project,True)
    except BaseException:
        mark(project,False)
        current=inspect_services(root,cfg)
        live=running(current)
        added=[key for key in live if key not in old]
        for key in sorted(added,key=lambda k:(k=='queue-beta',k=='worker-beta')):
            docker(['stop','-t','30',live[key]])
        if was_open and slice_ok:
            # A receiver may have restored the same image in a replacement container.
            # Restore the previous intent only with the same image IDs and healthy controls.
            survivors=inspect_services(root,cfg)
            intact=all(key in survivors and survivors[key]['Image']==previous[key]['Image'] for key in old)
            if intact:
                stopped={key:survivors[key]['Id'] for key in old if not survivors[key]['State']['Running']}
                recover_running(stopped)
                verify(root,cfg,'example-beta' in old,120)
                mark(project,True)
        raise
    return status(root,cfg)
