"""Functional checks. Credentials come from a private operator plan and never enter receipts."""
import base64
import hashlib
import hmac
import json
import struct
import time
import urllib.error
import urllib.parse
import urllib.request


def http(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    # No proxy even if an operator previously configured one.
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    with op.open(req,timeout=8) as r:
        body = r.read(4 * 1024 * 1024 + 1)
        if len(body) > 4 * 1024 * 1024:
            raise ValueError("unexpected response size")
        return body


class ProbeFailed(Exception):
    """Public diagnostic code without credentials, provider bodies, or sensitive paths."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def kuma(base, cfg):
    endpoint = base + ":3001/socket.io/?EIO=4&transport=polling"
    opened = http(endpoint).decode()
    if not opened.startswith("0"):
        raise ValueError("Kuma handshake")
    endpoint += "&sid=" + urllib.parse.quote(json.loads(opened[1:])["sid"], safe="")
    def post(payload):
        return http(endpoint, payload.encode(), {"Content-Type":"text/plain;charset=UTF-8"})
    post("40")
    for _ in range(5):
        if any(packet.startswith('42["info",') or packet.startswith('42["loginRequired"')
               for packet in http(endpoint).decode().split("\x1e")):
            break
    else:
        raise ValueError("Kuma login handlers unavailable")
    auth = {"username":cfg["username"], "password":cfg["password"]}
    post("421" + json.dumps(["login",auth],separators=(",",":")))
    challenge, signed, count, cycles = False, False, None, 0
    while cycles < 25 and not (signed and count is not None):
        cycles += 1
        for packet in http(endpoint).decode().split("\x1e"):
            if packet == "2":
                post("3")
            if packet.startswith("431"):
                reply = json.loads(packet[3:])[0]
                if reply.get("ok") or not reply.get("tokenRequired"):
                    raise ValueError("expected an MFA challenge")
                challenge = True
                seed = cfg["totp_seed"].replace(" ","").upper()
                raw = base64.b32decode(seed + "=" * (-len(seed) % 8))
                digest = hmac.digest(raw,struct.pack(">Q",int(time.time())//30),"sha1")
                off = digest[-1] & 15
                auth["token"] = str((int.from_bytes(digest[off:off+4],"big") & 0x7fffffff)%1000000).zfill(6)
                post("422" + json.dumps(["login",auth],separators=(",",":")))
            if packet.startswith("432"):
                signed = bool(json.loads(packet[3:])[0].get("ok"))
                if not signed:
                    raise ValueError("MFA login rejected")
            if packet.startswith("42["):
                event = json.loads(packet[2:])
                if event[0] == "monitorList":
                    count = len(event[1])
    if not challenge or not signed or count != cfg["monitor_count"]:
        raise ValueError("Kuma account or monitor set mismatch")


def vault(base, cfg):
    base += ":8080"
    payload = json.dumps({"clientId":cfg["client_id"],"clientSecret":cfg["client_secret"]}).encode()
    try:
        token = json.loads(http(base+"/api/v1/auth/universal-auth/login",payload,{"Content-Type":"application/json"}))["accessToken"]
    except urllib.error.HTTPError as exc:
        if 400 <= exc.code < 500 and exc.code != 429:
            raise ProbeFailed("vault-login-http-" + str(exc.code)) from None
        raise
    query = urllib.parse.urlencode({"projectId":cfg["project_id"],"environment":cfg["environment"],"secretPath":cfg.get("path","/")})
    name = urllib.parse.quote(cfg["secret_name"], safe="")
    try:
        value = json.loads(http(base+"/api/v4/secrets/"+name+"?"+query,headers={"Authorization":"Bearer "+token}))["secret"]["secretValue"]
    except urllib.error.HTTPError as exc:
        if 400 <= exc.code < 500 and exc.code != 429:
            raise ProbeFailed("vault-read-http-" + str(exc.code)) from None
        raise
    if hashlib.sha256(value.encode()).hexdigest() != cfg["value_sha256"]:
        raise ProbeFailed("vault-canary-value-mismatch")


def check_service(name, container, docker, spec, project):
    if not spec:
        return "missing-probe"
    kind = spec["kind"]
    required = {"kuma":"kuma-mfa","infisical":"vault-canary","grafana":"grafana-login",
                "vault-db":"postgres","queue-beta":"redis-canary","queue-prod":"redis-canary","vault-redis":"redis-canary"}
    if name in required and kind != required[name]:
        return "insufficient-probe"
    # Restrict native probes to known internal ports and relative paths.
    timeout = int(spec.get("timeout_seconds",300))
    if not 5 <= timeout <= 900:
        return "invalid-probe-timeout"
    deadline = time.monotonic() + timeout
    while True:
        try:
            networks = json.loads(docker("inspect","--format","{{json .NetworkSettings.Networks}}",container))
            ip = next(v["IPAddress"] for v in networks.values() if v.get("IPAddress"))
            base = "http://" + ip
            if kind == "kuma-mfa":
                kuma(base,spec)
            elif kind == "vault-canary":
                vault(base,spec)
            elif kind == "grafana-login":
                pwd = (project/".runtime/grafana-password").read_text().strip()
                hdr = {"Authorization":"Basic "+base64.b64encode(("admin:"+pwd).encode()).decode()}
                if json.loads(http(base+":3000/api/user",headers=hdr)).get("login") != "admin":
                    raise ValueError("Grafana identity")
            elif kind == "postgres":
                if docker("exec",container,"psql","-At","-U","vault","-d","vault","-c","SELECT current_database()") != "vault":
                    raise ValueError("Postgres query")
            elif kind == "redis-canary":
                # The shell receives no credentials. It reads the recovered ACL from a mounted file.
                conf = "/run/queue.conf" if name in ("queue-beta","queue-prod") else "/run/redis.conf"
                script = ('set -eu; REDISCLI_AUTH=$(awk \'$1=="requirepass"{print $2}\' "$1"); '
                          'if [ -z "$REDISCLI_AUTH" ]; then REDISCLI_AUTH=$(awk -v u="$2" \'$1=="user"&&$2==u{for(i=3;i<=NF;i++)if(substr($i,1,1)==">"){print substr($i,2);exit}}\' "$1"); fi; '
                          'export REDISCLI_AUTH; exec redis-cli --raw --user "$2" GET "$3"')
                val = docker("exec",container,"sh","-c",script,"probe",conf,spec.get("user","default"),spec["key"])
                if hashlib.sha256(val.encode()).hexdigest() != spec["value_sha256"]:
                    raise ValueError("Redis canary")
            elif kind == "http-ready":
                port = int(spec["port"])
                path = spec["path"]
                if not 1 <= port <= 65535 or not path.startswith("/") or path.startswith("//"):
                    raise ValueError("unexpected readiness URL")
                body = http(base+":"+str(port)+path)
                if spec["contains"].encode() not in body or not spec["contains"]:
                    raise ValueError("health response")
            else:
                return "unsupported-probe"
            return "verified"
        except ProbeFailed as exc:
            return str(exc)
        except (ValueError, OSError, StopIteration, KeyError, RuntimeError) as exc:
            if time.monotonic() >= deadline:
                if isinstance(exc, urllib.error.HTTPError):
                    return "timeout-http-" + str(exc.code)
                return "timeout-" + type(exc).__name__
            time.sleep(2)

