import { fields, required } from "./io.mjs";

const ident = /^[A-Za-z_][A-Za-z_0-9-]{0,63}$/;
const keyOk = (key) => ident.test(key) && !["__proto__", "constructor", "prototype"].includes(key);
const selector = (value) => typeof value === "string" && value.split(".").every(keyOk);
function at(value, path) {
  for (const part of path.split(".")) {
    if (!value || !Object.hasOwn(value, part)) return undefined;
    value = value[part];
  }
  return value;
}
function scalar(value) {
  if (value === null || ["string", "boolean", "number"].includes(typeof value)) return value;
  throw new Error("Campo de resposta ausente ou incompatível.");
}

export function tokenName(id) { return "LOCAL_" + id.toUpperCase().replaceAll("-", "_") + "_TOKEN"; }
function onlyKeys(obj, allowed) {
  if (!obj || typeof obj !== "object" || Object.keys(obj).some(k => !allowed.includes(k)))
    throw new Error("O adaptador contém campos não reconhecidos.");
}

export function buildAdapter(def) {
  onlyKeys(def, ["id","baseUrl","auth","tools"]);
  if (!/^[a-z][a-z0-9-]{0,47}$/.test(def.id)) throw new Error("Identificador de adaptador inválido.");
  const base = new URL(def.baseUrl);
  if (base.protocol !== "https:" || base.username || base.password || base.search || base.hash)
    throw new Error("Revise a URL HTTPS fixa da API.");
  if (!["bearer", "none"].includes(def.auth) || !Array.isArray(def.tools) || !def.tools.length)
    throw new Error("Revise autenticação e operações.");
  const tools = Object.create(null);
  for (const op of def.tools) {
    onlyKeys(op, ["name","description","method","effect","path","params","output"]);
    if (!keyOk(op.name) || tools[op.name] || !op.description || !["GET","POST","PATCH","PUT","DELETE"].includes(op.method) ||
        !["read","write"].includes(op.effect) || !/^\/(?!\/)[A-Za-z0-9_{}:/.-]*$/.test(op.path) ||
        op.path.split("/").some(s => s === "." || s === "..")) throw new Error("Operação pendente de revisão.");
    const output = op.output;
    onlyKeys(output, ["fields","items","next"]);
    if (!output || !Array.isArray(output.fields) || !output.fields.length || !output.fields.every(selector) ||
        (output.items && !selector(output.items)) || (output.next && !selector(output.next))) throw new Error("Selecione os campos públicos de saída.");
    const properties = Object.create(null);
    const mandatory = [];
    const placeholders = new Set(Array.from(op.path.matchAll(/\{([^{}]+)\}/g), m => m[1]));
    for (const param of op.params) {
      onlyKeys(param, ["name","in","schema","required"]);
      if (!keyOk(param.name) || properties[param.name] || !["path","query","body"].includes(param.in) ||
          !["string","integer","number","boolean"].includes(param.schema?.type) ||
          Object.keys(param.schema).some(key => !["type","description","minimum","maximum","enum","minLength","maxLength","pattern"].includes(key)) ||
          (param.in === "path" && (!placeholders.delete(param.name) || !param.required)) ||
          (param.in === "body" && op.method === "GET")) throw new Error("Mapeamento de entrada incompatível.");
      properties[param.name] = param.schema;
      if (param.required) mandatory.push(param.name);
    }
    if (placeholders.size || /[{}]/.test(op.path.replace(/\{[A-Za-z_][\w-]*\}/g, ""))) throw new Error("Parâmetro de rota ausente.");
    tools[op.name] = { description: op.description, inputSchema: fields(properties, mandatory), readOnly: op.effect === "read",
      async run(args, ctx) {
        const query = new URLSearchParams();
        const body = {};
        let path = op.path;
        for (const p of op.params) {
          if (!Object.hasOwn(args, p.name)) continue;
          const v = args[p.name];
          if (p.in === "path") {
            if (!String(v) || /[\\/%?#]/.test(String(v)) || [".",".."].includes(String(v))) throw new Error("Segmento de rota inválido.");
            path = path.replaceAll("{" + p.name + "}", () => encodeURIComponent(v));
          } else if (p.in === "query") query.set(p.name, v);
          else body[p.name] = v;
        }
        const url = new URL(base);
        url.pathname = base.pathname.replace(/\/$/, "") + path;
        url.search = query.toString();
        const headers = { Accept: "application/json" };
        if (def.auth === "bearer") headers.Authorization = "Bearer " + required(ctx.env, tokenName(def.id));
        const init = { method: op.method, headers };
        if (Object.keys(body).length) {
          headers["Content-Type"] = "application/json";
          init.body = JSON.stringify(body);
        }
        if (op.effect === "write" && !await ctx.confirm({ ferramenta: op.name, destino: url.origin + url.pathname, argumentos: args }))
          throw new Error("Alteração não confirmada.");
        const data = await ctx.request(url, init);
        const project = (row) => Object.fromEntries(output.fields.map(key => [key, scalar(at(row, key))]));
        if (!output.items) return project(data);
        const items = at(data, output.items);
        if (!Array.isArray(items) || items.length > 1000) throw new Error("Página inválida ou acima do limite.");
        const next = output.next && at(data, output.next);
        return { items: items.map(project), cursor: next == null ? null : scalar(next) };
      }
    };
  }
  return tools;
}
