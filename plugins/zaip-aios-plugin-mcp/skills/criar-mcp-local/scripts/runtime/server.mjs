import { createInterface } from "node:readline";
import { readFile } from "node:fs/promises";
import { randomUUID } from "node:crypto";
import { settings, validate, jsonRequest } from "./io.mjs";

const provider = process.argv[2];
let tools;
if (["google-ads", "meta-ads", "kommo"].includes(provider)) {
  ({ tools } = await import("./" + provider + ".mjs"));
} else if (provider === "adapter") {
  const { buildAdapter } = await import("./adapter.mjs");
  tools = buildAdapter(JSON.parse(await readFile(new URL("./definition.json", import.meta.url), "utf8")));
} else throw new Error("Servidor MCP desconhecido.");

const versions = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"];
const send = (message) => process.stdout.write(JSON.stringify({ jsonrpc: "2.0", ...message }) + "\n");
const result = (value, isError = false) => ({ isError, content: [{ type: "text", text: JSON.stringify(value) }] });
let initialized = false;
let interactive = false;
let writing = false;
let approval;
const active = new Map();
function confirm(proposal, requestId, signal) {
  signal.throwIfAborted();
  if (!interactive) throw new Error("O cliente precisa oferecer confirmação interativa MCP para aplicar a mudança.");
  const id = randomUUID();
  return new Promise((resolve) => {
    function finish(accepted) { clearTimeout(timeout); approval = undefined; resolve(accepted); }
    const timeout = setTimeout(() => finish(false), 45000);
    approval = { id, finish, requestId };
    send({ id, method: "elicitation/create", params: {
      message: "Autorizar esta alteração específica?\n" + JSON.stringify(proposal, null, 2),
      requestedSchema: { type: "object", properties: { aprovar: { type: "boolean", title: "Aprovar esta alteração", default: false } }, required: ["aprovar"] }
    } });
  });
}

async function handle(message) {
  const { method, id, params = {} } = message;
  if (message.jsonrpc !== "2.0") return;
  if (!method) {
    if (approval && id === approval.id) approval.finish(message.result?.action === "accept" && message.result?.content?.aprovar === true);
    return;
  }
  if (id === undefined) {
    if (method === "notifications/cancelled") {
      active.get(params.requestId)?.abort();
      if (approval && params.requestId === approval.requestId) approval.finish(false);
    }
    return;
  }
  function reply(value) { send({ id, result: value }); }
  if (method === "initialize" && !initialized) {
    initialized = true;
    const elicitation = params.capabilities?.elicitation;
    interactive = !!elicitation && (Object.keys(elicitation).length === 0 || Object.hasOwn(elicitation, "form"));
    return reply({ protocolVersion: versions.includes(params.protocolVersion) ? params.protocolVersion : versions[0],
      serverInfo: { name: "zaip-" + provider, version: "1.0.0" }, capabilities: { tools: {} } });
  }
  if (method === "ping") return reply({});
  if (!initialized) return send({ id, error: { code: -32600, message: "Inicialização pendente." } });
  if (method === "tools/list") {
    return reply({ tools: Object.entries(tools).map(([name, tool]) => ({
      name, description: tool.description, inputSchema: tool.inputSchema,
      annotations: { readOnlyHint: tool.readOnly, destructiveHint: !tool.readOnly, openWorldHint: true }
    })) });
  }
  if (method !== "tools/call") return send({ id, error: { code: -32601, message: "Método desconhecido." } });
  if (!Object.hasOwn(tools, params.name)) return send({ id, error: { code: -32602, message: "Ferramenta desconhecida." } });
  const tool = tools[params.name];
  if (active.has(id)) return send({ id, error: { code: -32600, message: "ID em uso." } });
  const controller = new AbortController();
  active.set(id, controller);
  let locked = false;
  try {
    const args = params.arguments ?? {};
    validate(tool.inputSchema, args);
    if (!tool.readOnly) {
      if (!interactive || writing) throw new Error("A escrita requer um cliente interativo e uma alteração por vez.");
      locked = writing = true;
    }
    const ctx = { env: await settings(), request: (...args) => {
      controller.signal.throwIfAborted();
      return jsonRequest(...args);
    }, confirm: (proposal) => confirm(proposal, id, controller.signal) };
    reply(result(await tool.run(args, ctx)));
  } catch (error) {
    reply(result(error.message, true));
  } finally {
    active.delete(id);
    if (locked) writing = false;
  }
}
const input = createInterface({ input: process.stdin, crlfDelay: Infinity });
input.on("line", (line) => {
  let message;
  try { message = JSON.parse(line); } catch { return send({ id: null, error: { code: -32700, message: "JSON inválido." } }); }
  if (message && typeof message === "object") handle(message).catch(() =>
    send({ id: message.id ?? null, error: { code: -32603, message: "Falha ao processar a mensagem." } }));
});
input.on("close", () => {
  for (const controller of active.values()) controller.abort();
  approval?.finish(false);
});
