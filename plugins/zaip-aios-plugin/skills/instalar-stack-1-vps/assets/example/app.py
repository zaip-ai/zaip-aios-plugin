"""Synthetic product service. The private Core authorizes its own environment."""
import hmac
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import signal
from pathlib import Path

ENV = os.environ["APP_ENV"]
ROLE = os.environ["APP_ROLE"]
if ENV not in {"beta","prod"} or ROLE not in {"example","core"}:
    raise ValueError("invalid runtime identity")


class Handler(BaseHTTPRequestHandler):
    timeout = 5

    def log_message(self, *args):
        pass  # Demo endpoints do not collect headers or request data.

    def reply(self, code, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def authorized(self, file):
        key = (self.server.secret_dir/file).read_text().strip()
        return bool(key) and hmac.compare_digest(self.headers.get("Authorization",""),"Bearer "+key)

    def do_GET(self):
        if self.path == "/healthz":
            return self.reply(200,{"service":ROLE,"environment":ENV})
        if ROLE == "core" and self.path == "/internal/identity":
            if not self.authorized("core-token"):
                return self.reply(401,{})
            return self.reply(200,{"service":"core","environment":ENV,"caller":"example"})
        if ROLE == "example" and self.path == "/v1/example":
            if not self.authorized("api-token"):
                return self.reply(401,{})
            key = (self.server.secret_dir/"core-token").read_text().strip()
            client = HTTPConnection(*self.server.core_address,timeout=3)
            try:
                client.request("GET","/internal/identity",headers={"Authorization":"Bearer "+key})
                res = client.getresponse()
                expected = {"service":"core","environment":ENV,"caller":"example"}
                if res.status == 200 and json.loads(res.read(2048)) == expected:
                    return self.reply(200,expected)
            except (ValueError,OSError):
                pass
            finally:
                client.close()
            return self.reply(503,{"error":"core_unavailable"})
        self.reply(404,{})


def server(address=("0.0.0.0",8080), *, secret_dir=Path("/run/secrets"), core_address=("core",8080)):
    http = ThreadingHTTPServer(address,Handler)
    http.daemon_threads = False
    http.secret_dir = secret_dir
    http.core_address = core_address
    return http


def serve(http):
    stopping = False

    def stop(signum, frame):
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGTERM, stop)
    http.timeout = 0.25
    with http:
        while not stopping:
            http.handle_request()


if __name__ == "__main__":
    serve(server())
