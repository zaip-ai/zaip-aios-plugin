#!/usr/bin/env python3
"""Configure an authenticated, point-to-point WireGuard link between two single-host profiles."""
import argparse
import base64
import datetime as dt
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import time

BASE = Path("/var/lib/stack-security-pair")
SINGLE = Path("/var/lib/stack-security-1vps")
DEVICE = "wgstack0"
TABLE = "stack_security_pair"
UNIT = Path("/etc/systemd/system/stack-security-pair.service")
BOOT = """[Unit]
Description=Private peer link for the two-node profile
Requires=stack-security-1vps.service
After=network-online.target stack-security-1vps.service
Wants=network-online.target
Before=docker.service

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 -I /var/lib/stack-security-pair/control.py boot
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
"""


class PolicyError(ValueError):
    pass


def need(ok, msg):
    if not ok:
        raise PolicyError(msg)


def run(*args, data=None, check=True):
    return subprocess.run(
        args,
        input=data,
        text=True,
        capture_output=True,
        timeout=20,
        check=check,
        env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C", "HOME": "/root"},
    )


def trusted(path, directory=False):
    for p in [*reversed(path.parents), path]:
        st = p.lstat()
        kind = stat.S_ISDIR if p != path or directory else stat.S_ISREG
        need(
            kind(st.st_mode) and st.st_uid == 0 and not st.st_mode & 0o022,
            "Expected a root-owned, protected path",
        )


def write(path, content, mode=0o600):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            os.fchmod(f.fileno(), mode)
            f.write(content.encode())
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            tmp.unlink()
            raise
    os.replace(tmp, path)
    fd = os.open(path.parent, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def load(path):
    return json.loads(path.read_text())


def stored():
    f = BASE / "state.json"
    return load(f) if f.exists() else None


def save(state):
    write(BASE / "state.json", json.dumps(state, sort_keys=True))


def address(value):
    ip = ipaddress.ip_address(value)
    need(
        not (
            ip.is_multicast
            or ip.is_unspecified
            or ip.is_loopback
            or ip.is_link_local
            or "%" in str(ip)
        ),
        "Invalid fixed endpoint",
    )
    return ip


def overlay(value, version):
    ip = address(value)
    private = [
        ipaddress.ip_network(x)
        for x in (
            ["10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"] if version == 4 else ["fc00::/7"]
        )
    ]
    need(
        ip.version == version and any(ip in n for n in private),
        "Overlay requires RFC1918 IPv4 and optional IPv6 ULA",
    )
    return str(ip)


def profile(cfg, node):
    need(
        node in ("A", "B") and cfg.get("profile") == "dual" and set(cfg["nodes"]) == {"A", "B"},
        "Use the dual profile and two labeled nodes",
    )
    security = cfg.get("pair_security", {})
    port = security.get("udp_port", 51820)
    ports = security.get("tcp_ports", [])
    need(
        type(port) is int
        and 1 <= port <= 65535
        and isinstance(ports, list)
        and all(type(i) is int and 1 <= i <= 65535 for i in ports),
        "Invalid allowed ports",
    )
    nodes = {}
    for label, n in cfg["nodes"].items():
        user = n["ssh_user"]
        need(
            user != "root" and re.fullmatch(r"[a-z_][a-z0-9_-]{0,30}", user),
            "Use distinct named SSH administrators",
        )
        outside = n["external_interface"]
        iface = n.get("underlay_interface") or outside
        need(
            all(
                isinstance(i, str)
                and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,14}", i)
                and i not in ("lo", DEVICE)
                for i in (iface, outside)
            ),
            "Invalid underlay or public interface",
        )
        endpoint = str(address(n["tunnel_endpoint"]))
        ips = [overlay(n["private_ip"], 4)]
        if n.get("private_ipv6"):
            ips.append(overlay(n["private_ipv6"], 6))
        nodes[label] = dict(
            node=label, user=user, underlay=iface, external=outside, endpoint=endpoint, ips=ips
        )
    a, b = nodes["A"], nodes["B"]
    need(
        a["user"] != b["user"]
        and a["endpoint"] != b["endpoint"]
        and set(a["ips"]).isdisjoint(b["ips"])
        and len(a["ips"]) == len(b["ips"])
        and address(a["endpoint"]).version == address(b["endpoint"]).version,
        "Nodes need distinct identities/endpoints/overlay addresses and matching address families",
    )
    need(
        not set(a["ips"] + b["ips"]).intersection([a["endpoint"], b["endpoint"]]),
        "Overlay overlaps endpoint",
    )
    return {
        "local": nodes[node],
        "peer": nodes["B" if node == "A" else "A"],
        "udp_port": port,
        "tcp_ports": sorted(set(ports)),
    }


def wgkey(value):
    raw = base64.b64decode(value, validate=True)
    need(
        len(raw) == 32 and any(raw) and base64.b64encode(raw).decode() == value,
        "Invalid WireGuard public key",
    )
    return value


def fingerprint_key(path):
    return run("ssh-keygen", "-E", "sha256", "-lf", str(path)).stdout.split()[1]


def identity(node, admin, fingerprint, rotate=False):
    import pwd

    need(
        node in ("A", "B") and admin != "root" and re.fullmatch(r"[a-z_][a-z0-9_-]{0,30}", admin),
        "Invalid named administrator",
    )
    need(
        re.fullmatch(r"SHA256:[A-Za-z0-9+/]{43}", fingerprint),
        "Supply the fingerprint of the node-specific SSH administrator key",
    )
    auth = Path(pwd.getpwnam(admin).pw_dir) / ".ssh/authorized_keys"
    active = run("ssh-keygen", "-E", "sha256", "-lf", str(auth)).stdout.splitlines()
    need(
        any(len(s.split()) > 1 and s.split()[1] == fingerprint for s in active),
        "Administrator key is not enrolled on this node",
    )
    label = BASE / "identity.json"
    key = BASE / "wireguard.key"
    state = stored()
    if label.exists():
        old = load(label)
        need(
            old["node"] == node and old["ssh_user"] == admin and old["ssh_key"] == fingerprint,
            "Installed identity is bound to another node or SSH key",
        )
    if rotate:
        need(
            state and not state["enabled"] and not link(),
            "Suspend/revoke this node before replacing its tunnel key",
        )
    if not key.exists() or rotate:
        write(key, run("wg", "genkey").stdout)
    trusted(key)
    need(stat.S_IMODE(key.stat().st_mode) == 0o600, "WireGuard private key must be mode 0600")
    pub = wgkey(run("wg", "pubkey", data=key.read_text()).stdout.strip())
    receipt = dict(
        node=node,
        ssh_user=admin,
        ssh_key=fingerprint,
        host_key=fingerprint_key(Path("/etc/ssh/ssh_host_ed25519_key.pub")),
        public_key=pub,
    )
    write(label, json.dumps(receipt, sort_keys=True))
    return receipt


def identities(p, folder):
    mine = load(folder / (p["local"]["node"] + ".json"))
    other = load(folder / (p["peer"]["node"] + ".json"))
    for role, r in [("local", mine), ("peer", other)]:
        need(
            r["node"] == p[role]["node"] and r["ssh_user"] == p[role]["user"],
            "Public identity does not match the configured node",
        )
        wgkey(r["public_key"])
        for k in ("ssh_key", "host_key"):
            need(re.fullmatch(r"SHA256:[A-Za-z0-9+/]{43}", r[k]), "Invalid SSH fingerprint")
    need(mine == load(BASE / "identity.json"), "The local public receipt differs from this node")
    need(
        all(mine[k] != other[k] for k in ("public_key", "ssh_key", "host_key")),
        "Nodes share keys; provision independent identities",
    )
    return mine["public_key"], other["public_key"]


def network(p):
    family = "ip6" if address(p["peer"]["endpoint"]).version == 6 else "ip"
    return f'iifname "{p["local"]["underlay"]}" {family} saddr {p["peer"]["endpoint"]} udp dport {p["udp_port"]}'


def rules(p, enabled):
    inp = []
    fwd = []
    out = []
    if enabled:
        inp.append(network(p) + " accept")
    iface = p["local"]["underlay"]
    if iface != p["local"]["external"]:
        family = "ip6" if ":" in p["peer"]["endpoint"] else "ip"
        if enabled:
            out.append(
                f'oifname "{iface}" {family} daddr {p["peer"]["endpoint"]} udp sport {p["udp_port"]} udp dport {p["udp_port"]} accept'
            )
        for field, rows in (("iifname", inp), ("oifname", out)):
            rows.append(
                f'{field} "{iface}" meta l4proto ipv6-icmp icmpv6 type {{ nd-neighbor-solicit, nd-neighbor-advert }} accept'
            )
            rows.append(f'{field} "{iface}" drop')
        fwd.extend([f'iifname "{iface}" drop', f'oifname "{iface}" drop'])
    inp.append("udp dport " + str(p["udp_port"]) + " drop")
    fwd.append(
        f'iifname "{p["local"]["external"]}" ct direction original meta l4proto udp ct original proto-dst {p["udp_port"]} drop'
    )
    for local, peer in zip(p["local"]["ips"], p["peer"]["ips"]):
        fam = "ip6" if ":" in local else "ip"
        src = f'iifname "{DEVICE}" {fam} saddr {peer} '
        # Overlay IPs can never be used to reach local services through the public NIC.
        # Locally initiated Docker hairpin connections return through a bridge.
        # Reject new off-tunnel requests but keep those conntracked replies usable.
        inp.append(
            f'iifname != "{DEVICE}" {fam} daddr {local} ct direction reply ct state established,related accept'
        )
        inp.append(f'iifname != "{DEVICE}" iifname != "lo" {fam} daddr {local} drop')
        fwd.append(
            f'iifname != "{DEVICE}" ct direction original ct original {fam} daddr {local} drop'
        )
        if not enabled:
            continue
        safe = src + f"{fam} daddr {local} "
        inp.append(safe + "ct state established,related accept")
        inp.append(safe + "meta l4proto " + ("ipv6-icmp" if fam == "ip6" else "icmp") + " accept")
        if p["tcp_ports"]:
            ports = "{ " + ", ".join(map(str, p["tcp_ports"])) + " }"
            inp.append(safe + "tcp dport " + ports + " accept")
            fwd.append(
                src
                + "ct status dnat ct original "
                + fam
                + " daddr "
                + local
                + " meta l4proto tcp ct original proto-dst "
                + ports
                + " accept"
            )
    inp.append(f'iifname "{DEVICE}" drop')
    if enabled:
        fwd.append(f'oifname "{DEVICE}" ct state established,related accept')
    fwd += [f'iifname "{DEVICE}" drop', f'oifname "{DEVICE}" drop']

    def chain(name, hook, children):
        return (
            " chain "
            + name
            + " {\n  type filter hook "
            + hook
            + " priority -20; policy accept;\n  "
            + "\n  ".join(children)
            + "\n }\n"
        )

    return (
        "table inet "
        + TABLE
        + " {\n"
        + chain("input_peer", "input", inp)
        + chain("forward_peer", "forward", fwd)
        + chain("output_underlay", "output", out)
        + "}\n"
    )


def table(name=TABLE):
    j = json.loads(run("nft", "-j", "list", "tables").stdout)
    exists = any(
        r.get("table", {}).get("family") == "inet" and r["table"]["name"] == name
        for r in j["nftables"]
    )
    return run("nft", "list", "table", "inet", name).stdout if exists else ""


def filter_set(text, dry=False):
    batch = ("delete table inet " + TABLE + "\n" if table() else "") + text
    run("nft", *(["--check"] if dry else []), "-f", "-", data=batch)


def link():
    return (Path("/sys/class/net") / DEVICE).exists()


def managed_link(node):
    if link():
        need(
            (Path("/sys/class/net") / DEVICE / "ifalias").read_text().strip()
            == "stack-security-pair-" + node,
            "Conflicting interface ownership",
        )


def preflight(p):
    conf = load(SINGLE / "confirmed.json")
    need(
        not (SINGLE / "pending.json").exists()
        and conf["profile"]["admin"] == p["local"]["user"]
        and table("stack_security_1vps") == conf["observed_table"],
        "Confirm matching single-host SSH/firewall policy on this node first",
    )
    need(
        conf["profile"]["interface"] == p["local"]["external"],
        "Public interface differs from the confirmed single-host profile",
    )
    if p["local"]["external"] == p["local"]["underlay"]:
        need(
            conf["profile"].get("tunnel_peer") == p["peer"]["endpoint"]
            and conf["profile"].get("tunnel_port") == p["udp_port"],
            "Confirm exact peer UDP exception in the single-host profile",
        )
    route = json.loads(run("ip", "-j", "route", "get", p["peer"]["endpoint"]).stdout)
    need(
        route and route[0].get("dev") == p["local"]["underlay"],
        "Underlay route differs from configured interface",
    )
    for ip in p["local"]["ips"] + p["peer"]["ips"]:
        a = address(ip)
        routes = json.loads(
            run(
                "ip", "-j", "-6" if a.version == 6 else "-4", "route", "show", "table", "all"
            ).stdout
        )
        for r in routes:
            prefix = r.get("dst", "default")
            if prefix in ("default", "ff00::/8") or r.get("dev") == DEVICE:
                continue
            try:
                conflict = a in ipaddress.ip_network(prefix, strict=False)
            except ValueError:
                continue
            need(not conflict, "Overlay address collides with an existing local route")
    managed_link(p["local"]["node"])


def shutdown(p):
    managed_link(p["local"]["node"])
    if link():
        run("ip", "link", "del", "dev", DEVICE)


def configure(s):
    p = s["profile"]
    managed_link(p["local"]["node"])
    filter_set(rules(p, s["enabled"]))
    if not s["enabled"]:
        shutdown(p)
        return
    if not link():
        run("ip", "link", "add", "dev", DEVICE, "type", "wireguard")
        try:
            run(
                "ip",
                "link",
                "set",
                "dev",
                DEVICE,
                "alias",
                "stack-security-pair-" + p["local"]["node"],
            )
        except BaseException:
            run("ip", "link", "del", "dev", DEVICE)
            raise
    # Start from an empty peer set; never carry old peers/keys across reconfiguration.
    for prior in run("wg", "show", DEVICE, "peers").stdout.split():
        if prior != s["peer_key"]:
            run("wg", "set", DEVICE, "peer", prior, "remove")
    remote = p["peer"]["endpoint"]
    endpoint = ("[" + remote + "]" if ":" in remote else remote) + ":" + str(p["udp_port"])
    allowed = [ip + ("/128" if ":" in ip else "/32") for ip in p["peer"]["ips"]]
    key = BASE / "wireguard.key"
    trusted(key)
    need(
        stat.S_IMODE(key.stat().st_mode) == 0o600
        and wgkey(run("wg", "pubkey", data=key.read_text()).stdout.strip()) == s["local_key"],
        "Local tunnel identity differs from its receipt",
    )
    run(
        "wg",
        "set",
        DEVICE,
        "private-key",
        str(key),
        "listen-port",
        str(p["udp_port"]),
        "peer",
        s["peer_key"],
        "endpoint",
        endpoint,
        "allowed-ips",
        ",".join(allowed),
        "persistent-keepalive",
        "25",
    )
    for local in p["local"]["ips"]:
        run(
            "ip",
            "addr",
            "replace",
            local + ("/128" if ":" in local else "/32"),
            "dev",
            DEVICE,
            *(["nodad"] if ":" in local else []),
        )
    run("ip", "link", "set", DEVICE, "up")
    for prefix in allowed:
        run("ip", "route", "replace", prefix, "dev", DEVICE)


def wire_readback(s):
    p = s["profile"]
    managed_link(p["local"]["node"])
    need(
        link() and run("wg", "show", DEVICE, "public-key").stdout.strip() == s["local_key"],
        "Wrong local tunnel key",
    )
    need(
        run("wg", "show", DEVICE, "peers").stdout.split() == [s["peer_key"]],
        "Unexpected or missing tunnel peer",
    )
    elems = run("wg", "show", DEVICE, "allowed-ips").stdout.strip().replace(",", " ").split()
    expected = {ip + ("/128" if ":" in ip else "/32") for ip in p["peer"]["ips"]}
    need(
        elems and elems[0] == s["peer_key"] and set(elems[1:]) == expected,
        "AllowedIPs differ from pinned peer addresses",
    )
    need(
        run("wg", "show", DEVICE, "listen-port").stdout.strip() == str(p["udp_port"]),
        "Tunnel listener differs",
    )
    addresses = json.loads(run("ip", "-j", "addr", "show", "dev", DEVICE).stdout)
    actual = {
        a["local"]
        for it in addresses
        for a in it.get("addr_info", [])
        if a.get("scope") == "global"
    }
    need(actual == set(p["local"]["ips"]), "Unexpected overlay address")
    for ip in p["peer"]["ips"]:
        route = json.loads(run("ip", "-j", "route", "get", ip).stdout)
        need(route and route[0].get("dev") == DEVICE, "Peer route escaped the tunnel")


def install_boot():
    p = Path(__file__).absolute()
    trusted(p)
    trusted(UNIT.parent, True)
    need(
        not UNIT.is_symlink() and (not UNIT.exists() or UNIT.read_text() == BOOT),
        "Unmanaged systemd unit",
    )
    if (BASE / "control.py").exists():
        need(
            (BASE / "control.py").read_bytes() == p.read_bytes(),
            "Review installed control script before upgrading",
        )
    write(BASE / "control.py", p.read_text())
    write(UNIT, BOOT, 0o644)
    run("systemctl", "daemon-reload")
    run("systemctl", "enable", UNIT.name)


def apply(p, folder):
    local, peer = identities(p, folder)
    prior = stored()
    preflight(p)
    active = table()
    need(
        not prior or prior.get("observed_table") == active,
        "Managed pair firewall drift; review before applying",
    )
    need(prior or (not active and not link()), "Unmanaged pair firewall/interface already exists")
    banned = prior.get("revoked", []) if prior else []
    need(peer not in banned, "This peer key was revoked; exchange a fresh public identity")
    s = {"profile": p, "enabled": True, "local_key": local, "peer_key": peer, "revoked": banned}
    if prior and all(prior.get(k) == v for k, v in s.items()):
        wire_readback(s)
        need(
            run("systemctl", "is-enabled", UNIT.name).stdout.strip() == "enabled",
            "Boot policy drift",
        )
        return "already_configured"
    filter_set(rules(p, True), dry=True)
    install_boot()
    if prior and prior["profile"] != p:
        shutdown(prior["profile"])
    try:
        configure(s)
        wire_readback(s)
        s["observed_table"] = table()
        save(s)
    except BaseException:
        if prior:
            shutdown(p)
            configure(prior)
        else:
            shutdown(p)
            if table():
                filter_set("")
        raise
    return "configured_verify_both_directions"


def disable(permanent):
    s = stored()
    need(s, "No pair profile installed")
    s["enabled"] = False
    if permanent:
        s["revoked"] = sorted(set(s["revoked"] + [s["peer_key"]]))
    save(s)  # A reboot cannot revive the retired peer.
    try:
        configure(s)
    finally:
        shutdown(s["profile"])
    s["observed_table"] = table()
    save(s)
    return "peer_revoked" if permanent else "suspended"


def verify():
    s = stored()
    need(s and s["enabled"], "Private link is suspended or revoked")
    preflight(s["profile"])
    wire_readback(s)
    need(table() == s["observed_table"], "Pair firewall drift")
    for ip in s["profile"]["peer"]["ips"]:
        need(
            run(
                "ping",
                *(["-6"] if ":" in ip else ["-4"]),
                "-n",
                "-c",
                "1",
                "-W",
                "3",
                "-I",
                DEVICE,
                ip,
                check=False,
            ).returncode
            == 0,
            "Peer unreachable; keep current writer and inspect both nodes",
        )
    row = run("wg", "show", DEVICE, "latest-handshakes").stdout.split()
    need(
        len(row) == 2 and row[0] == s["peer_key"] and 0 <= time.time() - int(row[1]) <= 180,
        "Missing fresh authenticated peer handshake",
    )
    return "authenticated_peer_reachable"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cli = parser.add_subparsers(required=True, dest="action")
    for n in ("plan", "apply"):
        a = cli.add_parser(n)
        a.add_argument("--config", type=Path, required=True)
        a.add_argument("--node", choices=["A", "B"], required=True)
        if n == "apply":
            a.add_argument("--identity-dir", type=Path, required=True)
    for n in ("keygen", "rotate-key"):
        a = cli.add_parser(n)
        a.add_argument("--node", choices=["A", "B"], required=True)
        a.add_argument("--admin-user", required=True)
        a.add_argument("--admin-key-fingerprint", required=True)
    for n in ("verify", "suspend", "revoke", "boot"):
        cli.add_parser(n)
    a = parser.parse_args()
    if a.action == "plan":
        p = profile(load(a.config), a.node)
        print(rules(p, True))
        return
    need(
        sys.platform.startswith("linux") and os.getuid() == 0, "Run on the selected node with sudo"
    )
    import fcntl

    trusted(BASE.parent, True)
    BASE.mkdir(mode=0o700, exist_ok=True)
    trusted(BASE, True)
    need(stat.S_IMODE(BASE.stat().st_mode) == 0o700, "Private state directory must be 0700")
    with (BASE / "lock").open("a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        if a.action in ("keygen", "rotate-key"):
            print(
                json.dumps(
                    identity(
                        a.node, a.admin_user, a.admin_key_fingerprint, a.action == "rotate-key"
                    ),
                    sort_keys=True,
                )
            )
            return
        if a.action == "apply":
            trusted(a.config)
            trusted(a.identity_dir, True)
            for label in ("A", "B"):
                trusted(a.identity_dir / (label + ".json"))
            out = apply(profile(load(a.config), a.node), a.identity_dir)
        elif a.action == "verify":
            out = verify()
        elif a.action in ("revoke", "suspend"):
            out = disable(a.action == "revoke")
        else:
            s = stored()
            if s:
                if s["enabled"]:
                    preflight(s["profile"])
                configure(s)
            out = "boot_ready"
        print(
            json.dumps(
                {
                    "outcome": out,
                    "observed_at": dt.datetime.now(dt.timezone.utc).isoformat(),
                    "template_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                },
                sort_keys=True,
            )
        )


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        detail = (
            str(exc)
            if isinstance(exc, PolicyError)
            else (
                Path(exc.cmd[0]).name + " exit " + str(exc.returncode)
                if isinstance(exc, subprocess.CalledProcessError)
                else type(exc).__name__
            )
        )
        print(json.dumps({"status": "error", "detail": detail}), file=sys.stderr)
        sys.exit(1)
