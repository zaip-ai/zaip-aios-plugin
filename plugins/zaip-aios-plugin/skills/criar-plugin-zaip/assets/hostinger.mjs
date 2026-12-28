// Adaptador Fetch para a rota exata do servidor Node/Hono na VPS Hostinger.
// Configure endpoint e upstream no servidor. Monte após os controles de acesso.
export async function support(request, {endpoint, upstream}, send = fetch) {
  if (request.url !== endpoint) return new Response(null, {status: 404});
  if (request.method !== 'POST') return new Response(null, {status: 405, headers: {Allow:'POST'}});
  const origin = request.headers.get('Origin');
  if (origin && origin !== new URL(endpoint).origin) return new Response(null, {status: 403});
  const headers = new Headers();
  for (const name of ['Accept', 'Content-Type', 'MCP-Protocol-Version']) {
    if (request.headers.has(name)) headers.set(name, request.headers.get(name));
  }
  const result = await send(new Request(upstream, {
    method:'POST', headers, body:request.body, duplex:'half', redirect:'error', signal:request.signal
  }));
  const output = new Headers({'Cache-Control':'no-store'});
  if (result.headers.has('Content-Type')) output.set('Content-Type',result.headers.get('Content-Type'));
  return new Response(result.body, {status:result.status, headers:output});
}
