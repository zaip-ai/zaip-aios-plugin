// Cron Worker. STATUS is a KV binding. ALERT_URL is an operator-owned webhook secret.
export async function observe(now, env, send = fetch) {
  const domain = env.DOMAIN;
  const endpoints = JSON.parse(env.ENDPOINTS);
  if (!Array.isArray(endpoints) || !endpoints.length || endpoints.length > 8 ||
      !/^[a-z0-9-]+(?:\.[a-z0-9-]+)+$/.test(domain)) throw Error('Invalid probe configuration');
  const key = 'availability-v1';
  const previous = await env.STATUS.get(key, 'json') ?? {at: 0, failures: 0, incident: false};
  if (previous.at >= now) return;
  const samples = await Promise.all(endpoints.map(async ({url, status}) => {
    const u = new URL(url);
    if (u.protocol !== 'https:' || u.username || u.password || u.search || u.hash || u.port ||
        !(u.hostname === domain || u.hostname.endsWith('.' + domain)) ||
        !Number.isInteger(status) || status < 100 || status > 599) throw Error('Invalid probe target');
    let code = 0;
    try {
      const response = await send(u.href, {redirect: 'manual', cache: 'no-store', signal: AbortSignal.timeout(8000)});
      code = response.status;
      await response.body?.cancel();
    } catch { /* An unreachable target is an unsuccessful sample. */ }
    return {host: u.hostname, path: u.pathname, code, ok: code === status};
  }));
  const failures = samples.every(s => s.ok) ? 0 : Math.min(2, previous.failures + 1);
  const incident = failures >= 2;
  if (incident !== previous.incident) {
    const hook = new URL(env.ALERT_URL);
    if (hook.protocol !== 'https:' || hook.username || hook.password) throw Error('Invalid notification destination');
    const response = await send(hook.href, {method: 'POST', redirect: 'error', signal: AbortSignal.timeout(8000),
      headers: {'Content-Type': 'application/json'}, body: JSON.stringify({event: incident ? 'down' : 'up', at: now, samples})});
    await response.body?.cancel();
    if (!response.ok) throw Error('Notification not accepted');
  }
  await env.STATUS.put(key, JSON.stringify({at: now, failures, incident, samples}));
}

export default {async scheduled(event, env) { await observe(event.scheduledTime, env); }};
