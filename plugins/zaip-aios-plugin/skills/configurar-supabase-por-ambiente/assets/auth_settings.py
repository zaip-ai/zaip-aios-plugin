"""Manage Auth redirects for one explicit Supabase project. Output has no tokens."""
import argparse
import json
import os
from pathlib import Path
import urllib.request
from urllib.parse import urlsplit


def changes(current, target, replace_site=False):
    if not isinstance(current.get('uri_allow_list'), str) or not isinstance(current.get('site_url'), str):
        raise ValueError('Resposta Auth inesperada')
    if current['site_url'].rstrip('/') != target['site_url'] and not replace_site:
        raise ValueError('Site URL existente difere. Revise o impacto antes de usar --replace-site-url.')
    urls = [s.strip() for s in current['uri_allow_list'].split(',') if s.strip()]
    # Keep all pre-existing OAuth callbacks. Never silently adopt cross-environment redirects.
    for url in urls:
        host = urlsplit(url).hostname
        if not host or any(c in host for c in '*?[]') or host in target['other_hosts']:
            raise ValueError('Redirect entre ambientes encontrado. Corrija o conflito na origem.')
    merged = list(dict.fromkeys(urls + target['redirects']))
    return {'site_url':target['site_url'], 'uri_allow_list':','.join(merged)}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def update(target, transport, apply=False, replace_site=False):
    current = transport('GET', None)
    desired = changes(current, target, replace_site)
    fields = [k for k,v in desired.items() if current[k] != v]
    if apply and fields:
        # Recheck both managed fields before replacing the allowlist.
        expected = transport('GET', None)
        if any(expected[k] != current[k] for k in desired):
            raise ValueError('Configuração mudou após a leitura. Refaça o plano.')
        transport('PATCH', desired)
        result = transport('GET', None)
        if any(result.get(k) != v for k,v in desired.items()):
            raise ValueError('Readback Auth divergente.')
    return fields


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('env',choices=['beta','prod'])
    parser.add_argument('--apply',action='store_true')
    parser.add_argument('--replace-site-url',action='store_true')
    args=parser.parse_args()
    target=json.loads((Path(__file__).parent/'environments.json').read_text())[args.env]
    if target['example_only']:
        parser.error('Preencha o project_ref real deste ambiente e gere novamente.')
    endpoint='https://api.supabase.com/v1/projects/'+target['project_ref']+'/config/auth'
    token=os.environ['SUPABASE_ACCESS_TOKEN']
    opener=urllib.request.build_opener(NoRedirect())
    def http(method, payload):
        req=urllib.request.Request(endpoint,method=method,data=None if payload is None else json.dumps(payload).encode(),
                     headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'})
        with opener.open(req,timeout=15) as response:
            raw=response.read()
        return json.loads(raw) if raw else {}
    print(json.dumps({'environment':args.env,'project_ref':target['project_ref'],'apply':args.apply,
                      'fields':update(target,http,args.apply,args.replace_site_url)}))


if __name__ == '__main__':
    main()
