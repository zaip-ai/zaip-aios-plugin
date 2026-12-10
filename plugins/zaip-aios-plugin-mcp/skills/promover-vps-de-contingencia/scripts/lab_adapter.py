"""Synthetic failover laboratory. Only disposable state belongs here."""
import argparse
from contextlib import closing
import hashlib
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import time


def need(ok):
    if not ok:
        raise ValueError('Condição obrigatória do laboratório não confirmada')


def encode(value):
    return json.dumps(value, separators=(',', ':'), sort_keys=True).encode()


def sha(value):
    return 'sha256:' + hashlib.sha256(value).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def work_node(file, cmd, args):
    with closing(sqlite3.connect(file)) as db, db:
        db.execute('PRAGMA synchronous=EXTRA')
        db.execute('create table if not exists meta (id integer primary key, payload text not null)')
        db.execute('create table if not exists effects (id text primary key, callback integer not null, queue integer not null)')
        row = db.execute('select payload from meta where id=1').fetchone()
        meta = json.loads(row[0]) if row else {'mode':'quarantine','epoch':0,'data_verified':False}
        boot_file = Path('/proc/sys/kernel/random/boot_id')
        boot = boot_file.read_text().strip() if boot_file.is_file() else None
        rebooted = bool(boot and row and meta.get('boot_id') != boot)
        if rebooted:
            meta['mode'] = 'quarantine'
        if cmd in ('init','restore'):
            need(cmd != 'init' or not row)
            need(cmd != 'restore' or meta['mode'] != 'active')
            db.execute('delete from effects')
            meta = args['meta']
            db.executemany('insert into effects values (?,1,1)', [(x,) for x in args['events']])
        elif cmd == 'activate':
            need(meta['mode'] == 'restored' and meta['epoch'] == args['epoch'])
            meta['mode'] = 'active'
        elif cmd == 'boot':
            meta['mode'] = 'quarantine'
        elif cmd == 'deliver':
            need(meta['mode'] == 'active' and meta['epoch'] == args['epoch'])
            db.executemany('insert or ignore into effects values (?,1,1)', [(x,) for x in args['events']])
        else:
            need(cmd == 'observe')
        if cmd != 'observe' or rebooted:
            meta['boot_id'] = boot
            db.execute('insert or replace into meta values (1,?)', (json.dumps(meta),))
        events = dict((key,[w,q]) for key,w,q in db.execute('select id,callback,queue from effects order by id'))
    if cmd == 'init' and os.name == 'posix':
        # Persist the directory entry as well as SQLite's committed pages.
        fd = os.open(file.parent, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    return {**meta,'events':events}


def proc(cmd, payload=None):
    run = subprocess.run(cmd, input=encode(payload) if payload is not None else None,
                         capture_output=True, timeout=70)
    need(run.returncode == 0)
    return json.loads(run.stdout)


class Lab:
    def __init__(self, root):
        self.root = root.resolve()
        self.vm = read(root/'vm.json') if (root/'vm.json').is_file() else None

    def node(self, name, cmd, **values):
        need(name in ('A','B'))
        if self.vm is None:
            return work_node(self.root/(name+'.sqlite'),cmd,values)
        peer=self.vm['nodes'][name]
        need(re.fullmatch(r'[A-Za-z0-9_-]+',peer['alias']))
        return proc(['ssh','-F',peer['ssh_config'],'-o','BatchMode=yes','-o','StrictHostKeyChecking=yes',
                     peer['alias'],'python3 ~/.local/share/zaip-failover-lab/lab_adapter.py guest'],
                    {'action':cmd,'args':values})

    def hypervisor(self, node, cmd):
        need(self.vm is not None and node in ('A','B') and cmd in ('hold','status'))
        result=proc([sys.executable,self.vm['supervisor'],'node-'+node.lower(),cmd])
        need(result['node'] == 'node-'+node.lower())
        return result

    def effective_fence(self,s):
        f=s['authority']['fence']
        if not f:
            return None
        name=f['node']
        if self.vm and name not in s.get('policy_fences',[]):
            actual=self.hypervisor(name,'status')
            return {**f,'mode':'powered_off','power':actual['power'],'restart_locked':actual['restart_locked']}
        return {**f,'mode':'isolated',**dict.fromkeys(
            ('writes_denied','consumers_denied','callbacks_denied','survives_reboot'), s['hold'][name])}

    def positively_fenced(self,s):
        f=self.effective_fence(s)
        return f and (f.get('power') == 'off' and f.get('restart_locked') is True or
                      all(f.get(k) is True for k in ('writes_denied','consumers_denied','callbacks_denied','survives_reboot')))

    def dispatch(self,s,r):
        role, act = r['role'],r['action']
        op,source,target,epoch = (r[k] for k in ('operation','source','target','epoch'))
        a,edge,args = s['authority'],s['edge'],r['args']
        need({source,target} == {'A','B'} and s['stack'] == r['stack'])
        def pending():
            need(a['pending'] == op and a['epoch'] == epoch and a['release_locked'])
        def writer():
            pending()
            need(a['owner'] == target and self.positively_fenced(s) and not s['hold'][target])
        if (role,act) == ('authority','observe'):
            return {**a,'fence':self.effective_fence(s)}
        if (role,act) == ('authority','claim'):
            if a['pending'] != op:
                need(a['owner'] == source and a['epoch']+1 == epoch and a['pending'] is None)
                a.update(pending=op,epoch=epoch,release_locked=True,fence=None)
                s['release_staged']=None
            return {}
        if role=='authority':
            pending()
            if act=='fence':
                need(a['owner'] in (None,source))
                if self.vm:
                    off=self.hypervisor(source,'hold')
                    need(off['power']=='off' and off['restart_locked'] is True)
                s['policy_fences']=[n for n in s.get('policy_fences',[]) if n!=source]
                s['hold'][source]=True
                if not a['fence']:
                    a['fence']={'node':source,'epoch':epoch,'evidence_id':op+'-fence','cutoff':time.time()}
                need(self.positively_fenced(s))
                a['owner']=None
            elif act=='grant':
                need(a['owner'] in (None,target) and self.positively_fenced(s))
                n=self.node(target,'observe')
                need(n['epoch']==epoch and n['mode'] in ('restored','active') and n['data_verified'] is True)
                s['hold'][target]=False
                a['owner']=target
            elif act=='finish':
                writer()
                need(edge=={'target':target,'epoch':epoch} and s['edge_canary']==op)
                a.update(pending=None,last_operation=op,release_locked=False)
            else:
                raise ValueError()
            return {}
        if (role,act)==('edge','observe'):
            return dict(edge)
        pending()
        need(self.positively_fenced(s))
        if role=='recovery':
            need(act=='select' and a['owner'] is None)
            manifest=s['snapshot']
            need(sha(encode(s['backup_events'])) == manifest['sha256'] and
                 sha(encode(s['ledger'])) == manifest['ledger'] and manifest['release']==s['release'])
            return manifest
        if (role,act)==('node','restore'):
            need(a['owner'] is None and args['snapshot']==s['snapshot'])
            m=s['snapshot']
            need(sha(encode(s['backup_events'])) == m['sha256'])
            n=self.node(target,'restore',meta={'mode':'restored','sha256':m['sha256'],'release':m['release'],
                    'node':target,'epoch':epoch,'data_verified':True},events=s['backup_events'])
            need(sha(encode(sorted(n['events']))) == m['sha256'])
            return {}
        if (role,act)==('node','observe'):
            n=self.node(target,'observe')
            return {**{k:v for k,v in n.items() if k!='events'},
                    'consuming':n['mode']=='active' and a['owner']==target and not s['hold'][target]}
        writer()
        if (role,act)==('node','activate'):
            self.node(target,'activate',epoch=epoch)
            return {}
        if (role,act)==('node','reconcile'):
            need(sha(encode(s['ledger']))==args['snapshot']['ledger'])
            n=self.node(target,'deliver',epoch=epoch,events=s['ledger'])
            return {'ledger':sha(encode(s['ledger'])),'missing':len(set(s['ledger'])-set(n['events'])),
                    'duplicates':sum(v!=[1,1] for v in n['events'].values())}
        if (role,act)==('edge','switch'):
            need(edge['target']==args['expected'] and args['expected']==source and s['node_canary']==op)
            s['edge']={'target':target,'epoch':epoch}
            return {}
        need(role in ('node','edge') and act=='canary')
        need(role!='edge' or s['edge']=={'target':target,'epoch':epoch})
        eid=args['event_id']
        if role == 'edge' and (self.root/'gateway.json').is_file():
            gateway = read(self.root/'gateway.json')
            conn = http.client.HTTPConnection('127.0.0.1', gateway['port'], timeout=65)
            try:
                conn.request('POST','/canary',encode({'operation':op,'event_id':eid}),
                             {'Content-Type':'application/json'})
                response = conn.getresponse()
                need(response.status == 200)
                result = json.loads(response.read(4096))
                need(result['node'] == target and result['epoch'] == epoch)
                s['edge_canary'] = op
                return result
            finally:
                conn.close()
        need(role != 'edge' or self.vm is None)
        dest = edge['target'] if role == 'edge' else target
        n=self.node(dest,'deliver',epoch=epoch,events=[eid])
        w,q=n['events'][eid]
        s[role+'_canary']=op
        return {'healthy':True,'node':target,'epoch':epoch,'event_id':eid,'webhook_effects':w,'queue_effects':q}


def transact(root, fn):
    path=root/'authority.sqlite'
    need(path.is_file())
    with closing(sqlite3.connect(path,timeout=4)) as db, db:
        db.execute('begin immediate')
        s=json.loads(db.execute('select state from control where id=1').fetchone()[0])
        result=fn(s)
        db.execute('update control set state=? where id=1',(json.dumps(s),))
        return result


def init(root,stack,vm):
    need(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}',stack))
    root.mkdir(parents=True,exist_ok=True)
    need(not list(root.iterdir()))
    if vm:
        (root/'vm.json').write_bytes(encode(read(vm)))
    lab=Lab(root)
    events=['before']
    ledger=['after','before']
    release=sha(b'qualified-synthetic-release')
    snap={'id':'snapshot-1','sha256':sha(encode(events)),'ledger':sha(encode(ledger)),
          'release':release,'checkpoint':time.time()-1}
    for name,mode in [('A','active'),('B','standby')]:
        lab.node(name,'init',meta={'mode':mode,'node':name,'epoch':1 if name=='A' else 0,
                                  'data_verified':False,'release':release},events=ledger if name=='A' else [])
        confirmed=lab.node(name,'observe')
        need(confirmed['node']==name and confirmed['mode']==mode and
             set(confirmed['events'])==set(ledger if name=='A' else []))
    state={'authority':{'authority':'lab-authority','owner':'A','epoch':1,'pending':None,'last_operation':None,
                        'release_locked':False,'fence':None},
           'edge':{'target':'A','epoch':1},'hold':{'A':False,'B':True},'snapshot':snap,'ledger':ledger,
           'backup_events':events,'release':release,'release_staged':None,'faults':{},'trace':[],
           'node_canary':None,'edge_canary':None,'policy_fences':[],'stack':stack}
    with closing(sqlite3.connect(root/'authority.sqlite')) as db, db:
        db.execute('create table control(id integer primary key,state text not null)')
        db.execute('insert into control values(1,?)',(json.dumps(state),))
    adapter=root/'lab_adapter.py'
    shutil.copyfile(Path(__file__),adapter)
    spec={'path':adapter.name,'sha256':sha(adapter.read_bytes())}
    cfg={'version':1,'stack':stack,'nodes':['A','B'],'controller':'lab-controller','authority':'lab-authority',
         'max_rpo_seconds':300,'adapters':dict.fromkeys(('authority','edge','node','recovery'),spec)}
    (root/'controller.json').write_bytes(encode(cfg))
    return {'config':str(root/'controller.json')}


def invoke(root,r):
    lab=Lab(root)
    key=r['role']+'.'+r['action']
    def execute(s):
        fault=s['faults'].get(key)
        need(fault!='before')
        result=lab.dispatch(s,r)
        s['trace'].append(key)
        return result,fault
    result,fault=transact(root,execute)
    need(fault!='after')
    if fault=='inconclusive' and key=='authority.observe':
        result['fence']=None
    return {**{k:r[k] for k in ('nonce','stack','role','action')},'observed_at':time.time(),'data':result}


def serve(root, port):
    """Loopback-only lab ingress with independent routing readback."""
    lab = Lab(root)
    class Gateway(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            try:
                need(self.path == '/canary')
                size = int(self.headers.get('Content-Length', 0))
                need(0 < size < 1024)
                req = json.loads(self.rfile.read(size))
                # The adapter owns a reserved writer lock during an operation.
                # This read sees the last independently committed route and grant.
                with closing(sqlite3.connect(root/'authority.sqlite')) as db, db:
                    state = json.loads(db.execute('select state from control where id=1').fetchone()[0])
                    route, authority = state['edge'],state['authority']
                    op, event = req['operation'], req['event_id']
                    name, epoch = route['target'], route['epoch']
                    need(authority['pending'] == op and event == 'canary-'+op)
                    need(authority['owner']==name and authority['epoch']==epoch and not state['hold'][name])
                    need(lab.positively_fenced(state))
                    store = lab.node(name,'deliver',epoch=epoch,events=[event])
                webhook,queue = store['events'][event]
                result = {'node':name,'epoch':epoch,'event_id':event,'healthy':True,
                          'webhook_effects':webhook,'queue_effects':queue}
                status = 200
            except (ValueError,KeyError,OSError,sqlite3.Error,subprocess.TimeoutExpired):
                result, status = {'accepted':False}, 409
            body = encode(result)
            self.send_response(status)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            self.wfile.write(body)
    with HTTPServer(('127.0.0.1',port),Gateway) as server:
        marker = root/'gateway.json'
        with marker.open('x',encoding='utf-8') as file:
            json.dump({'port':server.server_port},file)
        try:
            server.serve_forever()
        finally:
            marker.unlink(missing_ok=True)


def main():
    if len(sys.argv)==1:
        return invoke(Path.cwd(), json.load(sys.stdin))
    if sys.argv[1]=='guest':
        r=json.load(sys.stdin)
        return work_node(Path(__file__).with_name('node.sqlite'),r['action'],r['args'])
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='action',required=True)
    for act in ('init','status','fault','boot','emit','serve','quarantine-return','backup'):
        parser=sub.add_parser(act)
        parser.add_argument('root',type=Path)
        if act=='init':
            parser.add_argument('--stack',default='lab')
            parser.add_argument('--vm',type=Path)
        if act=='serve':
            parser.add_argument('--port',type=int,default=0)
        if act=='fault':
            parser.add_argument('key')
            parser.add_argument('mode',choices=['before','after','off','inconclusive'])
        if act in ('boot','emit','quarantine-return'):
            parser.add_argument('node',choices=['A','B'])
        if act=='emit':
            parser.add_argument('event')
    args=p.parse_args()
    if args.action=='init':
        return init(args.root,args.stack,args.vm)
    if args.action=='serve':
        return serve(args.root,args.port)
    lab=Lab(args.root)
    def apply(s):
        if args.action=='status':
            return s
        if args.action=='backup':
            a=s['authority']
            owner=a['owner']
            need(a['pending'] is None and owner in ('A','B') and not s['hold'][owner])
            n=lab.node(owner,'observe')
            need(n['mode']=='active' and n['epoch']==a['epoch'])
            events=sorted(n['events'])
            need(all(n['events'][eid]==[1,1] for eid in events))
            s['ledger']=sorted(set(s['ledger'])|set(events))
            s['backup_events']=events
            s['snapshot']={'id':'snapshot-'+str(time.time_ns()),'sha256':sha(encode(events)),
                           'ledger':sha(encode(s['ledger'])),'release':n['release'],'checkpoint':time.time()}
            return s['snapshot']
        if args.action=='fault':
            s['faults'][args.key]=args.mode
        elif args.action=='quarantine-return':
            name=args.node
            a=s['authority']
            need(a['pending'] is None and a['owner'] != name and s['hold'][name])
            need(a['fence']['node'] == name and lab.positively_fenced(s))
            if name not in s['policy_fences']:
                s['policy_fences'].append(name)
            return lab.effective_fence(s)
        elif args.action=='boot':
            need(s['hold'][args.node])
            return lab.node(args.node,'boot')
        elif args.action=='emit':
            a=s['authority']
            need(a['owner']==args.node and not s['hold'][args.node] and a['pending'] is None)
            return lab.node(args.node,'deliver',epoch=a['epoch'],events=[args.event])
        return {}
    return transact(args.root,apply)


if __name__=='__main__':
    try:
        print(json.dumps(main()))
    except (ValueError,KeyError,sqlite3.Error,OSError,subprocess.TimeoutExpired):
        sys.exit('Laboratório recusou a operação')
