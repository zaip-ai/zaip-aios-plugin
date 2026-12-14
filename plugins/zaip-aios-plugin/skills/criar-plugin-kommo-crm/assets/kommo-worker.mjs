// Modelo de servidor MCP para um ChatGPT Site privado, uma conta Kommo e um operador.
const tools = [
  {
    name: "consultar_conta_kommo",
    description: "Consulta o ID e o nome da conta Kommo configurada.",
    inputSchema: {type: "object", properties: {}, additionalProperties: false},
    annotations: {readOnlyHint: true},
  },
  {
    name: "consultar_lead_kommo",
    description: "Consulta nome, funil e etapa de um lead específico pelo ID.",
    inputSchema: {
      type: "object",
      properties: {id: {type: "integer", minimum: 1}},
      required: ["id"],
      additionalProperties: false,
    },
    annotations: {readOnlyHint: true},
  },
];

const serverInfo = {name: "kommo-crm", version: "1.0.0"};
const capabilities = {tools: {}};
const protocol = "2026-07-28";

function json(value, status = 200) {
  return Response.json(value, {status, headers: {"Cache-Control": "no-store"}});
}

function toolResult(text, isError = false) {
  return {content: [{type: "text", text}], isError};
}

async function queryKommo(name, args, request, env) {
  const visitor = request.headers.get("oai-authenticated-user-id");
  if (!visitor || visitor !== env.KOMMO_SITE_USER_ID) {
    return toolResult("Identidade sem acesso a esta conexão Kommo.", true);
  }
  const tenant = env.KOMMO_SUBDOMAIN ?? "";
  if (!/^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(tenant) || !env.KOMMO_ACCESS_TOKEN) {
    return toolResult("Configuração da conta Kommo pendente no Site.", true);
  }
  if (!args || typeof args !== "object" || Array.isArray(args)) {
    return toolResult("Argumentos inválidos.", true);
  }
  let path;
  if (name === "consultar_conta_kommo" && Object.keys(args).length === 0) {
    path = "account";
  } else if (name === "consultar_lead_kommo" && Object.keys(args).length === 1 &&
             Number.isSafeInteger(args.id) && args.id > 0) {
    path = "leads/" + args.id;
  } else {
    return toolResult("Verifique a ferramenta e seus argumentos.", true);
  }
  try {
    const res = await fetch(`https://${tenant}.kommo.com/api/v4/${path}`, {
      headers: {Authorization: "Bearer " + env.KOMMO_ACCESS_TOKEN, Accept: "application/json"},
      redirect: "error",
    });
    if (!res.ok) return toolResult("Kommo respondeu HTTP " + res.status + ".", true);
    const data = await res.json();
    if (!Number.isSafeInteger(data.id) || (name === "consultar_lead_kommo" && data.id !== args.id)) {
      return toolResult("Resposta inesperada do Kommo.", true);
    }
    const result = {id: data.id, name: data.name};
    if (name === "consultar_lead_kommo") {
      result.pipeline_id = data.pipeline_id;
      result.status_id = data.status_id;
    }
    return toolResult(JSON.stringify(result));
  } catch {
    return toolResult("Falha ao consultar o Kommo. Confira o subdomínio e tente novamente.", true);
  }
}

export default {
  async fetch(request, env) {
    const path = new URL(request.url).pathname;
    if (path === "/" && request.method === "GET") {
      const user = request.headers.get("oai-authenticated-user-id");
      return json(user ? {site_user_id: user} : {message: "Entre neste Site privado."}, user ? 200 : 401);
    }
    if (path !== "/mcp") return new Response(null, {status: 404});
    if (request.method !== "POST") return new Response(null, {status: 405, headers: {Allow: "POST"}});
    let msg;
    try { msg = await request.json(); }
    catch { return json({jsonrpc: "2.0", id: null, error: {code: -32700, message: "JSON inválido"}}, 400); }
    if (msg?.jsonrpc !== "2.0" || typeof msg.method !== "string") {
      return json({jsonrpc: "2.0", id: null, error: {code: -32600, message: "Requisição inválida"}}, 400);
    }
    if (msg.id === undefined) return new Response(null, {status: 202});
    const reply = {jsonrpc: "2.0", id: msg.id};
    switch (msg.method) {
      case "server/discover":
        reply.result = {supportedVersions: [protocol], capabilities, serverInfo};
        break;
      case "initialize":
        reply.result = {protocolVersion: protocol, capabilities, serverInfo};
        break;
      case "tools/list":
        reply.result = {tools};
        break;
      case "tools/call":
        reply.result = await queryKommo(msg.params?.name, msg.params?.arguments ?? {}, request, env);
        break;
      default:
        reply.error = {code: -32601, message: "Método desconhecido"};
    }
    return json(reply);
  },
};
