// Public documentation only. API traffic uses separate, more specific Worker routes.
const assets = new Set(['/docs/', '/docs/iniciar.js', '/docs/vendor/swagger-ui.css',
  '/docs/vendor/swagger-ui-bundle.js', '/openapi.json']);

export async function handle(request, env, upstream = fetch) {
  const url = new URL(request.url);
  if (url.protocol !== 'https:' || url.hostname !== env.API_HOST) return new Response(null, { status: 404 });
  if (!['GET', 'HEAD'].includes(request.method)) return new Response(null, { status: 405, headers: { Allow: 'GET, HEAD' } });
  if (['/doc', '/docs'].includes(url.pathname)) return Response.redirect('https://' + env.API_HOST + '/docs/', 308);
  if (!assets.has(url.pathname)) return new Response(null, { status: 404 });
  const source = new URL('https://' + env.DOCS_HOST);
  source.pathname = url.pathname;
  const result = await upstream(new Request(source, {method: request.method, redirect: 'manual'}));
  if (result.status >= 300 && result.status < 400) return new Response(null, {status: 502});
  const headers = new Headers();
  for (const key of ['content-type','cache-control','etag','last-modified']) {
    if (result.headers.has(key)) headers.set(key, result.headers.get(key));
  }
  headers.set('X-Content-Type-Options', 'nosniff');
  return new Response(request.method === 'HEAD' ? null : result.body, {status: result.status, headers});
}
export default { fetch(request, env) { return handle(request, env); } };
