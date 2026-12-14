import { readFile } from "node:fs/promises";
import { existsSync } from "node:fs";
import { homedir } from "node:os";
import { basename, isAbsolute, join } from "node:path";
import { parseEnv } from "node:util";
import { fileURLToPath } from "node:url";

function defaultFile() {
  if (import.meta.url.endsWith("/plugins/zaip-aios-plugin/skills/criar-mcp-local/scripts/runtime/io.mjs")) {
    const checkout = fileURLToPath(new URL("../../../../../../", import.meta.url));
    if (existsSync(join(checkout, ".git")) && existsSync(join(checkout, ".agents/plugins/marketplace.json")))
      return join(checkout, ".env");
  }
  return join(homedir(), ".zaip-aios", ".env");
}

export async function settings(explicit = process.env.ZAIP_MCP_ENV_FILE) {
  const path = explicit || defaultFile();
  if (!isAbsolute(path) || basename(path) !== ".env") throw new Error("Indique o caminho absoluto do arquivo .env.");
  try {
    return parseEnv(await readFile(path, "utf8"));
  } catch {
    throw new Error("Configure o arquivo .env local antes de chamar a ferramenta.");
  }
}

export function required(env, name, pattern) {
  const value = env[name];
  if (!value || /[\r\n]/.test(value) || (pattern && !pattern.test(value))) {
    throw new Error("Confira " + name + " no .env.");
  }
  return value;
}

// Only fixed, provider-built URLs reach this boundary. Never return provider errors or headers.
export async function jsonRequest(url, init = {}, transport = fetch) {
  let response;
  try {
    response = await transport(url, { ...init, redirect: "error", signal: AbortSignal.timeout(20000) });
    if (response.ok) {
      if (response.status === 204) return null;
      const chunks = [];
      let bytes = 0;
      for await (const chunk of response.body) {
        bytes += chunk.length;
        if (bytes > 2_000_000) throw new Error();
        chunks.push(chunk);
      }
      return JSON.parse(Buffer.concat(chunks).toString("utf8"));
    }
  } catch {
    throw new Error("Falha de transporte ou resposta inválida. Consulte o estado antes de repetir uma escrita.");
  }
  throw new Error("O provedor respondeu HTTP " + response.status + ".");
}

export const id = { type: "string", pattern: "^[1-9][0-9]{0,19}$", maxLength: 20 };
export const label = { type: "string", minLength: 1, maxLength: 120 };
export const pageSize = { type: "integer", minimum: 1, maximum: 100 };

export function fields(properties = {}, requiredNames = Object.keys(properties)) {
  return { type: "object", properties, required: requiredNames, additionalProperties: false };
}

export function validate(schema, input) {
  if (!input || typeof input !== "object" || Array.isArray(input)) throw new Error("Argumentos inválidos.");
  for (const name of schema.required ?? []) {
    if (!Object.hasOwn(input, name)) throw new Error("Argumento obrigatório: " + name);
  }
  for (const [key, value] of Object.entries(input)) {
    if (!Object.hasOwn(schema.properties, key)) throw new Error("Argumento desconhecido.");
    const s = schema.properties[key];
    let valid;
    if (s.type === "integer" || s.type === "number") {
      valid = (s.type === "integer" ? Number.isSafeInteger(value) : Number.isFinite(value))
        && value >= (s.minimum ?? -Infinity) && value <= (s.maximum ?? Infinity);
    } else if (s.type === "string") {
      valid = typeof value === "string" && !/[\u0000-\u001f\u007f]/u.test(value)
        && value.length >= (s.minLength ?? 0) && value.length <= (s.maxLength ?? 4096)
        && (!s.pattern || new RegExp(s.pattern, "u").test(value));
    } else valid = s.type === "boolean" && typeof value === "boolean";
    if (!valid || (s.enum && !s.enum.includes(value))) throw new Error("Valor inválido para " + key + ".");
  }
}

export function readTool(description, inputSchema, run) {
  return { description, inputSchema, run, readOnly: true };
}

// The preview and the commit use the same account, target and arguments, in one invocation.
export function changeTool(description, inputSchema, { snapshot, simulate, write }) {
  return { description, inputSchema, readOnly: false, async run(args, ctx) {
    const before = await snapshot(args, ctx);
    if (before.atual === before.proposto) return { ...before, alterado: false };
    if (simulate) await simulate(args, ctx);
    if (!await ctx.confirm(before)) throw new Error("Alteração não confirmada.");
    const latest = await snapshot(args, ctx);
    if (JSON.stringify(before) !== JSON.stringify(latest)) throw new Error("O estado mudou. Revise uma nova proposta.");
    await write(args, ctx);
    const after = await snapshot(args, ctx);
    if (after.atual !== before.proposto) throw new Error("O provedor ainda não confirmou o valor. Confira antes de repetir.");
    return { ...before, verificado: after.atual, alterado: true };
  }};
}
