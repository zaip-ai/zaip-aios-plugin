"""Generate two independent node directories and an external controller kit offline."""
import argparse
import ipaddress
import json
from pathlib import Path
import re
import runpy
import sys

HERE=Path(__file__).resolve().parents[1]
SINGLE=HERE.parent/'instalar-stack-1-vps/scripts'
sys.path.insert(0,str(SINGLE))
from stack import VERSION, dump, render, settings
write_managed=runpy.run_path(str(SINGLE/'gerar.py'))['write_managed']


def hostname(value):
    if not isinstance(value,str):raise ValueError('missing host')
    try:return str(ipaddress.ip_address(value))
    except ValueError:pass
    if not re.fullmatch(r'(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]*',value):
        raise ValueError('invalid host')
    return value


def evaluate(config):
    if not isinstance(config,dict) or config.get('profile') != 'dual':
        raise ValueError('profile must be dual')
    policy=HERE.parent/'proteger-stack-2-vps/scripts/pair.py'
    try:
        runpy.run_path(str(policy))['profile'](config,'A')
    except RuntimeError as exc:
        raise ValueError(str(exc)) from exc
    _,project,_,_=settings({**config,'profile':'single'})
    nodes=config.get('nodes')
    if not isinstance(nodes,dict) or len(nodes)!=2:raise ValueError('two named nodes are required')
    active=config.get('active','A')
    if active not in nodes:raise ValueError('initial active node must be in nodes')
    minimum=config.get('minimum',{'vcpu':2,'memory_gib':2,'disk_gib':8})
    if set(minimum)!={'vcpu','memory_gib','disk_gib'} or any(type(n) is not int or n<1 for n in minimum.values()):
        raise ValueError('invalid minimum capacity')
    endpoints=set();private=set()
    for node,v in nodes.items():
        if not re.fullmatch('[A-Za-z][A-Za-z0-9-]{0,23}',node) or not isinstance(v,dict):raise ValueError('invalid node identity')
        host=hostname(v.get('host'));port=v.get('ssh_port',22)
        if not re.fullmatch(r'[a-z_][a-z0-9_-]{0,29}',v.get('ssh_user','')) or v['ssh_user']=='root':
            raise ValueError('each node requires a named SSH user')
        if type(port)!=int or not 1<=port<=65535:raise ValueError('invalid SSH port')
        ip=ipaddress.ip_address(v['private_ip'])
        if ip.is_loopback or ip.is_unspecified or not ip.is_private:raise ValueError('private point-to-point address required')
        if (host,port) in endpoints or ip in private:raise ValueError('nodes need distinct SSH endpoints and private IPs')
        endpoints.add((host,port));private.add(ip)
        for k,n in minimum.items():
            if type(v.get(k))!=int or v[k]<n:raise ValueError(node+' capacity below required '+k)
    return project,nodes,active,minimum


def files_for(config):
    project,nodes,active,minimum=evaluate(config)
    base={**config,'profile':'single'}
    shared=render(base,topology='dual')
    files={}
    common_prefixes=('edge/','supabase/','monitoring/external/')
    for name,data in shared.items():
        if name.startswith(common_prefixes):files[name]=data
    ssh=[]
    for node,v in sorted(nodes.items()):
        prefix='nodes/'+node+'/'
        for name,data in shared.items():
            if name.startswith(common_prefixes):continue
            if name=='compose.json' or name.endswith('/example/compose.json'):
                model=json.loads(data)
                for service in model['services'].values():
                    service['restart']='no'
                    if service.get('profiles') in (None,['beta']):service['profiles']=['active']
                data=dump(model)
            if name=='deploy/receber_release.py':
                files[prefix+'deploy/_receiver_impl.py']=data
                data=(HERE/'assets/release_guard.py').read_bytes()
            if name=='stack.json':data=dump({**json.loads(data),'profile':'dual','beta_mode':'always-on-active','node':node})
            if name=='.gitignore':data+=b'.node-state/\n'
            files[prefix+name]=data
        role='active' if node==active else 'standby'
        files[prefix+'pair-node.json']=dump({'version':1,'stack':project,'node':node,'initial_role':role,'minimum':minimum,
                                            'authority_signers':'/etc/stack-pair/'+project+'/authority.allowed_signers'})
        files[prefix+'node.py']=(HERE/'assets/node.py').read_bytes()
        files[prefix+'PAIR.md']=(HERE/'assets/PAIR.md').read_bytes()
        ssh+=['Host '+project+'-'+node,'    HostName '+v['host'],'    Port '+str(v.get('ssh_port',22)),'    User '+v['ssh_user'],
              '    IdentityFile ~/.ssh/'+project+'-'+node+'-ops','    IdentitiesOnly yes','    BatchMode yes',
              '    StrictHostKeyChecking yes','    UserKnownHostsFile ~/.ssh/'+project+'-'+node+'-known-hosts','']
        security=HERE.parent/'proteger-stack-2-vps/scripts'
        if security.is_dir():
            for p in security.glob('*.py'):files[prefix+'security/pair/'+p.name]=p.read_bytes()
        fields=('host','ssh_user','ssh_port','private_ip','tunnel_endpoint','external_interface','underlay_interface','private_ipv6','wireguard_public_key')
        files[prefix+'security/pair/pair-security.json']=dump({'profile':'dual','project':project,'active':active,'nodes':{
            k:{f:val[f] for f in fields if f in val} for k,val in nodes.items()},'pair_security':config.get('pair_security',{})})
    files['controller/ssh.config']=('\n'.join(ssh)+'\n').encode()
    files['controller/placement.json']=dump({'profile':'dual','stack':project,'nodes':list(sorted(nodes)),'initial_active':active,'minimum':minimum,
        'status':'inventory_only','replication':'encrypted recovery point','automatic_promotion':False})
    promotion=HERE.parent/'promover-vps-de-contingencia'
    for folder in ('scripts','assets'):
        for source in sorted((promotion/folder).rglob('*')):
            if source.is_file() and '__pycache__' not in source.parts:
                files['controller/'+source.relative_to(promotion).as_posix()]=source.read_bytes()
    guide=(HERE/'assets/CONTROLLER.md').read_bytes()
    # The generated controller keeps a local copy of the promotion contract.
    files['controller/README.md']=guide.replace(b'(../../promover-vps-de-contingencia/assets/CONTRATO.md)', b'(assets/CONTRATO.md)')
    files['controller/sign-grant.py']=(HERE/'assets/sign-grant.py').read_bytes()
    files['OPERACAO.md']=(HERE/'assets/PAIR.md').read_bytes()
    return files


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('config',type=Path);cli.add_argument('destination',type=Path)
    args=cli.parse_args()
    try:
        config=json.loads(args.config.read_text(encoding='utf-8-sig'))
        result=write_managed(args.destination,files_for(config),{**config,'profile':'single'},'.vps-pair-manifest.json')
    except (ValueError,KeyError,TypeError,OSError) as e:cli.exit(2,'generation failed: '+str(e)+'\n')
    print(json.dumps({'templateVersion':VERSION,'written':len(result['write']),'removed':len(result['remove'])}))


if __name__=='__main__':main()
