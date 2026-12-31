import { createServer, type IncomingMessage, type ServerResponse } from 'node:http';
import { setTimeout as sleep } from 'node:timers/promises';
import { examples, fixture, routes, validationError } from './catalog.js';

const errors = new Map([
  [401, 'Missing demo key'], [403, 'Invalid demo key'], [422, 'Invalid input'],
  [429, 'Demo rate limit exceeded'], [500, 'Simulated server error'], [503, 'Demo unavailable'],
]);
export const scenarios = ['default', 'minimal', 'complex', 'slow', 'error', ...Array.from(errors.keys(), String)];
export const maxDelay = 30_000;
const maxBytes = 1_048_576;
const localHost = /^(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$/i;
const localOrigin = /^https?:\/\/(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$/i;

interface Options {
  scenario: string;
  delay: number;
}

function json(res: ServerResponse, status: number, data: unknown) {
  res.writeHead(status);
  res.end(JSON.stringify(data));
}

function fail(res: ServerResponse, status: number, message?: string) {
  if (status === 429 || status === 503) res.setHeader('Retry-After', '2');
  if (status === 422) {
    return json(res, status, { detail: [{ loc: ['body'], msg: 'Simulated validation failure', type: 'demo' }] });
  }
  json(res, status, { status: 'KO', message: message ?? errors.get(status) });
}

/** Read at most one MiB. Never log, persist or use the request to calculate a response. */
async function readJson(req: IncomingMessage, res: ServerResponse) {
  if (req.headers['content-type']?.split(';')[0]?.trim().toLowerCase() !== 'application/json') {
    return fail(res, 415, 'Use Content-Type: application/json');
  }
  const chunks: Buffer[] = [];
  let length = 0;
  for await (const chunk of req.iterator({ destroyOnReturn: false })) {
    length += chunk.length;
    if (length > maxBytes) {
      req.resume();
      return fail(res, 413, 'Request exceeds 1 MiB');
    }
    chunks.push(chunk);
  }
  try {
    return JSON.parse(Buffer.concat(chunks).toString('utf8')) as unknown;
  } catch {
    return fail(res, 400, 'Send a valid JSON body');
  }
}

async function handle(req: IncomingMessage, res: ServerResponse, options: Options) {
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', 'no-store');
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('X-Astrologer-Demo', 'true');
  const { host, origin } = req.headers;
  if (!host || !localHost.test(host) || (origin !== undefined && !localOrigin.test(origin))) {
    return fail(res, 403, 'Only local clients are allowed');
  }
  if (origin) {
    res.setHeader('Access-Control-Allow-Origin', origin);
    res.setHeader('Vary', 'Origin');
    res.setHeader('Access-Control-Expose-Headers', 'X-Astrologer-Demo, X-Demo-Fixture, Retry-After');
  }
  const path = req.url?.split('?')[0] ?? '';
  if (req.method === 'GET') {
    if (path === '/') return json(res, 200, {
      service: 'Astrologer API Demo', operations: routes.size, examples: '/__demo/routes',
      message: 'Static synthetic responses only. Use X-RapidAPI-Key: demo or X-API-Key: demo.',
    });
    if (path === '/__demo/routes') return json(res, 200, examples);
    if (path === '/health') return json(res, 200, { status: 'OK', demo: true });
  }
  const route = routes.get(path);
  if (!route) return fail(res, 404, 'Unknown demo path. See GET /__demo/routes');
  if (req.method === 'OPTIONS') {
    res.setHeader('Access-Control-Allow-Methods', `${route.method}, OPTIONS`);
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type, X-API-Key, X-RapidAPI-Key, X-RapidAPI-Host, X-Demo-Scenario, X-Demo-Delay-Ms');
    res.writeHead(204).end();
    return;
  }
  if (req.method !== route.method) {
    res.setHeader('Allow', `${route.method}, OPTIONS`);
    return fail(res, 405, `Use ${route.method}`);
  }

  // Fail closed on production credentials, even when a demo header is also present.
  const keys = [req.headers['x-api-key'], req.headers['x-rapidapi-key']].filter(key => key !== undefined);
  if (!keys.length) return fail(res, 401);
  if (keys.some(key => key !== 'demo')) return fail(res, 403);

  const scenario = String(req.headers['x-demo-scenario'] ?? options.scenario);
  const delay = req.headers['x-demo-delay-ms'] ?? String(options.delay);
  if (!scenarios.includes(scenario)) return fail(res, 400, 'Unknown demo scenario');
  if (typeof delay !== 'string' || !/^\d+$/.test(delay) || Number(delay) > maxDelay) {
    return fail(res, 400, `Delay must be 0–${maxDelay} milliseconds`);
  }
  const code = scenario === 'error' ? 500 : Number(scenario);
  if (errors.has(code)) {
    req.resume();
    if (Number(delay)) await sleep(Number(delay));
    return fail(res, code);
  }

  const body = req.method === 'POST' ? await readJson(req, res) : null;
  if (res.writableEnded) return;
  const error = validationError(route, body);
  if (error) return json(res, 422, { detail: [error] });

  const wait = Number(delay) || (scenario === 'slow' ? 2000 : 0);
  if (wait) await sleep(wait);
  if (res.destroyed) return;
  const result = await fixture(route, body, scenario);
  res.setHeader('X-Demo-Fixture', result.variant);
  res.end(result.bytes);
}

export function demoServer(options: Options) {
  return createServer({ requestTimeout: 15_000 }, (req, res) => {
    handle(req, res, options).catch(() => {
      // Neither parser diagnostics nor filesystem paths belong in the client response.
      if (!res.headersSent && !res.destroyed) fail(res, 500, 'Cannot serve demo fixture');
    });
  });
}
