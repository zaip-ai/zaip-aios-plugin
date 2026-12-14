"""Manual two-node promotion. Run on an independent controller with durable storage."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import math
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import tempfile
import time


class Halt(RuntimeError):
    pass


def require(ok, message):
    if not ok:
        raise Halt(message)


def digest(value):
    return isinstance(value, str) and re.fullmatch(r'sha256:[0-9a-f]{64}', value) is not None


def identifier(value):
    return isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}', value) is not None


def moment(value):
    return type(value) in (int, float) and math.isfinite(value) and value > 0


def persist(path, value):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode='w', encoding='utf-8') as f:
        json.dump(value, f, sort_keys=True, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)
    if os.name != 'nt':
        fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


@contextmanager
def exclusive(path):
    require(not path.is_symlink(), 'Lock inválido')
    with path.open('a+b') as f:
        if os.name == 'nt':
            import msvcrt
            if f.tell() == 0:
                f.write(b'0')
                f.flush()
            f.seek(0)
            try:
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as e:
                raise Halt('Controlador ocupado') from e
        else:
            import fcntl
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as e:
                raise Halt('Controlador ocupado') from e
        yield


ACTIONS = {
    'authority': {'observe','claim','fence','grant','finish'},
    'recovery': {'select'},
    'node': {'observe','restore','activate','reconcile','canary'},
    'edge': {'observe','switch','canary'}
}


class Controller:
    def __init__(self, config_file, state_dir):
        self.config_file = config_file.resolve(strict=True)
        raw = self.config_file.read_bytes()
        self.config_hash = hashlib.sha256(raw).hexdigest()
        c = self.cfg = json.loads(raw)
        require(c.get('version') == 1 and identifier(c.get('stack')), 'Configuração inválida')
        require(isinstance(c.get('nodes'),list) and len(c['nodes']) == 2
                and all(identifier(v) for v in c['nodes']) and len(set(c['nodes'])) == 2, 'Esperados dois nós')
        require(all(identifier(c.get(k)) and c[k] not in c['nodes'] for k in ('controller','authority')),
                'Controlador e autoridade devem operar fora dos nós')
        require(type(c.get('max_rpo_seconds')) is int and c['max_rpo_seconds'] >= 0, 'RPO inválido')
        require(set(c.get('adapters', {})) == set(ACTIONS), 'Conjunto de adaptadores incompleto')
        self.state = state_dir
        require(not self.state.is_symlink(), 'Diretório de estado inválido')
        self.state.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.journal = self.state / 'promotion.json'
        require(not self.journal.is_symlink(), 'Journal inválido')

    def call(self, role, action, op, **args):
        require(action in ACTIONS[role], 'Ação desconhecida')
        spec = self.cfg['adapters'][role]
        base = self.config_file.parent
        rel = Path(spec['path'])
        require(not rel.is_absolute() and '..' not in rel.parts, 'Adaptador fora do diretório previsto')
        script = (base / rel).resolve(strict=True)
        require(script.is_relative_to(base) and script.suffix == '.py' and digest(spec['sha256'])
                and 'sha256:'+hashlib.sha256(script.read_bytes()).hexdigest() == spec['sha256'], 'Hash do adaptador divergente')
        nonce = secrets.token_hex(16)
        request = {'version':1,'stack':self.cfg['stack'],'controller':self.cfg['controller'],
                   'authority':self.cfg['authority'],'role':role,'action':action,'nonce':nonce,
                   **{k:op[k] for k in ('operation','source','target','epoch')},'args':args}
        try:
            run = subprocess.run([sys.executable,'-IB',str(script)],cwd=base,input=json.dumps(request),
                                 text=True,encoding='utf-8',stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=120)
            require(run.returncode == 0 and len(run.stdout) <= 65536, role+'.'+action+' falhou')
            reply = json.loads(run.stdout)
            require(reply.get('nonce') == nonce and reply.get('stack') == request['stack']
                    and reply.get('role') == role and reply.get('action') == action
                    and moment(reply.get('observed_at')) and -2 <= time.time()-reply['observed_at'] <= 60
                    and isinstance(reply.get('data'),dict), 'Readback inválido: '+role+'.'+action)
            return reply['data']
        except (subprocess.TimeoutExpired, ValueError, OSError) as e:
            raise Halt('Resposta indisponível: '+role+'.'+action) from e

    def fence(self, op, a):
        f = a.get('fence') or {}
        strong = (f.get('mode') == 'powered_off' and f.get('power') == 'off' and f.get('restart_locked') is True
                  or f.get('mode') == 'isolated' and all(f.get(x) is True for x in ('writes_denied','consumers_denied','callbacks_denied','survives_reboot')))
        return (a.get('authority') == self.cfg['authority'] and f.get('node') == op['source']
                and f.get('epoch') == op['epoch'] and identifier(f.get('evidence_id')) and moment(f.get('cutoff'))
                and f['cutoff'] == op.get('fenced_at',f['cutoff']) and f['cutoff'] <= time.time()+2 and strong)

    def guard(self, op, owner, closed=False):
        a = self.call('authority','observe',op)
        require(self.fence(op,a) and a.get('epoch') == op['epoch'] and a.get('owner') == owner, 'Fence ou dono divergente')
        if closed:
            require(a.get('pending') is None and a.get('last_operation') == op['operation'], 'Fechamento não confirmado')
        else:
            require(a.get('pending') == op['operation'] and a.get('release_locked') is True, 'Release não congelada')
        return a

    def run(self, source, target, operation, incident=None):
        require(identifier(operation) and set((source,target)) == set(self.cfg['nodes']), 'Nós ou operação inválidos')
        with exclusive(self.state/'controller.lock'):
            op = json.loads(self.journal.read_bytes()) if self.journal.exists() else None
            if op and op['operation'] == operation:
                require(op['source'] == source and op['target'] == target and op['config_hash'] == self.config_hash,
                        'Operação existente com parâmetros diferentes')
                if op.get('completed'):
                    self.guard(op,target,closed=True)
                    self.edge_ready(op)
                    return op
            else:
                require(not op or op.get('completed'), 'Existe operação pendente. Retome pelo ID.')
                receipt = self.state/(operation+'.receipt.json')
                require(not receipt.exists(),'ID de operação já gasto')
                now = time.time()
                require(incident is None or moment(incident) and incident <= now, 'Data do incidente inválida')
                op = {'operation':operation,'source':source,'target':target,'epoch':0,'config_hash':self.config_hash,
                      'incident':incident if incident is not None else now,'stage':'planned','completed':False}
                a = self.call('authority','observe',op)
                require(a.get('authority') == self.cfg['authority'] and a.get('owner') == source
                        and a.get('pending') is None and type(a.get('epoch')) is int and a['epoch'] >= 0,
                        'Fonte não é a titular estável')
                require(self.call('edge','observe',op).get('target') == source, 'Borda fora da origem esperada')
                op['epoch'] = a['epoch'] + 1
                persist(self.journal,op)
            def stage(label):
                op['stage'] = label
                persist(self.journal,op)
            a = self.call('authority','observe',op)
            if a.get('last_operation') == operation and a.get('pending') is None and a.get('owner') == target:
                self.guard(op,target,closed=True)
                self.edge_ready(op)
                return self.complete(op)
            if a.get('pending') != operation:
                require(a.get('owner') == source and a.get('pending') is None and a.get('epoch') == op['epoch']-1,
                        'Outra geração detém a autoridade')
                self.call('authority','claim',op)
            a = self.call('authority','observe',op)
            require(a.get('pending') == operation and a.get('epoch') == op['epoch'] and a.get('release_locked') is True,
                    'Congelamento da release não confirmado')
            if a.get('owner') != target:
                require(a.get('owner') in (source,None),'Titular inesperado')
                if not self.fence(op,a) or a.get('owner') is not None:
                    self.call('authority','fence',op)
                a = self.guard(op,None)
                op['fenced_at'] = a['fence']['cutoff']
                stage('fenced')
                if 'snapshot' not in op:
                    snap = self.call('recovery','select',op,cutoff=a['fence']['cutoff'])
                    require(identifier(snap.get('id')) and all(digest(snap.get(x)) for x in ('sha256','release','ledger'))
                            and moment(snap.get('checkpoint')) and snap['checkpoint'] <= a['fence']['cutoff'],
                            'Manifesto de recuperação inválido')
                    rpo = max(0,a['fence']['cutoff']-snap['checkpoint'])
                    require(rpo <= self.cfg['max_rpo_seconds'], 'RPO excedido; obtenha uma cópia adequada enquanto o nó segue cercado')
                    op['snapshot'] = {k:snap[k] for k in ('id','sha256','release','ledger','checkpoint')}
                    op['rpo_seconds'] = rpo
                    stage('snapshot_selected')
                snap = op['snapshot']
                self.guard(op,None)
                n = self.call('node','observe',op)
                require(n.get('mode') in ('standby','quarantine','restored') and n.get('consuming') is False,
                        'Destino já executa trabalho ou está em estado desconhecido')
                if not self.restored(n,snap,op):
                    self.call('node','restore',op,snapshot=snap)
                require(self.restored(self.call('node','observe',op),snap,op),'Restore ou release não confirmado')
                stage('restored')
                self.guard(op,None)
                self.call('authority','grant',op)
            self.guard(op,target)
            require('snapshot' in op and 'rpo_seconds' in op,'Restaure o journal original antes de prosseguir')
            snap = op['snapshot']
            n = self.call('node','observe',op)
            require(self.restored(n,snap,op),'Destino divergiu da cópia ou release confirmada')
            if n.get('mode') != 'active':
                self.call('node','activate',op,snapshot=snap)
            n = self.call('node','observe',op)
            require(n.get('mode') == 'active' and n.get('consuming') is True and self.restored(n,snap,op),
                    'Destino não confirmou a geração ativa')
            stage('active')
            self.guard(op,target)
            rec = self.call('node','reconcile',op,snapshot=snap)
            require(rec.get('ledger') == snap['ledger'] and all(type(rec.get(k)) is int and rec[k] == 0 for k in ('missing','duplicates')),
                    'Reconciliação de IDs pendente')
            self.canary('node',op)
            stage('verified')
            self.guard(op,target)
            current = self.call('edge','observe',op)
            if current.get('target') == source:
                self.call('edge','switch',op,expected=source)
            self.edge_ready(op)
            self.canary('edge',op)
            stage('routed')
            self.guard(op,target)
            self.call('authority','finish',op)
            self.guard(op,target,closed=True)
            return self.complete(op)

    @staticmethod
    def restored(node, snapshot, op):
        return (node.get('node') == op['target'] and node.get('epoch') == op['epoch']
                and node.get('sha256') == snapshot['sha256'] and node.get('release') == snapshot['release']
                and node.get('data_verified') is True)

    def edge_ready(self, op):
        edge = self.call('edge','observe',op)
        require(edge.get('target') == op['target'] and edge.get('epoch') == op['epoch'], 'Destino da borda não confirmado')

    def canary(self, role, op):
        event = 'canary-'+op['operation']
        c = self.call(role,'canary',op,event_id=event)
        require(c.get('healthy') is True and c.get('node') == op['target'] and c.get('epoch') == op['epoch']
                and c.get('event_id') == event and c.get('webhook_effects') == 1 and c.get('queue_effects') == 1,
                'Canário não confirmou entrega única em '+role)

    def complete(self, op):
        require(all(k in op for k in ('snapshot','rpo_seconds','fenced_at')),'Journal da operação incompleto')
        receipt = self.state/(op['operation']+'.receipt.json')
        if receipt.is_file():
            historical = json.loads(receipt.read_bytes())
            require(all(historical.get(k)==op.get(k) for k in ('operation','config_hash','source','target','epoch','snapshot','incident')) and historical.get('completed') is True,'Recibo incompatível')
            op = historical
        else:
            op.update(completed=True, stage='complete', rto_seconds=max(0,time.time()-op['incident']))
            persist(receipt,op)
        persist(self.journal,op)
        return op


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='action',required=True)
    for name in ('status','promote'):
        cmd=sub.add_parser(name)
        cmd.add_argument('config',type=Path)
        cmd.add_argument('state',type=Path)
        if name=='promote':
            cmd.add_argument('--from',dest='source',required=True)
            cmd.add_argument('--to',dest='target',required=True)
            cmd.add_argument('--operation',required=True)
            cmd.add_argument('--incident-at',type=float)
    args=p.parse_args()
    try:
        c=Controller(args.config,args.state)
        if args.action=='status':
            value=json.loads(c.journal.read_bytes()) if c.journal.exists() else {'stage':'idle'}
        else:
            value=c.run(args.source,args.target,args.operation,args.incident_at)
        print(json.dumps(value,ensure_ascii=False))
    except (Halt,ValueError,OSError,KeyError) as e:
        p.exit(1,str(e)+'\n')


if __name__=='__main__':
    main()
