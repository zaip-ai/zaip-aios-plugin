'use strict';

const {createHash, createHmac, timingSafeEqual} = require('node:crypto');
const fs = require('node:fs');
const express = require('express');
const Redis = require('ioredis');
const {QueueKeys} = require('bullmq');
const {createBullBoard} = require('@bull-board/api');
const {BaseAdapter} = require('@bull-board/api/dist/queueAdapters/base.js');
const {ExpressAdapter} = require('@bull-board/express');

const keys = new QueueKeys('bull');
const states = Object.freeze({
  waiting: ['wait', 'list'], active: ['active', 'list'], paused: ['paused', 'list'],
  'waiting-children': ['waiting-children', 'set'], prioritized: ['prioritized', 'set'],
  delayed: ['delayed', 'set'], completed: ['completed', 'set'], failed: ['failed', 'set'],
});
const stateNames = Object.keys(states);
const pageLimit = 100;
const number = value => {
  if (value === null || value === undefined || !/^\d{1,16}$/.test(String(value))) return undefined;
  const parsed = Number(value);
  return Number.isSafeInteger(parsed) ? parsed : undefined;
};

function readSecret(file) {
  const value = fs.readFileSync(file, 'utf8').trim();
  if (value.length < 20 || value.length > 4096 || /[\r\n\0]/.test(value)) throw Error('Invalid secret file');
  return value;
}

function settings(env) {
  const environment = env.STACK_ENV;
  if (!['beta', 'prod'].includes(environment)) throw Error('Invalid environment');
  const names = (env.BOARD_QUEUES ?? 'stack-demo').split(',').map(name => name.trim());
  if (names.length > 16 || new Set(names).size !== names.length ||
      !names.every(name => /^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$/.test(name))) throw Error('Invalid queue list');
  if ((env.REDIS_USERNAME || 'board') !== 'board') throw Error('Dedicated board identity required');
  const token = readSecret(env.PANEL_TOKEN_FILE || '/run/secrets/board-token');
  const password = readSecret(env.REDIS_PASSWORD_FILE || '/run/secrets/board-redis');
  if (token === password) throw Error('Independent credentials required');
  const port = Number(env.REDIS_PORT || 6379);
  if (!Number.isInteger(port) || port < 1 || port > 65535) throw Error('Invalid Redis port');
  return {environment, names, token, password, port, host: env.REDIS_HOST || 'queue'};
}

// The ordinary BullMQ adapter fetches entire jobs and can use Lua. Only the fixed
// operational fields below are read by this adapter. No job hash is serialized.
class OperationalQueue extends BaseAdapter {
  constructor(name, client, salt) {
    super('bullmq', {readOnlyMode: true, allowRetries: false, allowCompletedRetries: false});
    this.name = name;
    this.client = client;
    this.salt = salt;
  }
  getName() { return this.name; }
  getJobStatuses() { return [...stateNames]; }
  getStatuses() { return ['latest', ...stateNames]; }
  key(suffix) { return keys.toKey(this.name, suffix); }
  async getJobCounts() {
    return Object.fromEntries(await Promise.all(stateNames.map(async status => {
      const [suffix, kind] = states[status];
      const count = kind === 'list' ? await this.client.llen(this.key(suffix)) : await this.client.zcard(this.key(suffix));
      return [status, count];
    })));
  }
  async isPaused() {
    const [paused] = await this.client.hmget(this.key('meta'), 'paused');
    return paused !== null;
  }
  async getGlobalConcurrency() {
    const [concurrency] = await this.client.hmget(this.key('meta'), 'concurrency');
    return number(concurrency) ?? null;
  }
  async getJobSchedulersCount() { return this.client.zcard(this.key('repeat')); }
  async jobsInState(state, start, end) {
    const [suffix, kind] = states[state];
    const key = this.key(suffix);
    let ids;
    if (kind === 'list') ids = await this.client.lrange(key, start, end);
    else if (state === 'completed' || state === 'failed') ids = await this.client.zrange(key, start, end, 'REV');
    else ids = await this.client.zrange(key, start, end);
    return Promise.all(ids.map(async id => {
      const [created, processed, finished, attempts, delay] = await this.client.hmget(
        this.key(id), 'timestamp', 'processedOn', 'finishedOn', 'atm', 'delay');
      const timestamp = number(created);
      if (timestamp === undefined) return null; // The worker may remove the job between reads.
      const alias = createHmac('sha256', this.salt).update(this.name + '\0' + id).digest('hex').slice(0, 24);
      const dto = {
        id: alias, name: 'Job', timestamp, processedOn: number(processed), finishedOn: number(finished),
        attemptsMade: number(attempts) ?? 0, delay: number(delay) ?? 0, data: {}, opts: {},
        failedReason: state === 'failed' ? 'Falhou' : undefined,
      };
      return {toJSON: () => dto};
    }));
  }
  async getJobs(statuses, start, end) {
    if (!Array.isArray(statuses) || !statuses.every(s => Object.hasOwn(states, s)) ||
        !Number.isSafeInteger(start) || !Number.isSafeInteger(end) || start < 0 || end < start ||
        end - start >= pageLimit || start > 1000000) throw Error('Invalid page');
    const batches = await Promise.all(statuses.map(status => this.jobsInState(status, start, end)));
    const result = batches.flat().filter(Boolean);
    if (statuses.length > 1) result.sort((a,b) => b.toJSON().timestamp - a.toJSON().timestamp);
    return result;
  }
}

const digest = value => createHash('sha256').update(value).digest();
function makeApp(config, client) {
  const base = '/' + config.environment;
  const expected = digest('Basic ' + Buffer.from('operator:' + config.token).toString('base64'));
  const salt = createHmac('sha256', config.token).update('board-job-alias/' + config.environment).digest();
  const queues = config.names.map(name => new OperationalQueue(name, client, salt));
  const adapter = new ExpressAdapter().setBasePath(base);
  // Register only the list API. Upstream additions, individual job, logs, flow,
  // Redis internals and write handlers never acquire an HTTP route here.
  const setApiRoutes = adapter.setApiRoutes.bind(adapter);
  adapter.setApiRoutes = routes => setApiRoutes(routes.filter(r => r.method === 'get' && r.route === '/api/queues'));
  adapter.setErrorHandler = () => { adapter.errorHandler = () => ({status: 503, body: {error: 'Painel indisponível'}}); return adapter; };
  createBullBoard({queues, serverAdapter: adapter, options: {uiConfig: {
    boardTitle: 'Filas · ' + config.environment, hideRedisDetails: true,
  }}});
  const app = express();
  app.disable('x-powered-by');
  app.disable('etag');
  app.use((req,res,next) => {
    res.set({'Cache-Control': 'private, no-store', 'X-Content-Type-Options': 'nosniff',
      'Referrer-Policy': 'no-referrer', 'X-Frame-Options': 'DENY',
      'Content-Security-Policy': "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; frame-ancestors 'none'; base-uri 'self'; form-action 'none'"});
    if (!timingSafeEqual(expected, digest(req.headers.authorization || ''))) {
      return res.set('WWW-Authenticate', 'Basic realm="Filas ' + config.environment + '", charset="UTF-8"').sendStatus(401);
    }
    if (!['GET','HEAD'].includes(req.method)) return res.set('Allow', 'GET, HEAD').sendStatus(405);
    if (req.path === '/' || req.path === base) return res.redirect(302, base + '/');
    if (!req.path.startsWith(base + '/')) return res.sendStatus(404);
    next();
  });
  app.get(base + '/healthz', async (_req,res) => {
    try {
      await Promise.all(queues.map(queue => queue.getJobCounts()));
      res.json({status:'ok', environment:config.environment});
    } catch { res.status(503).json({status:'unavailable'}); }
  });
  app.use(base, (req,res,next) => {
    const path = req.path;
    if (path === '/api/queues') {
      const {activeQueue, status, page, jobsPerPage} = req.query;
      if (activeQueue && !config.names.includes(activeQueue)) return res.sendStatus(404);
      if ((status && status !== 'latest' && !Object.hasOwn(states, status)) ||
          (page !== undefined && (!/^[1-9]\d{0,4}$/.test(page))) ||
          (jobsPerPage !== undefined && (!/^[1-9]\d{0,2}$/.test(jobsPerPage) || Number(jobsPerPage)>pageLimit))) return res.sendStatus(400);
      return next();
    }
    if (path === '/' || config.names.some(n => path === '/queue/' + n)) return next();
    if (/^\/static\/(?:[A-Za-z0-9_-]+\/)*[\w.-]+\.(?:js|css|svg|png|ico|woff2?|json)$/.test(path)) return next();
    return res.sendStatus(404);
  }, adapter.getRouter());
  app.use((_req,res) => res.sendStatus(404));
  app.use((_err,_req,res,_next) => res.status(503).json({error:'Painel indisponível'}));
  return app;
}

function connect(config) {
  const client = new Redis({host:config.host, port:config.port, username:'board', password:config.password,
    enableReadyCheck:false, disableClientInfo:true, enableOfflineQueue:false, maxRetriesPerRequest:1,
    connectTimeout:3000, commandTimeout:4000});
  client.on('error', () => {}); // API health reports outages; never emit Redis error contents.
  return client;
}

if (require.main === module) {
  try {
    const config = settings(process.env);
    const client = connect(config);
    const server = makeApp(config, client).listen(8080, '0.0.0.0');
    for (const sig of ['SIGTERM', 'SIGINT']) process.once(sig, () => {
      server.close(() => client.disconnect());
      server.closeIdleConnections();
    });
  } catch { console.error('Bull Board configuration unavailable'); process.exitCode = 1; }
}
module.exports = {settings, makeApp, connect};
