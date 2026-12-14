import fs from 'node:fs/promises';
import { build } from 'esbuild';
import { authClient } from './client.mjs';
const all = JSON.parse(await fs.readFile('environments.json','utf8'));
const env = process.argv[2];
if (!['beta','prod'].includes(env)) throw new Error('Escolha beta ou prod.');
const config = all[env];
const target = {site_url:config.site_url, project_ref:config.project_ref, url:config.url};
const publishableKey = process.env[config.publishable_key_ref] || process.env.PUBLIC_SUPABASE_KEY;
authClient(() => ({}),target,publishableKey,target.site_url);
const buildConfig='export const target='+JSON.stringify(target)+';export const publishableKey='+JSON.stringify(publishableKey)+';';
const out='dist/'+env;
await fs.mkdir(out,{recursive:true});
await build({entryPoints:['browser.mjs'], bundle:true, format:'esm', target:'es2022', outfile:out+'/app.js',
  plugins:[{name:'public-config',setup(b) {
    b.onResolve({filter:/^\.\/build-config\.mjs$/},()=>({path:'public',namespace:'public-config'}));
    b.onLoad({filter:/.*/,namespace:'public-config'},()=>({contents:buildConfig}));
  }}]});
await fs.copyFile('index.html',out+'/index.html');
await fs.writeFile(out+'/_worker.js','export default {fetch(r,e){if(new URL(r.url).origin !== '+JSON.stringify(target.site_url)+') return new Response(null,{status:404});return e.ASSETS.fetch(r)}}\n');
