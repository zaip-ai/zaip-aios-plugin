"""Render the single-node templates. Runtime bootstrap is an explicit separate command."""
import hashlib
from functools import lru_cache
import json
from pathlib import Path
import re
import runpy
from uuid import UUID

HERE = Path(__file__).resolve().parents[1]
ASSETS = HERE / 'assets'
ENVIRONMENTS = ('beta','prod')
VERSION = '3.8.2'
BOARD_IMAGE_VERSION = '3.8.1'
WORKER_IMAGE_VERSION = '3.8.0'
PIN = re.compile(r'[a-z0-9][a-z0-9./:_-]*@sha256:[0-9a-f]{64}')
DOMAIN = re.compile(r'(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z](?:[a-z0-9-]{0,61}[a-z0-9])?')


def dump(obj):
    return (json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode()


def settings(config):
    if not isinstance(config,dict) or config.get('profile') != 'single':
        raise ValueError('profile must be single')
    domain = config.get('domain')
    if not isinstance(domain,str) or not DOMAIN.fullmatch(domain):
        raise ValueError('domain must be a lowercase fully qualified DNS name')
    project = config.get('project','stack-'+hashlib.sha256(domain.encode()).hexdigest()[:10])
    if not isinstance(project,str) or not re.fullmatch(r'[a-z][a-z0-9-]{1,28}[a-z0-9]',project):
        raise ValueError('invalid Compose project name')
    features = {'example':True,'monitoring':True,'vault':True,'queues':True,'cadvisor':False,'bull_board':True}
    selected = config.get('features',{})
    if not isinstance(selected,dict) or set(selected)-features.keys() or any(type(v) is not bool for v in selected.values()):
        raise ValueError('unknown or invalid feature')
    features.update(selected)
    features['bull_board']=selected.get('bull_board',features['queues'])
    if features['bull_board'] and not features['queues']:
        raise ValueError('bull_board requires queues')
    if features['cadvisor'] and not features['monitoring']:
        raise ValueError('cadvisor needs monitoring')
    images = json.loads((ASSETS/'images.json').read_text())
    overrides = config.get('images',{})
    if not isinstance(overrides,dict) or set(overrides)-images.keys():
        raise ValueError('unknown image override')
    images.update(overrides)
    if any(not isinstance(v,str) or not PIN.fullmatch(v) for v in images.values()):
        raise ValueError('images require an immutable SHA-256 digest')
    return domain,project,features,images


def service(image, networks, **options):
    return {'image':image,'restart':'unless-stopped','security_opt':['no-new-privileges:true'],
            'pids_limit':256,'networks':networks,**options}


def health():
    return {'test':['CMD','python3','-c','import urllib.request; urllib.request.urlopen("http://127.0.0.1:8080/healthz",timeout=5)'],
            'interval':'20s','timeout':'15s','retries':5,'start_period':'45s'}


def monitoring(images, services, files, features):
    services['prometheus']=service(images['prometheus'],['metrics'],command=['--config.file=/etc/prometheus/prometheus.yml','--storage.tsdb.path=/prometheus','--storage.tsdb.retention.time=15d'],
        volumes=['./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml:ro','prometheus-data:/prometheus'],read_only=True,cap_drop=['ALL'])
    services['node-exporter']=service(images['node_exporter'],['metrics'],command=['--path.procfs=/host/proc','--path.sysfs=/host/sys','--collector.disable-defaults','--collector.cpu','--collector.meminfo','--collector.time','--collector.textfile','--collector.textfile.directory=/textfile'],
        volumes=['/proc:/host/proc:ro','/sys:/host/sys:ro','./.runtime/metrics:/textfile:ro'],read_only=True,cap_drop=['ALL'])
    services['grafana']=service(images['grafana'],['metrics'],ports=['127.0.0.1:13000:3000'],
        environment={'GF_AUTH_ANONYMOUS_ENABLED':'false','GF_USERS_ALLOW_SIGN_UP':'false','GF_SECURITY_ADMIN_PASSWORD__FILE':'/run/secrets/password','GF_PLUGINS_PREINSTALL_DISABLED':'true'},
        volumes=['grafana-data:/var/lib/grafana','./.runtime/grafana-password:/run/secrets/password:ro','./monitoring/provisioning:/etc/grafana/provisioning:ro','./monitoring/dashboards:/etc/stack-dashboards:ro'],cap_drop=['ALL'])
    services['kuma']=service(images['kuma'],['metrics'],ports=['127.0.0.1:13001:3001'],volumes=['kuma-data:/app/data'])
    scrape=[{'job_name':n,'static_configs':[{'targets':[target]}]} for n,target in [('host','node-exporter:9100'),('prometheus','localhost:9090')]]
    if features['cadvisor']:
        services['cadvisor']=service(images['cadvisor'],['metrics'],command=['--store_container_labels=false','--docker_only=false'],
            volumes=['/sys:/sys:ro'],read_only=True,cap_drop=['ALL'])
        scrape.append({'job_name':'cgroups','static_configs':[{'targets':['cadvisor:8080']}]})
    if features['queues']:
        for e in ENVIRONMENTS:
            name='redis-exporter-'+e
            services[name]=service(images['redis_exporter'],['metrics','queue-'+e],
                env_file=['./.runtime/'+e+'-exporter.env'],environment={'REDIS_ADDR':'redis://queue:6379','REDIS_USER':'observer'},read_only=True,cap_drop=['ALL'])
            scrape.append({'job_name':name,'static_configs':[{'targets':[name+':9121'],'labels':{'environment':e}}]})
    files['monitoring/prometheus.yml']=dump({'global':{'scrape_interval':'30s'},'scrape_configs':scrape})
    files['monitoring/provisioning/datasources/prometheus.yml']=dump({'apiVersion':1,'datasources':[{'name':'Prometheus','uid':'stack-prom','type':'prometheus','url':'http://prometheus:9090','access':'proxy','isDefault':True,'editable':False}]})
    files['monitoring/provisioning/dashboards/default.yml']=dump({'apiVersion':1,'providers':[{'name':'Stack','type':'file','options':{'path':'/etc/stack-dashboards'}}]})
    files['metricas_filas.py']=(HERE.parent/'monitorar-infraestrutura/scripts/metricas_filas.py').read_bytes()
    fresh_standby = '(stack_beta_standby == 1) and on(instance) (time() - stack_beta_policy_timestamp_seconds < 180)'
    expected_targets = 'up unless (up{job="redis-exporter-beta"} and on() (' + fresh_standby + '))'
    queries=[('Alvos de coleta esperados',expected_targets),('CPU em uso (%)','100 * (1-avg by(instance)(rate(node_cpu_seconds_total{mode="idle"}[5m])))'),
             ('Espaço livre no host','stack_disk_free_bytes'),
             ('Memória disponível','node_memory_MemAvailable_bytes'),('Idade da coleta de segurança','time()-stack_security_audit_timestamp_seconds'),
             ('Reinícios por serviço','stack_container_restarts'),('Latência da sonda local','stack_probe_duration_seconds')]
    if features['queues']:
        queries += [('Redis por ambiente','redis_up'),('Clientes da fila','redis_connected_clients'),
                    ('Jobs por ambiente e estado','stack_bullmq_jobs'),('Coleta dos painéis de fila','stack_bullmq_scrape_success')]
    queries += [('Beta esperado ativo (1 = sim)', 'stack_beta_expected and on(instance) (time() - stack_beta_policy_timestamp_seconds < 180)'),
                ('Contêineres beta em execução', 'stack_beta_running_containers and on(instance) (time() - stack_beta_policy_timestamp_seconds < 180)')]
    panels=[{'id':i+1,'title':title,'type':'timeseries','gridPos':{'x':12*(i%2),'y':8*(i//2),'w':12,'h':8},
             'datasource':{'type':'prometheus','uid':'stack-prom'},'targets':[{'refId':'A','expr':expr}]} for i,(title,expr) in enumerate(queries)]
    files['monitoring/dashboards/infra.json']=dump({'uid':'stack-overview','title':'Operação da VPS','schemaVersion':39,'refresh':'30s','panels':panels})


def add_vault(images, services, host):
    services['vault-db']=service(images['postgres'],['vault'],environment={'POSTGRES_USER':'vault','POSTGRES_DB':'vault','POSTGRES_PASSWORD_FILE':'/run/secrets/pg'},
        volumes=['vault-db:/var/lib/postgresql/data','./.runtime/vault-pg:/run/secrets/pg:ro'],
        healthcheck={'test':['CMD','pg_isready','-U','vault','-d','vault'],'interval':'10s','timeout':'4s','retries':6})
    services['vault-redis']=service(images['redis'],['vault'],command=['redis-server','/run/redis.conf'],
        volumes=['vault-redis:/data','./.runtime/vault-redis.conf:/run/redis.conf:ro'])
    services['infisical']=service(images['vault'],['vault'],ports=['127.0.0.1:18080:8080'],env_file=['./.runtime/vault.env'],
        healthcheck={'test':['CMD','node','-e',
            'fetch("http://127.0.0.1:8080/api/status",{signal:AbortSignal.timeout(5000)}).then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))'],
            'start_period':'900s','interval':'20s','timeout':'15s','retries':3},
        environment={'SITE_URL':'https://'+host,'TELEMETRY_ENABLED':'false'},depends_on={'vault-db':{'condition':'service_healthy'},'vault-redis':{'condition':'service_started'}})


def add_queue(e,project,images,services):
    net='queue-'+e
    services[net]=service(images['redis'],{net:{'aliases':['queue']}},command=['redis-server','/run/queue.conf'],
        volumes=[net+'-data:/data','./.runtime/'+e+'-queue.conf:/run/queue.conf:ro'])
    worker_image=project+'-bullmq:'+WORKER_IMAGE_VERSION
    env={'STACK_ENV':e,'REDIS_HOST':'queue','REDIS_PORT':'6379',
         'REDIS_USERNAME':'worker','REDIS_PASSWORD_FILE':'/run/secrets/queue-token'}
    services['worker-'+e]=service(worker_image,[net],user='1000:1000',read_only=True,cap_drop=['ALL'],pull_policy='never',
        environment=env,volumes=['./.runtime/'+e+'-queue-token:/run/secrets/queue-token:ro'],depends_on=[net],
        healthcheck={'test':['CMD','node','/app/queue.cjs','health'],'interval':'15s','timeout':'5s','retries':6})
    services['queue-panel-'+e]=service(worker_image,[net],user='1000:1000',read_only=True,cap_drop=['ALL'],pull_policy='never',
        command=['dashboard'],environment={**env,'REDIS_USERNAME':'viewer','PANEL_TOKEN_FILE':'/run/secrets/panel-token'},
        ports=['127.0.0.1:'+('18101' if e=='beta' else '18102')+':8081'],
        volumes=['./.runtime/'+e+'-queue-viewer:/run/secrets/queue-token:ro','./.runtime/'+e+'-panel-token:/run/secrets/panel-token:ro'],
        depends_on=[net])


@lru_cache(maxsize=1)
def beta_helpers():
    return runpy.run_path(str(ASSETS/'beta_window.py'))


def apply_capacity(svc,name,project,topology):
    role,_,env=name.rpartition('-')
    if env in ENVIRONMENTS:
        svc.setdefault('labels',{}).update({'io.zaip.stack.environment':env,'io.zaip.stack.project':project})
    if topology=='dual':return
    base_limits={'grafana':('1g',0.5),'prometheus':('512m',0.5),'node-exporter':('128m',0.25),
                 'kuma':('384m',0.5)}
    if name in base_limits:
        memory,cpu=base_limits[name]
        svc.update(mem_limit=memory,cpus=cpu,pids_limit=128)
    if env not in ENVIRONMENTS:return
    if env=='beta':
        svc.update(profiles=['beta'],restart='no',cgroup_parent=beta_helpers()['slice_name'](project))
    if role in ('core','worker','example'):
        if env=='prod':
            # A CFS ceiling of four CPUs also works on two-vCPU hosts. NanoCPUs=4 does not.
            svc.update(cpu_period=100000,cpu_quota=400000)
        else:
            svc['cpus']=0.75 if role=='worker' else 1
        svc['mem_limit']={'core':'768m','example':'256m','worker':'384m'}[role]
    if role=='worker':svc['memswap_limit']='768m'
    if role=='queue':svc.update(mem_limit='480m',memswap_limit='960m')
    if role=='bull-board':svc.update(mem_limit='192m',cpus=0.5,pids_limit=96)


def add_example(e,project,images,services,files,topology):
    net='core-'+e
    services[net]=service(images['python'],{net:{'aliases':['core']}},user='65532:65532',read_only=True,cap_drop=['ALL'],healthcheck=health(),
        environment={'APP_ENV':e,'APP_ROLE':'core'},command=['python3','-IB','/app/app.py'],volumes=['./example/app.py:/app/app.py:ro','./.runtime/'+e+'-core-token:/run/secrets/core-token:ro'])
    target=service('${RELEASE_IMAGE:?supply the tested image}',{'ingress':{'aliases':['example-'+e]},'core':{}},
        user='65532:65532',read_only=True,cap_drop=['ALL'],healthcheck=health(),environment={'APP_ENV':e,'APP_ROLE':'example'},
        volumes=['../../../.runtime/'+e+'-core-token:/run/secrets/core-token:ro','../../../.runtime/'+e+'-api-token:/run/secrets/api-token:ro'])
    apply_capacity(target,'example-'+e,project,topology)
    files['deploy/'+e+'/example/compose.json']=dump({'name':project+'-example-'+e,'services':{'example':target},'networks':{
        n:{'external':True,'name':project+'-'+e+'-'+n} for n in ('ingress','core')}})


def board_channels(config):
    board=config.get('bull_board',{})
    if not isinstance(board,dict) or set(board)-{'queues'}:
        raise ValueError('invalid bull_board settings')
    channels=board.get('queues',{})
    if not isinstance(channels,dict) or set(channels)-set(ENVIRONMENTS):
        raise ValueError('bull_board.queues accepts beta and prod')
    result={}
    for env in ENVIRONMENTS:
        names=channels.get(env,['stack-demo'])
        if not isinstance(names,list) or not 1<=len(names)<=16 or any(
                not isinstance(n,str) or not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,63}',n) for n in names):
            raise ValueError('bull_board.queues.'+env+' requires 1–16 valid queue names')
        names=sorted(set(names))
        digest=hashlib.sha256(','.join(names).encode()).hexdigest()
        result[env]={'queues':names,'acl':env+'-'+digest+'.conf'}
    return result


def add_boards(project,services,networks,files,routers,upstreams,role,tunnel,channels):
    assets=HERE.parent/'configurar-bull-board/assets/bull-board'
    for name in ('Dockerfile','package.json','package-lock.json','server.cjs'):
        files['queues/bull-board/'+name]=(assets/name).read_bytes()
    for env in ENVIRONMENTS:
        queue='queue-'+env
        name='bull-board-'+env
        ingress='board-ingress-'+env
        networks[ingress]={'internal':True}
        # A separate Redis config fragment survives upgrades without rewriting operator ACLs.
        services[queue]['command']+=['--include','/run/board-redis.conf']
        services[queue]['volumes'].append('./.runtime/bull-board/'+channels[env]['acl']+':/run/board-redis.conf:ro')
        services[name]=service(project+'-bull-board:'+BOARD_IMAGE_VERSION,[queue,ingress],pull_policy='never',
            user='1000:1000',read_only=True,cap_drop=['ALL'],depends_on=[queue],
            labels={'io.zaip.template.service':'bull-board'},
            environment={'STACK_ENV':env,'BOARD_QUEUES':','.join(channels[env]['queues']),'REDIS_HOST':'queue',
                         'REDIS_USERNAME':'board','REDIS_PASSWORD_FILE':'/run/secrets/board-redis',
                         'PANEL_TOKEN_FILE':'/run/secrets/panel-token','PORT':'8080'},
            volumes=['./.runtime/bull-board/'+env+'.token:/run/secrets/board-redis:ro',
                     './.runtime/'+env+'-panel-token:/run/secrets/panel-token:ro'],
            healthcheck={'test':['CMD','node','-e',
                'const p=require("fs").readFileSync(process.env.PANEL_TOKEN_FILE,"utf8").trim();'
                'fetch("http://127.0.0.1:8080/"+process.env.STACK_ENV+"/healthz",{headers:{Authorization:"Basic "+'
                'Buffer.from("operator:"+p).toString("base64")},signal:AbortSignal.timeout(5000)})'
                '.then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))'],
                         'interval':'30s','timeout':'15s','retries':4,'start_period':'30s'})
        if not role or not role['manage']:
            continue
        services['traefik']['networks'].append(ingress)
        paths=['Path(`/'+env+'`)','PathPrefix(`/'+env+'/`)']
        if env=='prod':paths.append('Path(`/`)')
        rule='Host(`'+role['host']+'`) && ('+' || '.join(paths)+')'
        upstreams[name]={'loadBalancer':{'servers':[{'url':'http://'+name+':8080'}]}}
        routers[name]={'rule':rule,'entryPoints':['websecure'],'tls':{},'service':name}
        if tunnel:
            routers[name+'-tunnel']={'rule':rule,'entryPoints':['tunnel'],'service':name}


def build_single(config,edge_roles=None,topology='single'):
    domain,project,features,images=settings(config)
    hosts=config.get('edge',{}).get('hosts',{})
    api=hosts.get('api','api.'+domain)
    app=hosts.get('app','app.'+domain)
    vault=hosts.get('infisical','secrets.'+domain)
    for host in (api,app,vault):
        if not isinstance(host,str) or not DOMAIN.fullmatch(host) or (host!=domain and not host.endswith('.'+domain)):
            raise ValueError('invalid service hostname')
    files={}
    services={}
    networks={'edge':{'internal':True}}
    services['traefik']=service(images['traefik'],['edge'],user='65532:65532',read_only=True,cap_drop=['ALL'],
        command=['--entrypoints.websecure.address=:8443','--providers.file.directory=/etc/traefik/rules','--providers.file.watch=true','--api.dashboard=false','--ping=true','--entrypoints.traefik.address=:8080'],
        ports=['127.0.0.1:18443:8443'],volumes=['./ingress:/etc/traefik/rules:ro'])
    routers={}; ingress_services={}
    if features['example']:
        files['example/app.py']=(ASSETS/'example/app.py').read_bytes()
        pipeline=HERE.parent/'preparar-pipeline-github'
        for source,dest in [('assets/vps-release.yml','example/.github/workflows/release.yml'),
                            ('assets/qualificar-imagem-example.sh','example/.github/scripts/qualificar-imagem'),
                            ('scripts/receber_release.py','deploy/receber_release.py'),
                            ('scripts/preparar_conta_release.py','deploy/preparar_conta_release.py'),
                            ('references/release-vps.md','deploy/release-vps.md')]:
            files[dest]=(pipeline/source).read_bytes()

        callback=HERE.parent/'integrar-apis-webhooks/assets/callback-beta.mjs'
        if callback.is_file():files['examples/webhooks/callback-beta.mjs']=callback.read_bytes()
        files['example/Dockerfile']=(ASSETS/'example/Dockerfile.in').read_text().replace('{{PYTHON_IMAGE}}',images['python']).encode()
        for e in ENVIRONMENTS:
            for n in ('ingress','core'):
                networks[n+'-'+e]={'name':project+'-'+e+'-'+n,'internal':True}
            services['traefik']['networks'].append('ingress-'+e)
            add_example(e,project,images,services,files,topology)
        routers['example']={'rule':'Host(`'+api+'`) && Path(`/v1/example`) && Method(`GET`)','entryPoints':['websecure'],'tls':{},'service':'example'}
        ingress_services['example']={'loadBalancer':{'servers':[{'url':'http://example-prod:8080'}]}}
    tunnel_id=config.get('edge',{}).get('tunnel_id')
    if tunnel_id:
        if str(UUID(tunnel_id))!=tunnel_id:raise ValueError('edge.tunnel_id must be a canonical tunnel UUID')
        networks['tunnel']={'internal':True}
        networks['tunnel-egress']={}
        services['traefik']['networks'].append('tunnel')
        services['traefik']['command'].append('--entrypoints.tunnel.address=:8081')
        if features['example']:
            routers['example-tunnel']={k:v for k,v in routers['example'].items() if k!='tls'}
            routers['example-tunnel']['entryPoints']=['tunnel']
        services['origin-tunnel']=service(images['cloudflared'],['tunnel','tunnel-egress'],user='65532:65532',read_only=True,
            cap_drop=['ALL'],profiles=['origin-tunnel'],command=['tunnel','--no-autoupdate','run','--token-file','/run/secrets/tunnel-token'],
            volumes=['./.runtime/tunnel-token:/run/secrets/tunnel-token:ro'])
    if features['vault']:
        networks['vault']={'internal':True}
        add_vault(images,services,vault)
    if features['queues']:
        bullmq=HERE.parent/'processar-filas/assets/bullmq'
        for name in ('Dockerfile','package.json','package-lock.json','queue.cjs'):
            files['queues/bullmq/'+name]=(bullmq/name).read_bytes()
        for e in ENVIRONMENTS:
            networks['queue-'+e]={'internal':True}
            add_queue(e,project,images,services)
    channels=board_channels(config)
    if features['bull_board']:
        add_boards(project,services,networks,files,routers,ingress_services,(edge_roles or {}).get('bull_board'),tunnel_id,channels)
    files['ingress/routes.yml']=dump({'http':{'routers':routers,'services':ingress_services}})
    if features['monitoring']:
        networks['metrics']={'internal':True}
        monitoring(images,services,files,features)
        probe=HERE.parent/'monitorar-infraestrutura/assets/sonda-externa'
        if probe.is_dir():
            files['monitoring/external/worker.mjs']=(probe/'worker.mjs').read_bytes()
            worker=json.loads((probe/'wrangler.example.jsonc').read_bytes())
            endpoints=[{'url':'https://'+app+'/','status':200}]
            if features['example']:endpoints.append({'url':'https://'+api+'/v1/example','status':401})
            worker['name']=project+'-availability'
            worker['vars'].update(DOMAIN=domain,ENDPOINTS=json.dumps(endpoints))
            files['monitoring/external/wrangler.example.jsonc']=dump(worker)

    # Docker suppresses published ports on internal-only bridges. Give each
    # listener its own host bridge, with no masquerade or inter-container traffic.
    for name, svc in services.items():
        if not svc.get('ports'):
            continue
        bridge='host-'+name
        networks[bridge]={'driver':'bridge','driver_opts':{
            'com.docker.network.bridge.enable_ip_masquerade':'false',
            'com.docker.network.bridge.enable_icc':'false'}}
        if isinstance(svc['networks'],list):
            svc['networks'].append(bridge)
        else:
            svc['networks'][bridge]={}

    beta=beta_helpers()
    unit=beta['slice_name'](project)
    capacity={'beta_slice':unit,'beta_cpu_quota_percent':100,'beta_cpu_weight':20,
              'beta_memory_high_bytes':1610612736,'beta_memory_max_bytes':2147483648,'production_app_cpu_max':4}
    if topology=='single':
        files['systemd/'+unit]=beta['SLICE_UNIT'].encode()
    else:
        capacity={'policy':'active-standby','minimum':config.get('minimum',{'vcpu':2,'memory_gib':2,'disk_gib':8})}
    for name,svc in services.items():apply_capacity(svc,name,project,topology)
    files['beta_window.py']=(ASSETS/'beta_window.py').read_bytes()
    volumes={v.split(':')[0]:{} for srv in services.values() for v in srv.get('volumes',[]) if not v.startswith(('/','.'))}
    files['compose.json']=dump({'name':project,'services':services,'networks':networks,'volumes':volumes})
    files['stack.json']=dump({'profile':'single','beta_mode':'on-demand','capacity':capacity,'boardImage':project+'-bull-board:'+BOARD_IMAGE_VERSION,'templateVersion':VERSION,'bullBoard':channels if features['bull_board'] else {},'workerImage':project+'-bullmq:'+WORKER_IMAGE_VERSION,'project':project,'domain':domain,'features':features,'tunnel_id':tunnel_id})
    files['bootstrap.py']=(ASSETS/'bootstrap.py').read_bytes()
    files['OPERACAO.md']=(ASSETS/'OPERACAO.md').read_bytes()
    files['.gitignore']=b'.runtime/\n.bootstrap.lock\n.stack-stage-*/\n.env\n*.tfstate*\n.terraform/\n'
    return files


def render(config,topology='single'):
    files={}
    edge_roles={}
    for slug,prefix in [('configurar-dominios-da-stack','edge'),('configurar-supabase-por-ambiente','supabase')]:
        adapter=HERE.parent/slug/'scripts/render.py'
        if adapter.is_file():
            module = runpy.run_path(str(adapter))
            rendered=module['render'](config)
            if prefix=='edge':edge_roles=json.loads(rendered['map.json'])['hosts']
            for path,data in rendered.items():
                files[prefix+'/'+str(path)] = data.encode() if isinstance(data,str) else data
    files.update(build_single(config,edge_roles,topology))
    security=HERE.parent/'proteger-stack-1-vps/scripts'
    if security.is_dir():
        for path in security.rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc':
                files['security/'+path.relative_to(security).as_posix()] = path.read_bytes()
    recovery=HERE.parent/'ensaiar-restauracao-da-stack/assets/recovery'
    if recovery.is_dir():
        for path in recovery.rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc':
                files['recovery/'+path.relative_to(recovery).as_posix()] = path.read_bytes()
    return files
