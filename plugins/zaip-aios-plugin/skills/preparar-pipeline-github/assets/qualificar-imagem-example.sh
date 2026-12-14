#!/usr/bin/env bash
# Qualify the generated example image before pushing it to GHCR.
set -eu -o pipefail
if [ "$#" -ne 1 ]; then exit 2; fi
image=$1
id=$(docker run -d --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges -e APP_ENV=beta -e APP_ROLE=example "$image")
trap 'docker rm -f "$id" >/dev/null' EXIT
for attempt in $(seq 1 20); do
  if docker exec "$id" python3 -c 'import sys,urllib.request; sys.exit(urllib.request.urlopen("http://127.0.0.1:8080/healthz",timeout=2).status != 200)' 2>/dev/null; then
    exit 0
  fi
  sleep 1
done
exit 1
