"""Apply only to the Docker context on an explicitly selected local Linux host."""
import argparse
import base64
import datetime as dt
import hashlib
import getpass
import fcntl
import json
import math
import os
import re
from pathlib import Path
import secrets
import stat
import subprocess
import tempfile
import time
from uuid import UUID

ROOT=Path(__file__).resolve().parent
STATE=ROOT/'.runtime'
CONFIG=json.loads((ROOT/'stack.json').read_text())
FEATURES=CONFIG['features']
PROJECT=CONFIG['project']
BASE=['docker','compose','-f',str(ROOT/'compose.json')]


def remaining(deadline):
    seconds=deadline-time.monotonic()
    if seconds<=0:raise TimeoutError('startup deadline exceeded')
    return seconds


def run(args, *, capture=False, env=None, deadline=None):
    return subprocess.run(args,cwd=ROOT,env=env,text=True,check=True,timeout=remaining(deadline) if deadline is not None else None,
                          stdout=subprocess.PIPE if capture else None).stdout


def local_engine():
    context=json.loads(run(['docker','context','inspect'],capture=True))[0]
    endpoint=os.environ.get('DOCKER_HOST') or context['Endpoints']['docker']['Host']
    if not endpoint.startswith('unix://') or os.environ.get('DOCKER_TLS_VERIFY'):
        raise ValueError('use the local Unix Docker Engine on the selected VPS')


def write(folder,name,data,mode=0o600):
    p=folder/name
    p.write_text(data+'\n',encoding='utf-8')
    p.chmod(mode)


def board_acl(token,names):
    keys=' '.join('~bull:'+name+':*' for name in names)
    digest=hashlib.sha256(token.encode()).hexdigest()
    return 'user board reset on #'+digest+' resetchannels '+keys+' +llen +zcard +lrange +zrange +hmget'


def board_files(folder,previous):
    # Check both operators before writing anything to the private inventory.
    credentials=set()
    for env in ('beta','prod'):
        panel=folder/(env+'-panel-token')
        if panel.is_symlink() or not panel.is_file():
            raise ValueError('missing or linked panel credential: '+env)
        password=panel.read_text().strip()
        if not 20<=len(password)<=4096 or any(c in password for c in ('\r','\n','\0')) or password in credentials:
            raise ValueError('independent operator credentials are required for each environment')
        credentials.add(password)
        conf=folder/(env+'-queue.conf')
        if conf.is_symlink() or not conf.is_file():
            raise ValueError('cannot adopt a missing or linked Redis config: '+env)
        for raw in conf.read_text().splitlines():
            line=raw.strip().lower().replace('"','').replace("'",'').split()
            if line[:2]==['user','board'] or line[:1] in (['aclfile'],['include']):
                raise ValueError('reconcile the existing Redis ACL source for '+env+' before enabling bull_board')
    target=folder/'bull-board'
    if target.is_symlink():
        raise ValueError('unsafe board credential path')
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=folder,prefix='.board-stage-') as staged:
            data=Path(staged)/'files';data.mkdir(mode=0o700)
            write(data,'owner',PROJECT)
            for env in ('beta','prod'):write(data,env+'.token',secrets.token_hex(32),0o444)
            os.rename(data,target)
    records=['owner','beta.token','prod.token']
    if not target.is_dir() or target.stat().st_mode & 0o077 or any(
            (target/n).is_symlink() or not (target/n).is_file() for n in records):
        raise ValueError('invalid board credential inventory')
    if (target/'owner').read_text().strip()!=PROJECT:
        raise ValueError('board inventory is not owned by this project')
    additions={}
    for env in ('beta','prod'):
        token=(target/(env+'.token')).read_text().strip()
        if not re.fullmatch('[a-f0-9]{64}',token) or token in credentials:
            raise ValueError('invalid or shared board credential: '+env)
        credentials.add(token)
        for active,info in [(False,previous.get(env)),(True,CONFIG['bullBoard'][env])]:
            if not info:continue
            name=info['acl']
            if not re.fullmatch(env+'-[a-f0-9]{64}[.]conf',name):raise ValueError('invalid board ACL filename')
            path=target/name;content=board_acl(token,info['queues'])
            if path.is_symlink() or (path.exists() and (not path.is_file() or path.read_text().strip()!=content)):
                raise ValueError('board ACL customized; review the existing fragment: '+env)
            if not path.exists():
                if not active:raise ValueError('existing board ACL missing: '+env)
                additions[name]=content
            records.append(name)
    # Immutable names change the Compose mount, so Redis reloads only the affected channel.
    for name,content in additions.items():
        with tempfile.NamedTemporaryFile(dir=target,delete=False) as temp:
            tmp=Path(temp.name)
            temp.write((content+'\n').encode());temp.flush();os.fsync(temp.fileno())
        try:
            tmp.chmod(0o444);os.link(tmp,target/name)
        finally:
            tmp.unlink(missing_ok=True)
    return ['bull-board/'+n for n in records]


def ensure_runtime(allow_upgrade=False):
    if STATE.is_symlink():
        raise ValueError('runtime must be a private directory')
    if STATE.exists():
        if not STATE.is_dir() or STATE.stat().st_mode & 0o077:
            raise ValueError('runtime directory is not private')
        if (STATE/'owner').read_text().strip()!=PROJECT:
            raise ValueError('runtime belongs to another project')
        expected=json.loads((STATE/'files.json').read_text())
        previous=dict(expected['features'])
        old_board=previous.pop('bull_board',False)
        enabled=FEATURES.get('bull_board',False)
        if previous!={k:v for k,v in FEATURES.items() if k!='bull_board'} or not all((STATE/n).is_file() for n in expected['files']):
            raise ValueError('runtime inventory changed; restore matching credentials or plan an explicit migration')
        current_board=CONFIG.get('bullBoard',{}) if enabled else {}
        old_config=expected.get('bullBoard',{})
        if (old_board!=enabled or old_config!=current_board) and not allow_upgrade:
            raise ValueError('run bootstrap prepare or up to adopt this Bull Board configuration')
        if enabled:
            if old_board and not (STATE/'bull-board').is_dir():
                raise ValueError('restore board credentials before startup')
            pair=ROOT/'pair-node.json'
            if pair.is_file() and not (STATE/'bull-board').is_dir():
                import runpy
                runpy.run_path(str(ROOT/'node.py'))['require_active']()
            additions=board_files(STATE,old_config)
        else:
            additions=[]
        if (expected['features']!=FEATURES or old_config!=current_board) and allow_upgrade:
            inventory={**expected,'features':FEATURES,'bullBoard':current_board,'files':sorted(set(expected['files']+additions))}
            with tempfile.NamedTemporaryFile(dir=STATE,mode='w',delete=False) as f:
                json.dump(inventory,f);f.flush();os.fsync(f.fileno())
            os.replace(f.name,STATE/'files.json')
        return
    if (ROOT/'pair-node.json').is_file():
        import runpy
        runpy.run_path(str(ROOT/'node.py'))['require_active']()
    for command in [['ps','-aq'],['volume','ls','-q'],['network','ls','-q']]:
        if run(['docker',*command,'--filter','label=com.docker.compose.project='+PROJECT],capture=True).strip():
            raise ValueError('existing resources found without their credential inventory; restore or adopt explicitly')
    compose=json.loads((ROOT/'compose.json').read_text())
    for kind,resources in [('network',compose['networks']),('volume',compose['volumes'])]:
        existing=set(run(['docker',kind,'ls','--format','{{.Name}}'],capture=True).splitlines())
        expected={spec.get('name',PROJECT+'_'+name) for name,spec in resources.items()}
        if existing & expected:raise ValueError('existing '+kind+' name conflict; review ownership before adoption')
    with tempfile.TemporaryDirectory(dir=ROOT,prefix='.stack-stage-') as tmp:
        folder=Path(tmp)/'state';folder.mkdir(mode=0o700)
        def key(name,length=32,readable=True):
            value=secrets.token_hex(length)
            write(folder,name,value,0o444 if readable else 0o600)
            return value
        if FEATURES['monitoring']:
            key('grafana-password')
            (folder/'metrics').mkdir(mode=0o755)
            (folder/'metrics').chmod(0o755)
        if FEATURES['vault']:
            pg=key('vault-pg')
            redis=secrets.token_hex(32)
            write(folder,'vault-redis.conf','bind 0.0.0.0\nprotected-mode yes\nappendonly yes\nrequirepass '+redis,0o444)
            write(folder,'vault.env','ENCRYPTION_KEY='+secrets.token_hex(16)+'\nAUTH_SECRET='+secrets.token_hex(32)+'\nDB_CONNECTION_URI=postgresql://vault:'+pg+'@vault-db:5432/vault\nREDIS_URL=redis://:'+redis+'@vault-redis:6379')
        for e in ('beta','prod'):
            if FEATURES['example']:
                key(e+'-core-token');key(e+'-api-token')
            if FEATURES['queues']:
                worker=key(e+'-queue-token')
                viewer=key(e+'-queue-viewer');key(e+'-panel-token')
                observer=secrets.token_hex(32)
                write(folder,e+'-queue.conf','bind 0.0.0.0\nprotected-mode yes\nappendonly yes\nappendfsync everysec\nmaxmemory 128mb\nmaxmemory-policy noeviction\nuser default off\nuser worker on >'+worker+' ~bull:stack-demo:* &bull:stack-demo:* +@read +@write +@blocking +@transaction +@scripting +@pubsub +client|setname +client|setinfo +client|id +client|list +ping +info -flushall -flushdb -swapdb -migrate -restore -keys\nuser viewer on >'+viewer+' ~bull:stack-demo:* +llen +zcard +ping +info +client|setinfo +client|setname\nuser observer on >'+observer+' ~* +ping +info +client|setname +client|setinfo +config|get +slowlog|get +slowlog|len +latency|latest +select',0o444)
                write(folder,e+'-exporter.env','REDIS_PASSWORD='+observer)
        write(folder,'owner',PROJECT)
        extra=board_files(folder,{}) if FEATURES.get('bull_board') else []
        files=sorted([p.name for p in folder.iterdir() if p.is_file()]+extra)
        write(folder,'files.json',json.dumps({'features':FEATURES,'bullBoard':CONFIG.get('bullBoard',{}),'files':files}))
        os.rename(folder,STATE)


def example_cmd(e):
    return ['docker','compose','-f',str(ROOT/'deploy'/e/'example/compose.json')]


def queue_image(restore,deadline):
    worker=CONFIG.get('workerImage',PROJECT+'-bullmq:'+CONFIG['templateVersion'])
    prepare_image(restore,deadline,worker,'bullmq','queue.cjs','worker-image.json')
    if FEATURES.get('bull_board'):
        board=CONFIG.get('boardImage',PROJECT+'-bull-board:'+CONFIG['templateVersion'])
        prepare_image(restore,deadline,board,'bull-board','server.cjs','board-image.json')


def prepare_image(restore,deadline,tag,directory,entrypoint,receipt_name):
    sources=ROOT/'queues'/directory
    fingerprint=hashlib.sha256()
    for name in ('Dockerfile','package-lock.json','package.json',entrypoint):
        fingerprint.update(hashlib.sha256((sources/name).read_bytes()).digest())
    receipt=STATE/receipt_name
    item=json.loads(receipt.read_bytes()) if receipt.is_file() else {}
    image=item.get('image','')
    if item.get('sources')==fingerprint.hexdigest() and re.fullmatch('sha256:[a-f0-9]{64}',image):
        try:
            actual=run(['docker','image','inspect','--format','{{.Id}}',image],capture=True,deadline=deadline).strip()
        except subprocess.CalledProcessError:
            actual=None
        if actual==image:
            run(['docker','tag',image,tag],deadline=deadline)
            return
    if restore:
        raise ValueError('restore the exact '+directory+' image and matching build receipt before promotion')
    run(['docker','build','-t',tag,'queues/'+directory],deadline=deadline)
    image=run(['docker','image','inspect','--format','{{.Id}}',tag],capture=True,deadline=deadline).strip()
    if not re.fullmatch('sha256:[a-f0-9]{64}',image):
        raise ValueError('invalid image ID after build: '+directory)
    with tempfile.NamedTemporaryFile(dir=STATE,mode='w',delete=False) as f:
        json.dump({'image':image,'sources':fingerprint.hexdigest()},f)
        f.flush();os.fsync(f.fileno())
    os.replace(f.name,receipt)


def resume_examples(deadline):
    import runpy
    receiver=runpy.run_path(str(ROOT/'deploy/_receiver_impl.py'))
    for env in ('beta','prod'):
        policy_file=Path('/etc')/PROJECT/'releases'/env/'policy.json'
        release=Path('/var/lib')/PROJECT/'releases'/(env+'-example')/'release.json'
        if policy_file.exists() or release.exists():
            receiver['trusted'](policy_file);receiver['trusted'](release)
            policy=json.loads(policy_file.read_bytes());state=json.loads(release.read_bytes())
            if 'pending' in state or policy['environment']!=env:
                raise ValueError('resolve the interrupted release or wrong environment before recovery')
            current=receiver['request'](policy,{'environment':env,**state['current']})
            image=current['image']
            rev=run(['docker','image','inspect','--format','{{index .Config.Labels "org.opencontainers.image.revision"}}',image],capture=True,deadline=deadline).strip()
            if rev!=current['revision']:raise ValueError('recovered release revision differs')
        else:
            image=(STATE/'demo-image-id').read_text().strip()
            if not re.fullmatch('sha256:[a-f0-9]{64}',image):raise ValueError('missing verified application image')
        run(example_cmd(env)+['up','-d','--no-build','--pull','never','--wait','--wait-timeout','120','example'],
            env={**os.environ,'RELEASE_IMAGE':image},deadline=deadline)


def start_stack(restore):
    deadline=time.monotonic()+(900 if FEATURES['vault'] else 240)
    opts=['--pull','never'] if restore else []
    def start(services):
        seconds=str(math.ceil(remaining(deadline)))
        run(BASE+['up','-d',*opts,'--wait','--wait-timeout',seconds,*services],deadline=deadline)

    run(BASE+['config','--quiet'],deadline=deadline)
    if not FEATURES.get('bull_board') and (STATE/'bull-board/owner').is_file():
        # Scope orphan cleanup to this template's own stateless board containers.
        for env in ('beta','prod'):
            ids=run(['docker','ps','-aq','--filter','label=io.zaip.template.service=bull-board',
                     '--filter','label=com.docker.compose.project='+PROJECT,
                     '--filter','label=com.docker.compose.service=bull-board-'+env],capture=True,deadline=deadline).split()
            if ids:
                run(['docker','rm','--force',*ids],deadline=deadline)
    if FEATURES['vault']:
        start(['infisical'])
    if FEATURES['queues']:
        queue_image(restore,deadline)
    start([])
    if restore and FEATURES['example']:
        resume_examples(deadline)


def beta_module():
    import runpy
    return runpy.run_path(str(ROOT/'beta_window.py'))


def bootstrap(action,beta_action=None):
    local_engine()
    node_file=ROOT/'pair-node.json'
    if node_file.is_file():
        import runpy
        gates=runpy.run_path(str(ROOT/'node.py'))
        if action in ('up','up-restored','demo','queue-test','tunnel-up'):
            gates['require_active']()
            os.environ['COMPOSE_PROFILES']='active'
        if action=='prepare' and json.loads(node_file.read_text())['initial_role']=='standby' and not STATE.is_dir():
            raise ValueError('standby requires the restored credential inventory from the active host')
    if not node_file.is_file():
        os.environ['COMPOSE_PROFILES']=''
    if action=='beta':
        helpers=beta_module()
        if beta_action=='on' and not node_file.is_file():
            ensure_runtime(allow_upgrade=True)
        print(json.dumps(helpers['operate'](beta_action,ROOT,CONFIG,run)))
        return
    ensure_runtime(allow_upgrade=action in ('prepare','up'))
    if action=='prepare':
        return
    if action in ('up','up-restored'):
        restore=action=='up-restored'
        if restore and not node_file.is_file():
            raise ValueError('restored activation requires a verified node grant')
        helpers=beta_module()
        reopen=False
        if not node_file.is_file() and helpers['known'](ROOT,CONFIG):
            reopen=helpers['window_open'](PROJECT)
            if not reopen:
                # Adopt previous always-running beta containers without deleting volumes.
                helpers['close_window'](ROOT,CONFIG)
        start_stack(restore)
        if reopen:
            helpers['operate']('on',ROOT,CONFIG,run)
        return
    if action=='demo':
        if not FEATURES['example']:raise ValueError('example is disabled')
        tag=PROJECT+'-example:local'
        run(['docker','build','--tag',tag,'example'])
        image_id=run(['docker','image','inspect','--format','{{.Id}}',tag],capture=True).strip()
        demo_env={**os.environ,'RELEASE_IMAGE':image_id}
        marker=STATE/'demo-image-id'
        expected={image_id}
        if marker.exists():expected.add(marker.read_text().strip())
        environments=['prod']
        if node_file.is_file() or beta_module()['window_open'](PROJECT):
            environments=['beta','prod']
            if not node_file.is_file():demo_env['COMPOSE_PROFILES']='beta'
        for e in environments:
            cid=run(example_cmd(e)+['ps','-aq','example'],env=demo_env,capture=True).strip()
            if cid and run(['docker','inspect','--format','{{.Image}}',cid],capture=True).strip() not in expected:
                raise ValueError('release already installed; demo would replace '+e)
        for e in environments:
            run(example_cmd(e)+['up','-d','--wait','--wait-timeout','90'],env=demo_env)
            check=('from pathlib import Path;import urllib.request as u,json;'
                   'key=Path("/run/secrets/api-token").read_text().strip();'
                   'r=u.urlopen(u.Request("http://127.0.0.1:8080/v1/example",headers={"Authorization":"Bearer "+key}),timeout=5);'
                   'assert json.load(r)=={"service":"core","environment":'+repr(e)+',"caller":"example"}')
            run(example_cmd(e)+['exec','-T','example','python3','-c',check],env=demo_env)
        write(STATE,'demo-image-id',image_id)
        return
    if action=='queue-test':
        if not FEATURES['queues']:raise ValueError('queues are disabled')
        if not node_file.is_file() and not beta_module()['window_open'](PROJECT):
            raise ValueError('open the beta window before testing its worker')
        run(BASE+['exec','-T','worker-beta','node','/app/queue.cjs','smoke'])
        return
    if action=='tunnel-up':
        tunnel=CONFIG['tunnel_id']
        if not tunnel:raise ValueError('configure a dedicated edge.tunnel_id before activating the tunnel')
        audit=ROOT/'security/proteger.py'
        if not audit.is_file():raise ValueError('install the security profile before enabling the public origin')
        receipt=json.loads(run(['python3','-IB',str(audit),'audit'],capture=True))
        checks=receipt['checks']
        ssh=checks.get('ssh') or {}
        if checks.get('managed_firewall') is not True or ssh.get('passwordauthentication')!='no' or ssh.get('permitrootlogin')!='no' or ssh.get('pubkeyauthentication')!='yes':
            raise ValueError('confirm the security profile and verify its SSH/firewall audit before enabling the public origin')
        path=STATE/'tunnel-token'
        if path.is_file():token=path.read_text().strip()
        else:token=getpass.getpass('Token do tÃƒÂºnel dedicado: ').strip()
        try:
            data=json.loads(base64.b64decode(token,validate=True))
            if str(UUID(data['t']))!=tunnel or not data.get('s'):raise ValueError()
        except (ValueError,KeyError,TypeError):
            raise ValueError('token does not match configured tunnel') from None
        if not path.is_file():write(STATE,'tunnel-token',token,0o444)
        run(BASE+['--profile','origin-tunnel','up','-d','--no-deps','origin-tunnel'])
        return
    if action=='monitor-timer':
        if not FEATURES['monitoring']:raise ValueError('monitoring is disabled')
        if os.geteuid()!=0 or not Path('/run/systemd/system').is_dir():
            raise ValueError('install timers as root on a systemd host')
        # Do not let a writable checkout become a root execution path.
        directories=[ROOT,*ROOT.parents]
        if (ROOT/'security').exists():directories.append(ROOT/'security')
        for directory in directories:
            st=directory.lstat()
            if not stat.S_ISDIR(st.st_mode) or st.st_uid!=0 or st.st_mode&0o022:
                raise ValueError('use a root-owned deployment path without group/other writes before installing a root timer')
        for file in (ROOT/'bootstrap.py', ROOT/'stack.json', ROOT/'security/proteger.py', ROOT/'metricas_filas.py',ROOT/'beta_window.py'):
            if not file.exists() and file.name=='proteger.py':continue
            st=file.lstat()
            if not stat.S_ISREG(st.st_mode) or st.st_uid!=0 or st.st_mode&0o022:
                raise ValueError('timer inputs must be root-owned regular files')
        if any(c in str(ROOT) for c in ['"',chr(10),chr(13),'%','\\','$']):raise ValueError('unsupported path for systemd')
        units=Path('/etc/systemd/system')
        for entry,period in [('metrics','OnBootSec=45s\nOnUnitActiveSec=60s'),('security-metrics','OnCalendar=daily\nPersistent=true')]:
            if entry=='security-metrics' and not (ROOT/'security/proteger.py').is_file():continue
            unit=PROJECT+'-vps-'+entry
            contents={
                '.service':'[Unit]\nDescription=Private stack '+entry+'\nAfter=docker.service\n[Service]\nType=oneshot\nExecStart=/usr/bin/python3 -IB "'+str(ROOT/'bootstrap.py')+'" '+entry+'\n',
                '.timer':'[Unit]\nDescription=Collect '+PROJECT+' '+entry+'\n[Timer]\n'+period+'\n[Install]\nWantedBy=timers.target\n'}
            for suffix,value in contents.items():
                target=units/(unit+suffix)
                if target.exists():
                    if target.is_symlink() or target.read_text()!=value:raise ValueError('existing unit conflict: '+unit+suffix)
                else:
                    with target.open('x') as unit_file:unit_file.write(value)
                    target.chmod(0o644)
            run(['systemctl','daemon-reload'])
            run(['systemctl','enable','--now',unit+'.timer'])
        return
    if action=='security-metrics':
        if not FEATURES['monitoring']:raise ValueError('monitoring is disabled')
        audit=ROOT/'security/proteger.py'
        receipt=json.loads(run(['python3','-IB',str(audit),'audit'],capture=True))
        if receipt.get('source')!='local-host' or not receipt.get('checks') or receipt['template_sha256']!=hashlib.sha256(audit.read_bytes()).hexdigest():
            raise ValueError('security audit receipt unavailable')
        stamp=dt.datetime.fromisoformat(receipt['observed_at']).timestamp()
        if not -30 <= time.time()-stamp < 300:raise ValueError('security audit receipt is stale')
        write(STATE,'security-audit.json',json.dumps(receipt))
        dest=STATE/'metrics'
        with tempfile.NamedTemporaryFile(dir=dest,mode='w',delete=False) as record:
            record.write(f'stack_security_audit_timestamp_seconds {int(stamp)}\n')
            os.fchmod(record.fileno(),0o644)
        os.replace(record.name,dest/'security.prom')
        return
    if action=='metrics':
        if not FEATURES['monitoring']:raise ValueError('monitoring is disabled')
        import shutil
        lines=[f'stack_disk_free_bytes{{volume="{nome}"}} {shutil.disk_usage(caminho).free}'
               for nome,caminho in [('sistema','/'),('stack',ROOT)]]
        if CONFIG['beta_mode'] == 'always-on-active':
            try:
                gates['require_active']()
                beta_expected = True
            except ValueError:
                beta_expected = False
        else:
            beta_expected = beta_module()['window_open'](PROJECT)
        beta_running = set(run(['docker','ps','--no-trunc','-q','--filter','label=io.zaip.stack.project='+PROJECT,
                                '--filter','label=io.zaip.stack.environment=beta'],capture=True).split())
        for prj in [PROJECT,PROJECT+'-example-beta',PROJECT+'-example-prod']:
            ids=run(['docker','ps','-aq','--filter','label=com.docker.compose.project='+prj],capture=True).split()
            if not ids:continue
            # Inspect just operational fields. Never collect environment variables.
            fmt='{{ index .Config.Labels "com.docker.compose.service" }}|{{.RestartCount}}|{{.State.Running}}|{{.Id}}'
            for row in run(['docker','inspect','--format',fmt,*ids],capture=True).splitlines():
                service,n,running,container_id=row.split('|')
                if not service.replace('-','').isalnum():continue
                if running == 'true' and (prj == PROJECT+'-example-beta' or (prj == PROJECT and service.endswith('-beta'))):
                    beta_running.add(container_id)
                lines.append(f'stack_container_restarts{{project="{prj}",service="{service}"}} {int(n)}')
        standby = not beta_expected and not beta_running
        lines.extend([
            f'stack_beta_expected {int(beta_expected)}',
            f'stack_beta_running_containers {len(beta_running)}',
            f'stack_beta_standby {int(standby)}',
            f'stack_beta_policy_timestamp_seconds {int(time.time())}',
        ])
        # Time a real HTTP request to the private Grafana health route.
        start=time.monotonic()
        import urllib.request
        try:
            with urllib.request.urlopen('http://127.0.0.1:13000/api/health',timeout=5) as response:
                up=int(json.load(response)['database']=='ok')
        except (OSError,ValueError,KeyError):
            up=0
        lines.extend([f'stack_probe_duration_seconds{{target="grafana"}} {time.monotonic()-start:.4f}',f'stack_probe_success{{target="grafana"}} {up}'])
        if FEATURES['queues']:
            import runpy
            coletar=runpy.run_path(str(ROOT/'metricas_filas.py'))['coletar']
            for ambiente, porta in [('beta',18101),('prod',18102)]:
                if ambiente == 'beta' and standby:
                    continue
                token=(STATE/(ambiente+'-panel-token')).read_text().strip()
                lines.extend(coletar(ambiente,porta,token))
        dest=STATE/'metrics'
        with tempfile.NamedTemporaryFile(dir=dest,mode='w',delete=False) as f:
            f.write('\n'.join(lines)+'\n');os.fchmod(f.fileno(),0o644)
        os.replace(f.name,dest/'runtime.prom')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['beta','prepare','up','up-restored','demo','queue-test','metrics','security-metrics','monitor-timer','tunnel-up'])
    parser.add_argument('operation',nargs='?',choices=['on','off','status','check-queues'])
    args=parser.parse_args()
    if (args.action=='beta')!=bool(args.operation):parser.error('use beta on, off, status or check-queues')
    os.umask(0o077)
    with (ROOT/'.bootstrap.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        bootstrap(args.action,args.operation)
