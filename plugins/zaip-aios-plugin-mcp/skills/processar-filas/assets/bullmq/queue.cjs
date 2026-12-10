'use strict';
const fs = require('node:fs');
const http = require('node:http');
const {createHash, randomUUID, timingSafeEqual} = require('node:crypto');
const {Queue, Worker} = require('bullmq');
const Redis = require('ioredis');

const env = process.env.STACK_ENV;
const queueName = 'stack-demo';
const pw = path => fs.readFileSync(path, 'utf8').trim();
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const connection = () => ({
  host: process.env.REDIS_HOST || 'queue', port: Number(process.env.REDIS_PORT || 6379),
  username: process.env.REDIS_USERNAME || 'worker', password: pw(process.env.REDIS_PASSWORD_FILE || '/run/secrets/queue-token'),
  maxRetriesPerRequest: null, connectTimeout: 5000,
});

async function processJob(job) {
  if (job.name !== 'canary' || job.data.environment !== env) throw new Error('unsupported job');
  if (job.data.mode === 'fail' || (job.data.mode === 'retry' && job.attemptsMade === 0)) throw new Error('synthetic failure');
  return {environment: env, processed: true};
}

async function waitFor(job, wanted) {
  const deadline = Date.now() + 30000;
  while (Date.now() < deadline) {
    if (await job.getState() === wanted) return;
    await sleep(100);
  }
  throw new Error('job did not reach ' + wanted);
}

async function smoke(queue) {
  if (env !== 'beta') throw new Error('canary requires beta');
  const base = 'smoke-' + randomUUID();
  const options = {attempts: 2, backoff: {type:'fixed',delay:100}, removeOnComplete: 100, removeOnFail: 100};
  const submit = (id, mode) => queue.add('canary', {environment: env, mode}, {...options, jobId:base+'-'+id});
  const job = await submit('retry', 'retry');
  await submit('retry', 'retry');
  await waitFor(job, 'completed');
  const finished = await queue.getJob(job.id);
  if (finished.attemptsMade !== 2 || finished.returnvalue?.environment !== env) throw new Error('retry receipt mismatch');
  const bad = await submit('fail', 'fail');
  await waitFor(bad, 'failed');
  await bad.updateData({environment:env, mode:'ok'});
  await bad.retry('failed');
  await waitFor(bad, 'completed');
  console.log(JSON.stringify({queue: queueName, environment: env, retried:job.id, replayed:bad.id}));
}

const safeEqual = (a,b) => timingSafeEqual(createHash('sha256').update(a).digest(),createHash('sha256').update(b).digest());

async function main() {
  if (!['beta','prod'].includes(env)) throw new Error('STACK_ENV must be beta or prod');
  const mode = process.argv[2] || 'work';
  const redis = connection();
  if (mode === 'work') {
    const worker = new Worker(queueName, processJob, {connection:redis, concurrency:2});
    worker.on('error', () => console.error('worker connection error'));
    await worker.waitUntilReady();
    const stop = () => worker.close().catch(()=>{ process.exitCode=1; });
    process.once('SIGTERM', stop); process.once('SIGINT', stop);
    return;
  }
  const options = {...redis, maxRetriesPerRequest:1, retryStrategy:()=>null};
  const queue = mode === 'dashboard' ? null : new Queue(queueName, {connection:options});
  const viewer = mode === 'dashboard' ? new Redis({...options,lazyConnect:true}) : null;
  (viewer || queue).on('error', () => console.error('queue connection error'));
  try {
    if (viewer) await viewer.connect();
    else await queue.waitUntilReady();
    if (mode === 'smoke') return await smoke(queue);
    if (mode === 'health') {
      if (!(await queue.getWorkers()).length) throw new Error('no worker connected');
      return;
    }
    if (mode !== 'dashboard') throw new Error('invalid mode');
    const password = pw(process.env.PANEL_TOKEN_FILE);
    if (!password || password.length < 20) throw new Error('dashboard credential missing');
    const auth = 'Basic '+Buffer.from('operator:'+password).toString('base64');
    const server = http.createServer(async (req, res) => {
      res.setHeader('Cache-Control','no-store');
      res.setHeader('X-Content-Type-Options','nosniff');
      res.setHeader('Content-Security-Policy',"default-src 'none'; frame-ancestors 'none'");
      if (!safeEqual(req.headers.authorization || '',auth)) {
        res.writeHead(401, {'WWW-Authenticate':'Basic realm="Filas", charset="UTF-8"'}).end();
        return;
      }
      if (req.method !== 'GET' || !['/','/counts'].includes(req.url)) {res.writeHead(404).end(); return;}
      try {
        const counts = {};
        for (const name of ['wait','active','paused']) counts[name] = await viewer.llen('bull:'+queueName+':'+name);
        for (const name of ['delayed','completed','failed']) counts[name] = await viewer.zcard('bull:'+queueName+':'+name);
        if (req.url === '/counts') {
          res.writeHead(200, {'Content-Type':'application/json'}).end(JSON.stringify({environment:env,queue:queueName,counts}));
        } else {
          const rows=Object.entries(counts).map(([name,n])=>'<tr><th>'+name+'</th><td>'+Number(n)+'</td></tr>').join('');
          res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'}).end('<!doctype html><html lang="pt-BR"><title>Filas '+env+'</title><h1>Fila '+queueName+' · '+env+'</h1><table>'+rows+'</table></html>');
        }
      } catch { res.writeHead(503).end(); }
    });
    await new Promise((resolve,reject)=>{
      server.on('error',reject);
      server.listen(Number(process.env.PANEL_PORT || 8081),process.env.PANEL_HOST || '0.0.0.0');
      for (const sig of ['SIGTERM','SIGINT']) process.once(sig,()=>server.close(resolve));
    });
  } finally { if (queue) await queue.close(); if (viewer) viewer.disconnect(); }
}
if (require.main === module) main().catch(e=>{console.error(e.message);process.exitCode=1;});
