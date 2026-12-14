import { constants } from "node:fs";
import { copyFile, mkdir, readFile, writeFile, mkdtemp, rename, rm, lstat } from "node:fs/promises";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { buildAdapter, tokenName } from "./runtime/adapter.mjs";
import { loadDocument, inspect } from "./openapi.mjs";

const [action, source, target] = process.argv.slice(2);
const presets = ["google-ads", "meta-ads", "kommo"];
const here = dirname(fileURLToPath(import.meta.url));
const json = value => JSON.stringify(value, null, 2) + "\n";
async function generate() {
  const preset = presets.includes(source);
  const def = preset ? null : await loadDocument(source);
  if (def) buildAdapter(def);
  const id = def ? def.id : source;
  if (!/^[a-z][a-z0-9-]{0,47}$/.test(id)) throw new Error("Use um id curto em kebab-case.");
  const dest = resolve(target);
  try { await lstat(dest); throw new Error("O destino já existe."); } catch (err) { if (err.code !== "ENOENT") throw err; }
  await mkdir(dirname(dest), { recursive: true });
  const temp = await mkdtemp(join(dirname(dest), ".zaip-maker-"));
  try {
    await mkdir(join(temp, "server"));
    await mkdir(join(temp, ".codex-plugin"));
    for (const file of ["server.mjs", "io.mjs", (preset ? source : "adapter") + ".mjs"]) {
      await copyFile(join(here, "runtime", file), join(temp, "server", file), constants.COPYFILE_EXCL);
    }
    if (def) await writeFile(join(temp, "server", "definition.json"), json(def));
    const manifest = { name: "zaip-" + id, version: "1.0.0", description: "MCP local para " + id };
    await writeFile(join(temp, "plugin.json"), json({ ...manifest, extensions: { "com.openai": { requires_local_executor: true } } }));
    await writeFile(join(temp, ".codex-plugin", "plugin.json"), json({ ...manifest, mcpServers: "./mcp.json" }));
    const entry = { type: "stdio", command: "node", args: ["./server/server.mjs", preset ? source : "adapter"], cwd: "." };
    await writeFile(join(temp, "mcp.json"), json({ mcpServers: { [manifest.name]: entry } }));
    await writeFile(join(temp, ".gitignore"), ".env\n.env.*\n!.env.example\n");
    const template = preset ? await readFile(join(here, "../assets", source + ".env.example"), "utf8")
      : (def.auth === "bearer" ? tokenName(id) + "=\n" : "# API sem autenticação.\n");
    await writeFile(join(temp, ".env.example"), template);
    await writeFile(join(temp, "README.md"), "# MCP local " + id + "\n\nRequer Node 22.9+. Copie as chaves de .env.example para ~/.zaip-aios/.env ou indique seu arquivo .env com ZAIP_MCP_ENV_FILE (caminho absoluto). Mantenha o .env fora do pacote. Cadastre a pasta em um marketplace local do Codex. A instalação descobre as ferramentas por stdio. Escritas exigem confirmação interativa.\n");
    await rename(temp, dest);
  } finally { await rm(temp, { recursive: true, force: true }); }
  console.log(dest);
}
try {
  if (action === "inspect" && source && target) console.log(json(inspect(await loadDocument(source), target)));
  else if (action === "generate" && source && target) await generate();
  else throw new Error("Use inspect <openapi> <operationId> ou generate <google-ads|meta-ads|kommo|adaptador.json> <nova-pasta>.");
} catch (err) {
  console.error(err.message);
  process.exitCode = 1;
}
