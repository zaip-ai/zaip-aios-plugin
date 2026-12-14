import http from 'k6/http';
import { check, sleep } from 'k6';

// Linha de base local contra uma réplica que exponha GET /health.
export const options = {
  scenarios: {
    controle: { executor: 'shared-iterations', vus: 2, iterations: 20, maxDuration: '30s', gracefulStop: '2s' },
  },
  thresholds: {
    http_req_failed: [{ threshold: 'rate<0.05', abortOnFail: true }],
    http_req_duration: [{ threshold: 'p(95)<1000', abortOnFail: true }],
    checks: ['rate==1'],
  },
};

export default function () {
  const response = http.get('http://127.0.0.1:8080/health', { timeout: '2s', redirects: 0 });
  check(response, { 'saúde retorna 200': (r) => r.status === 200 });
  sleep(1);
}
