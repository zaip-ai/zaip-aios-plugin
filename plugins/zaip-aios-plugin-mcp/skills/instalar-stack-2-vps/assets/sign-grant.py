"""Sign a short-lived node grant after the external controller has verified fencing/recovery."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('key',type=Path,help='Private signing key on the independent authority only')
    parser.add_argument('verified_grant',type=Path,help='Grant supplied by the verified controller adapter')
    args=parser.parse_args()
    grant=json.loads(args.verified_grant.read_bytes())
    if grant.get('peer_fenced') is not True or (not grant.get('initial') and grant.get('recovery_verified') is not True):
        parser.error('verified fence and recovery required')
    if not time.time()<grant['expires']<=time.time()+300:parser.error('expiry exceeds five minutes')
    body=json.dumps(grant,sort_keys=True,separators=(',',':')).encode()
    sig=subprocess.check_output(['ssh-keygen','-Y','sign','-f',str(args.key),'-n','stack-pair'],input=body)
    print(json.dumps({'grant':grant,'signature':sig.decode()}))


if __name__=='__main__':main()
