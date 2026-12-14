import { readFile } from "node:fs/promises";
import { spawnSync } from "node:child_process";

export async function loadDocument(path) {
  const text = await readFile(path, "utf8");
  try { return JSON.parse(text); } catch {
    // Optional authoring dependency only. The installed MCP uses Node built-ins.
    const child = spawnSync("python", ["-c", "import sys,json,yaml; json.dump(yaml.safe_load(sys.stdin), sys.stdout)"],
      { input: text, encoding: "utf8", maxBuffer: 8_000_000 });
    if (child.status !== 0) throw new Error("Use JSON válido ou instale PyYAML para importar YAML.");
    return JSON.parse(child.stdout);
  }
}

export function inspect(spec, operationId) {
  if (!/^3\.[01]\./.test(spec.openapi)) throw new Error("Use OpenAPI 3.0 ou 3.1.");
  function deref(node) {
    const seen = new Set();
    while (node?.$ref) {
      const ref = node.$ref;
      if (!ref.startsWith("#/") || seen.has(ref)) throw new Error("Referência externa ou circular requer revisão.");
      seen.add(ref);
      node = ref.slice(2).split("/").reduce((v, key) => v?.[key.replaceAll("~1","/").replaceAll("~0","~")], spec);
      if (!node) throw new Error("Referência OpenAPI ausente.");
    }
    return node;
  }
  const ops = [];
  for (const [path, entry] of Object.entries(spec.paths ?? {})) {
    const item = deref(entry);
    for (const method of ["get","post","patch","put","delete"]) {
      const op = item[method];
      if (!op || op.operationId !== operationId) continue;
      const params = new Map();
      for (const p of [...(item.parameters ?? []), ...(op.parameters ?? [])].map(deref)) {
        if (!["path","query"].includes(p.in)) throw new Error("Revise autenticação e parâmetros em headers/cookies à parte.");
        params.set(p.in + ":" + p.name, { name: p.name, in: p.in, required: p.required === true, schema: deref(p.schema) });
      }
      if (op.requestBody) {
        const request = deref(op.requestBody);
        const schema = deref(request.content?.["application/json"]?.schema);
        if (schema?.type !== "object" || !schema.properties || schema.allOf || schema.oneOf || schema.anyOf)
          throw new Error("O corpo requer um adaptador específico.");
        for (const [name, prop] of Object.entries(schema.properties)) {
          params.set("body:" + name, { name, in: "body", required: schema.required?.includes(name) ?? false, schema: deref(prop) });
        }
      }
      ops.push({ name: operationId, description: op.summary || operationId, method: method.toUpperCase(), path,
        effect: "REVISAR", params: [...params.values()], output: { fields: [] },
        baseUrl: (op.servers ?? item.servers ?? spec.servers)?.[0]?.url });
    }
  }
  if (ops.length !== 1) throw new Error("Escolha um operationId existente e único.");
  const [{ baseUrl, ...tool }] = ops;
  return { id: "minha-api", baseUrl: baseUrl ?? "", auth: "REVISAR", tools: [tool] };
}
