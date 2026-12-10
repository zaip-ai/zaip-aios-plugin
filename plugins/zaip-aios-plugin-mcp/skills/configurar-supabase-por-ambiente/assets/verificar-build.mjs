import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";

const env = process.argv[2];
assert.ok(["beta", "prod"].includes(env));
const all = JSON.parse(await readFile("environments.json","utf8"));
const current = all[env], other = all[env === "beta" ? "prod":"beta"];
assert.notEqual(current.url,other.url);
const files = await Promise.all(["app.js", "_worker.js", "index.html"].map(n=>readFile("dist/"+env+"/"+n,"utf8")));
assert.ok(files[0].includes(current.url) && !files[0].includes(other.url),"Build aponta ao Supabase incorreto.");
assert.ok(files[1].includes(current.site_url) && !files[1].includes(other.site_url),"Origem pública incorreta.");
assert.ok(files[2].includes("app.js"),"Entrada do frontend ausente.");
