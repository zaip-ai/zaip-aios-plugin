#!/usr/bin/env python3
"""Single-host security profile for systemd, OpenSSH and nftables. Standard library only."""
import argparse
import datetime as dt
import hashlib
import http.client
import ipaddress
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import ssl
import stat
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlsplit

STATE = Path("/var/lib/stack-security-1vps")
SSH = Path("/etc/ssh/sshd_config.d/00-stack-security.conf")
UNIT = Path("/etc/systemd/system/stack-security-1vps.service")
NAME = "stack_security_1vps"
SERVICE = "stack-security-1vps.service"
SSH_POLICY = "PasswordAuthentication no\nKbdInteractiveAuthentication no\nPermitRootLogin prohibit-password\nPubkeyAuthentication yes\nAuthenticationMethods publickey\n"
BOOT = """[Unit]
Description=Restore the verified single-host security profile
DefaultDependencies=no
After=local-fs.target nftables.service ufw.service firewalld.service
Before=network-pre.target docker.service ssh.service sshd.service

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 -I /var/lib/stack-security-1vps/control.py boot
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
"""


def run(*args, data=None, check=True):
    return subprocess.run(args, input=data, capture_output=True, text=True,
                          check=check, timeout=30, env={**os.environ, "LC_ALL":"C"})


class PolicyError(ValueError):
    """Message is a static, safe-to-display explanation."""


def require(value, reason):
    if not value:
        raise PolicyError(reason)


def write(path, data, mode=0o600):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
        try:
            os.fchmod(out.fileno(), mode)
            out.write(data.encode())
            out.flush()
            os.fsync(out.fileno())
        except BaseException:
            tmp.unlink()
            raise
    os.replace(tmp, path)
    directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def receipt(**values):
    result={"observed_at":dt.datetime.now(dt.timezone.utc).isoformat(),
            "template_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),**values}
    print(json.dumps(result,sort_keys=True))


def validate(admin, interface, port, admins, web, tunnel_peer=None, tunnel_port=None):
    require(admin != "root" and re.fullmatch(r"[a-z_][a-z0-9_-]{0,30}", admin), "Use a named administrator")
    require(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,14}", interface), "Invalid external interface")
    require(1 <= port <= 65535 and port not in (80,443), "Invalid SSH port")
    def nets(items, admin_network=False):
        out = set()
        for item in items:
            n = ipaddress.ip_network(item, strict=True)
            require(n.prefixlen > 0 and not n.is_multicast and not n.is_unspecified, "Use explicit source networks")
            if admin_network:
                require(n.prefixlen >= (8 if n.version == 4 else 32), "Administrative network too broad")
            out.add(str(n))
        require(out, "Supply at least one allowed network")
        return sorted(out)
    p=dict(admin=admin, interface=interface, port=port, admins=nets(admins,True), web=nets(web))
    if tunnel_peer is not None or tunnel_port is not None:
        require(tunnel_peer and tunnel_port and 1<=tunnel_port<=65535,"Set both the exact VPN peer IP and UDP port")
        peer=ipaddress.ip_address(tunnel_peer)
        require(not (peer.is_unspecified or peer.is_multicast or peer.is_loopback),"Invalid tunnel endpoint")
        p.update(tunnel_peer=str(peer),tunnel_port=tunnel_port)
    return p


def rules(p):
    interface = 'iifname "' + p["interface"] + '" '
    def sources(nets, condition):
        lines = []
        for family, field in [(4,"ip"), (6,"ip6")]:
            vals = [n for n in nets if ipaddress.ip_network(n).version == family]
            if vals:
                lines.append(interface + field + " saddr { " + ", ".join(vals) + " } " + condition + " accept")
        return lines
    basic = [interface+"ct state established,related accept"]
    inp = basic + [interface+"meta l4proto { icmp, ipv6-icmp } accept",
                   interface+'meta nfproto ipv4 udp sport 67 udp dport 68 accept',
                   interface+'meta nfproto ipv6 udp sport 547 udp dport 546 accept']
    inp += sources(p["admins"], "tcp dport " + str(p["port"]))
    if "tunnel_peer" in p:
        peer=ipaddress.ip_address(p["tunnel_peer"])
        inp+=sources([str(peer)+"/"+str(peer.max_prefixlen)],"udp dport "+str(p["tunnel_port"]))
    inp += sources(p["web"], "tcp dport { 80, 443 }")
    # Forwarding runs after DNAT. A published 9443:443 must still be filtered as 9443.
    fwd = basic + sources(p["web"], "ct status dnat meta l4proto tcp ct original proto-dst { 80, 443 }")
    def chain(name, hook, lines):
        return (" chain "+name+" {\n  type filter hook "+hook+" priority -10; policy accept;\n  "
                + "\n  ".join(lines + [interface+"drop"]) + "\n }\n")
    return "table inet "+NAME+" {\n"+chain("host_input","input",inp)+chain("container_forward","forward",fwd)+"}\n"


def current_table():
    tables = json.loads(run("nft","-j","list","tables").stdout)["nftables"]
    present = any(row.get("table",{}).get("name")==NAME and row["table"].get("family")=="inet" for row in tables)
    return run("nft","list","table","inet",NAME).stdout if present else ""


def docker_guard():
    if not shutil.which("docker"):
        return "not_installed"
    drivers=set(run("docker","network","ls","--format","{{.Driver}}").stdout.splitlines())
    swarm=run("docker","info","--format","{{.Swarm.LocalNodeState}}").stdout.strip()
    require(drivers <= {"bridge","host","null"} and swarm=="inactive",
            "Review Swarm or non-bridge networking separately before applying this host filter")
    return "single_host_networks"


def replace_table(text, dry=False):
    exists = bool(current_table())
    batch = ("delete table inet "+NAME+"\n" if exists else "") + text
    if batch:
        run("nft", *(["--check"] if dry else []), "-f", "-", data=batch)


def read_state(name):
    f = STATE / name
    return json.loads(f.read_text()) if f.exists() else None


def save_state(name, data):
    write(STATE/name, json.dumps(data,sort_keys=True))


def read_ssh():
    require(not SSH.is_symlink(), "Refusing an unmanaged SSH symlink")
    return SSH.read_text() if SSH.exists() else None


def ssh_effective(user, addr, port):
    return dict(line.split(" ",1) for line in run("sshd","-T","-C",
                f"user={user},host=localhost,addr={addr},lport={port}").stdout.splitlines())


def verify_ssh(p, addr):
    effective = ssh_effective(p["admin"], addr, p["port"])
    require(effective.get("passwordauthentication")=="no" and effective.get("kbdinteractiveauthentication")=="no"
            and effective.get("pubkeyauthentication")=="yes" and effective.get("authenticationmethods")=="publickey"
            and effective.get("permitrootlogin") in ("no","prohibit-password","without-password"), "Effective sshd policy differs")
    require("port "+str(p["port"]) in run("sshd","-T").stdout.splitlines(), "SSH port is missing")


def session(p):
    import pwd
    require(os.environ.get("SUDO_USER")==p["admin"], "Run sudo from the named SSH administrator")
    uid=pwd.getpwnam(p["admin"]).pw_uid
    conn=os.environ.get("SSH_CONNECTION","").split()
    require(len(conn)==4 and int(conn[3])==p["port"], "Preserve SSH_CONNECTION for this session")
    addr=ipaddress.ip_address(conn[0])
    require(any(addr in ipaddress.ip_network(n) for n in p["admins"]), "Current administrative source would be blocked")
    pid=os.getppid()
    while pid>1:
        proc=Path("/proc")/str(pid)
        info = (proc/"stat").read_text().rsplit(")",1)[1].split()
        uid_line=next(line for line in (proc/"status").read_text().splitlines() if line.startswith("Uid:"))
        if (proc/"comm").read_text().strip() in ("sshd","sshd-session","sshd-auth") and int(uid_line.split()[1])==uid:
            return str(addr), {"pid":pid,"ticks":int(info[19]),"connection":hashlib.sha256(" ".join(conn).encode()).hexdigest()}
        pid=int(info[1])
    raise ValueError("Run inside a direct SSH session; tmux or a local shell cannot attest a new connection")


def ssh_service():
    for s in ("ssh.service","sshd.service"):
        if run("systemctl","is-active","--quiet",s,check=False).returncode==0:
            return s
    raise ValueError("No active OpenSSH systemd service")


def key_login_record(admin, addr, since):
    peer=os.environ["SSH_CONNECTION"].split()[1]
    require(peer.isdigit() and 1<=int(peer)<=65535,"Invalid SSH peer port")
    prefix=f"Accepted publickey for {admin} from {addr} port {peer} "
    result=run("journalctl","-b","-t","sshd","-t","sshd-session","-t","sshd-auth",
               "--since","@"+str(int(since)-2),"-o","cat","--no-pager","--grep","^"+re.escape(prefix),"-n","1",check=False)
    require(result.returncode==0 and result.stdout.startswith(prefix),"No matching accepted public-key login in the local journal")


def trusted_directory(p):
    for d in [*reversed(p.parents),p]:
        st=d.lstat()
        require(stat.S_ISDIR(st.st_mode) and st.st_uid==0 and not st.st_mode&0o022, "Untrusted system directory")


def ensure_boot():
    program=STATE/"control.py"
    origin=Path(__file__).absolute()
    trusted_directory(origin.parent)
    st=origin.lstat()
    require(stat.S_ISREG(st.st_mode) and st.st_uid==0 and not st.st_mode&0o022,"Install the reviewed program in a root-owned directory")
    src=origin.read_text()
    require(not UNIT.is_symlink() and (not UNIT.exists() or UNIT.read_text()==BOOT), "Conflicting boot unit")
    require(not program.exists() or program.read_text()==src, "Review the installed profile version before upgrading")
    write(program,src)
    write(UNIT,BOOT,0o644)
    run("systemctl","daemon-reload")
    run("systemctl","enable",SERVICE)


def rollback(pending, boot=False):
    old=pending["old_ssh"]
    if old is None:
        SSH.unlink(missing_ok=True)
    else:
        write(SSH,old,0o644)
    # Early boot precedes the SSH unit's RuntimeDirectory preparation.
    # The restored bytes were validated before apply; sshd validates them at startup.
    if not boot:
        run("sshd","-t")
    replace_table(pending["old_table"])
    if not boot:
        run("systemctl","reload",pending["service"])
    prior=pending.get("previous")
    if prior:
        save_state("confirmed.json",prior)
    else:
        (STATE/"confirmed.json").unlink(missing_ok=True)
    (STATE/"pending.json").unlink(missing_ok=True)
    return "rolled_back"


def verify_network(p,addr):
    require((Path("/sys/class/net")/p["interface"]).is_dir(), "External interface not found")
    for family in ("-4","-6"):
        defaults=json.loads(run("ip","-j",family,"route","show","default").stdout)
        require(all(r.get("dev")==p["interface"] for r in defaults), "Additional uplink: review all public interfaces before using this profile")
    for adapter in json.loads(run("ip","-j","addr","show").stdout):
        if adapter.get("ifname")!=p["interface"]:
            require(not any(ipaddress.ip_address(a["local"]).is_global for a in adapter.get("addr_info",[])),
                    "Global address found on a different interface")
    route=json.loads(run("ip","-j","route","get",addr).stdout)
    require(route and route[0].get("dev")==p["interface"], "Interface differs from administrative route")


def apply(p, seconds):
    addr,session_id=session(p)
    require(120<=seconds<=900, "Rollback window must be 120 to 900 seconds")
    require(not read_state("pending.json"), "A transaction is pending")
    verify_network(p,addr)
    prior=read_state("confirmed.json")
    old_table=current_table()
    old_ssh=read_ssh()
    require(old_table==(prior["observed_table"] if prior else "") and old_ssh==(SSH_POLICY if prior else None), "Unmanaged policy or drift; review before applying")
    proposed=rules(p)
    docker_guard()
    replace_table(proposed,dry=True)
    if prior and prior["profile"]==p:
        verify_ssh(p,addr)
        require(run("systemctl","is-enabled",SERVICE).stdout.strip()=="enabled" and UNIT.read_text()==BOOT, "Boot drift")
        return "already_confirmed"
    run("sshd","-t")
    service=ssh_service()
    ensure_boot()
    token=secrets.token_hex(8)
    unit="stack-security-rollback-"+token
    pending={"session":session_id,"old_ssh":old_ssh,"old_table":old_table,"profile":p,"service":service,"unit":unit,
             "previous":prior,"deadline":time.monotonic()+seconds,"start":time.time()}
    save_state("pending.json",pending)
    try:
        run("systemd-run","--quiet","--unit="+unit,"--on-active="+str(seconds)+"s","--timer-property=AccuracySec=1s",
            "/usr/bin/python3","-I",str(STATE/"control.py"),"rollback")
        write(SSH,SSH_POLICY,0o644)
        run("sshd","-t")
        verify_ssh(p,addr)
        replace_table(proposed)
        run("systemctl","reload",service)
        pending["armed_ticks"]=int(float(Path("/proc/uptime").read_text().split()[0])*os.sysconf("SC_CLK_TCK"))
        pending["observed_table"]=current_table()
        save_state("pending.json",pending)
    except BaseException:
        rollback(pending)
        raise
    return "awaiting_second_ssh"


def confirm():
    t=read_state("pending.json")
    require(t and "armed_ticks" in t,"No confirmation pending")
    addr,new=session(t["profile"])
    require(time.monotonic()<t["deadline"],"Rollback deadline elapsed")
    require(new["connection"]!=t["session"]["connection"] and new["ticks"]>t["armed_ticks"],
            "Open a new connection with ControlMaster=no and ControlPath=none")
    require(run("systemctl","is-active","--quiet",t["unit"]+".timer",check=False).returncode==0,"Rollback deadline elapsed")
    verify_ssh(t["profile"],addr)
    key_login_record(t["profile"]["admin"],addr,t["start"])
    require(current_table()==t["observed_table"],"Firewall changed since apply")
    save_state("previous.json",t)
    save_state("confirmed.json",{"profile":t["profile"],"observed_table":t["observed_table"]})
    (STATE/"pending.json").unlink()
    run("systemctl","stop",t["unit"]+".timer",check=False)
    return "confirmed"


def boot():
    t=read_state("pending.json")
    if t:
        return rollback(t,boot=True)
    c=read_state("confirmed.json")
    if c:
        replace_table(rules(c["profile"]))
    return "boot_ready"


def audit():
    result={}
    for key,command in {"ssh":("sshd","-T"),"listeners":("ss","-H","-lntu"),"docker":("docker","ps","-q")}.items():
        try:
            r=run(*command)
            if key=="ssh":
                data=dict(line.split(" ",1) for line in r.stdout.splitlines())
                result[key]={k:data.get(k) for k in ("passwordauthentication","kbdinteractiveauthentication","permitrootlogin","pubkeyauthentication")}
            elif key=="listeners":
                result[key]=sorted({row.split()[4].rsplit(":",1)[-1] for row in r.stdout.splitlines() if len(row.split())>4 and not row.split()[4].startswith(("127.","[::1]:"))})
            else:
                rows=[]
                for cid in r.stdout.splitlines():
                    require(re.fullmatch("[a-f0-9]{12,64}",cid),"Invalid Docker ID")
                    fields=[".Config.User",".HostConfig.Privileged",".HostConfig.ReadonlyRootfs",".HostConfig.CapDrop",".HostConfig.SecurityOpt",".Config.Image",".NetworkSettings.Ports"]
                    vals=[json.loads(run("docker","inspect","-f","{{json "+f+"}}",cid).stdout) for f in fields]
                    destinations=run("docker","inspect","-f","{{range .Mounts}}{{println .Destination}}{{end}}",cid).stdout.splitlines()
                    user,priv,ro,caps,opts,img,ports=vals
                    public=sorted({b["HostPort"] for bs in (ports or {}).values() for b in bs or [] if b.get("HostIp") not in ("127.0.0.1","::1")})
                    rows.append({"id":cid,"nonroot":bool(user and user.split(":")[0] not in ("0","root")),"privileged":priv,"read_only":ro,
                                 "drop_all":"ALL" in (caps or []),"no_new_privileges":any("no-new-privileges" in x for x in opts or []),
                                 "docker_socket_mounted":any(d.endswith("/docker.sock") for d in destinations),
                                 "digest_pinned":bool(re.search(r"(?:^|@)sha256:[a-f0-9]{64}$",img)),"published":public})
                result[key]=rows
        except (OSError, ValueError, subprocess.SubprocessError):
            result[key]=None
    try:
        table=current_table()
        c=read_state("confirmed.json")
        result["managed_firewall"]=bool(c and table and table==c["observed_table"])
    except (OSError,ValueError,subprocess.SubprocessError):
        result["managed_firewall"]=None
    try:
        result["docker_network_model"]=docker_guard()
    except (ValueError,OSError,subprocess.SubprocessError):
        result["docker_network_model"]="unverified_or_unsupported"
    result["external_proofs_pending"]=["tls_hostname_chain","origin_denial_ipv4_ipv6","service_tenant_environment_isolation","panel_mfa","logs_redaction","vault_access_denial","image_vulnerability_report"]
    return result


def https_probe(url, expected):
    u=urlsplit(url)
    require(u.scheme=="https" and u.hostname and not (u.username or u.password or u.query or u.fragment)
            and not any(ord(c)<33 for c in url), "Supply an HTTPS URL without credentials, query, or fragment")
    require(100<=expected<=599, "Expected HTTP status out of range")
    context=ssl.create_default_context()
    context.minimum_version=ssl.TLSVersion.TLSv1_2
    conn=http.client.HTTPSConnection(u.hostname,port=u.port,context=context,timeout=8)
    try:
        conn.connect()
        protocol=conn.sock.version()
        conn.request("HEAD",u.path or "/")
        actual=conn.getresponse().status
        return {"hostname":u.hostname,"port":u.port or 443,"tls":protocol,"status":actual,
                "expected_status":expected,"matches":actual==expected}
    finally:
        conn.close()


def onboard(pub):
    import fcntl
    import pwd
    require(os.getuid()!=0 and os.getuid()==os.geteuid(),"Run onboarding as the named user, without sudo")
    ps=pub.lstat()
    require(stat.S_ISREG(ps.st_mode) and ps.st_size<=16384,"Expected a small public key file")
    raw=pub.read_text().strip().split()
    require(len(raw)>=2 and raw[0]=="ssh-ed25519" and len(raw[1])<256,"Supply an Ed25519 public key")
    line=raw[0]+" "+raw[1]
    run("ssh-keygen","-lf","-",data=line+"\n")
    home=Path(pwd.getpwuid(os.getuid()).pw_dir)
    folder=home/".ssh"
    folder.mkdir(mode=0o700,exist_ok=True)
    for d in (home,folder):
        st=d.lstat()
        require(stat.S_ISDIR(st.st_mode) and st.st_uid==os.getuid() and not st.st_mode&0o022,"Unsafe user home or .ssh")
    fd=os.open(folder/"authorized_keys",os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"r+") as f:
        st=os.fstat(f.fileno())
        require(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and st.st_uid==os.getuid() and not st.st_mode&0o077,"Unsafe authorized_keys")
        fcntl.flock(f,fcntl.LOCK_EX)
        content=f.read()
        if any(raw[1] in x.split() for x in content.splitlines() if not x.startswith("#")):
            return "existing_key_preserved"
        f.write(("\n" if content and not content.endswith("\n") else "")+line+"\n")
        f.flush()
        os.fsync(f.fileno())
    return "public_key_added"


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    commands=cli.add_subparsers(dest="action",required=True)
    commands.add_parser("audit")
    commands.add_parser("onboard").add_argument("--public-key",required=True,type=Path)
    probe=commands.add_parser("probe")
    probe.add_argument("--url",required=True)
    probe.add_argument("--expect",required=True,type=int)
    for name in ("plan","apply"):
        a=commands.add_parser(name)
        a.add_argument("--admin",required=True)
        a.add_argument("--interface",required=True)
        a.add_argument("--ssh-port",required=True,type=int)
        a.add_argument("--admin-cidr",required=True,action="append")
        a.add_argument("--web-cidr",required=True,action="append")
        a.add_argument("--tunnel-peer",help="Exact WireGuard peer IP for the optional pair profile")
        a.add_argument("--tunnel-port",type=int,help="Host UDP listener dedicated to that peer")
        if name=="apply":
            a.add_argument("--rollback-seconds",type=int,default=300)
    for n in ("confirm","boot"):
        commands.add_parser(n)
    commands.add_parser("rollback").add_argument("--confirmed",action="store_true")
    args=cli.parse_args()
    if args.action=="plan":
        p=validate(args.admin,args.interface,args.ssh_port,args.admin_cidr,args.web_cidr,args.tunnel_peer,args.tunnel_port)
        print(rules(p))
        return
    if args.action=="probe":
        result=https_probe(args.url,args.expect)
        receipt(action="probe",source="observer",checks=result)
        if not result["matches"]:
            sys.exit(1)
        return
    if args.action=="audit":
        receipt(source="local-host",checks=audit())
        return
    if args.action=="onboard":
        receipt(action="onboard",outcome=onboard(args.public_key))
        return
    require(sys.platform.startswith("linux") and os.geteuid()==0,"Run on the selected Linux host with sudo")
    # Never resolve sudo commands from the caller's checkout or shell configuration.
    os.environ["PATH"]="/usr/sbin:/usr/bin:/sbin:/bin"
    import fcntl
    trusted_directory(STATE.parent)
    STATE.mkdir(mode=0o700,exist_ok=True)
    trusted_directory(STATE)
    trusted_directory(SSH.parent)
    trusted_directory(UNIT.parent)
    with (STATE/"transaction.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if args.action=="apply":
            out=apply(validate(args.admin,args.interface,args.ssh_port,args.admin_cidr,args.web_cidr,args.tunnel_peer,args.tunnel_port),args.rollback_seconds)
        elif args.action=="confirm":
            out=confirm()
        elif args.action=="boot":
            out=boot()
        else:
            t=read_state("pending.json")
            if args.confirmed and not t:
                t=read_state("previous.json")
                c=read_state("confirmed.json")
                require(t and c and c["profile"]==t["profile"] and current_table()==t["observed_table"]
                        and read_ssh()==SSH_POLICY, "No matching confirmed snapshot; review drift before rollback")
                save_state("pending.json",t)
            out=rollback(t) if t else "no_pending_transaction"
    receipt(action=args.action,outcome=out)


if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError,subprocess.SubprocessError,http.client.HTTPException,KeyError) as error:
        # Commands may emit sensitive configuration, never relay their stdout/stderr.
        if isinstance(error,subprocess.CalledProcessError):
            detail=Path(error.cmd[0]).name+" exit "+str(error.returncode)
        else:
            detail=str(error) if isinstance(error,PolicyError) else type(error).__name__
        print(json.dumps({"status":"error","detail":detail}), file=sys.stderr)
        sys.exit(1)
