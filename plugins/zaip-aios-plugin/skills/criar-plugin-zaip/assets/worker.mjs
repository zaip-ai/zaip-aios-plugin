const support = "https://plugin.zaip.com.br/mcp-codex";

export default {
  fetch(request, env) {
    if (request.url !== env.ENDPOINT) return new Response(null, { status: 404 });
    return env.SUPORTE.fetch(new Request(support, request));
  },
};
