import assert from 'node:assert/strict';
import { once } from 'node:events';
import { spawnSync } from 'node:child_process';
import { readFile } from 'node:fs/promises';
import { after, test } from 'node:test';
import { demoServer } from '../dist/server.js';

const server = demoServer({ scenario: 'default', delay: 0 });
server.listen(0, '127.0.0.1');
await once(server, 'listening');
after(() => server.close());
const base = `http://127.0.0.1:${server.address().port}`;
const headers = { 'X-RapidAPI-Key': 'demo', 'Content-Type': 'application/json' };
const subject = '/api/v6.1/subject';
const now = '/api/v6.1/now/subject';
const index = await (await fetch(base + '/__demo/routes')).json();
const example = index.find(item => item.path === subject).example;

function post(path, value, extra = {}) {
  return fetch(base + path, { method: 'POST', headers: { ...headers, ...extra }, body: JSON.stringify(value) });
}

test('all five catalogs work over HTTP, including every recorded variant', async () => {
  const counts = {};
  let checked = 0;
  for (const { path, method, variants, example } of index) {
    const version = path.split('/')[2];
    counts[version] = (counts[version] ?? 0) + 1;
    for (const variant of variants) {
      const input = variant === 'split' ? { ...example, split_chart: true } : example;
      const result = method === 'GET'
        ? await fetch(base + path, { headers })
        : await post(path, input, { 'X-Demo-Scenario': variant === 'split' ? 'default' : variant });
      assert.equal(result.status, 200, `${path} ${variant}`);
      assert.equal(result.headers.get('x-astrologer-demo'), 'true');
      assert.equal(result.headers.get('x-demo-fixture'), variant);
      const actual = await result.text();
      const file = path.split('/').slice(3).join('-') + `.${variant}.json`;
      assert.equal(actual, await readFile(new URL(`../fixtures/${version}/${file}`, import.meta.url), 'utf8'), path);
      const data = JSON.parse(actual);
      assert.equal(data.status, 'OK');
      if (variant === 'split') {
        assert.match(data.chart_wheel, /<svg/);
        assert.match(data.chart_grid, /<svg/);
      }
      checked++;
    }
  }
  assert.deepEqual(counts, { v3: 6, v4: 12, v5: 29, v6: 32, 'v6.1': 32 });
  assert.equal(checked, 191);
});

test('release information is simulated, version-specific and read-only', async () => {
  const libraries = { v3: '3.5.1', v4: '4.27.1', v5: '5.13.1', v6: '6.1.3', 'v6.1': '6.1.3' };
  for (const [version, library] of Object.entries(libraries)) {
    const path = `/api/${version}/info`;
    const last = index.findLast(item => item.path.startsWith(`/api/${version}/`));
    assert.equal(last.path, path, `Info must close the ${version} endpoint list`);
    assert.equal(last.method, 'GET');
    const response = await fetch(base + path, { headers });
    assert.equal(response.headers.get('x-astrologer-demo'), 'true');
    const info = await response.json();
    assert.equal(info.api_version, version.slice(1));
    assert.equal(info.ephemeris_format, 'LEB2');
    assert.equal(info.kerykeion_version, library);
    assert.equal(info.libephemeris_version, '5.1.0');
    assert.equal(info.ephemeris_manifest, null);
    assert.equal(info.licensing, null);
    assert.equal(info.precision_tier, version === 'v4' ? 'medium' : 'extended');
    assert.equal((await post(path, {})).status, 405);
  }
});

test('input values are never echoed; now is also a fixed recording', async () => {
  const a = await (await post(subject, example)).text();
  const b = await (await post(subject, { subject: { ...example.subject, name: 'Do not echo', year: 2000 } })).text();
  assert.equal(a, b);
  assert.equal(await (await post(now, {})).text(), await (await post(now, {})).text());
  const chart = await (await post('/api/v6.1/chart/birth-chart', example)).json();
  const context = await (await post('/api/v6.1/context/birth-chart', example)).json();
  assert.match(chart.chart, /<svg/);
  assert.match(context.context, /<chart_analysis/);
});

test('only the demo credential works; no anonymous calculation routes', async () => {
  const path = base + '/api/v6.1/info';
  assert.equal((await fetch(path)).status, 401);
  assert.equal((await fetch(path, { headers: { 'X-API-Key': 'demo' } })).status, 200);
  const denied = await post(now, {}, { 'X-API-Key': 'not-a-demo-key' });
  assert.equal(denied.status, 403);
  assert.doesNotMatch(await denied.text(), /not-a-demo-key/);
  assert.equal((await fetch(base + '/api/v3/now', { headers })).status, 200);
});

test('validates version-specific shapes, dates, methods and JSON framing', async () => {
  assert.equal((await post(subject, {})).status, 422);
  assert.equal((await post(subject, null)).status, 422);
  assert.equal((await post(subject, { subject: { ...example.subject, month: 13 } })).status, 422);
  assert.equal((await post('/api/v6.1/context/synastry', { first_subject: example.subject })).status, 422);
  assert.equal((await post('/api/v3/birth-data', example)).status, 422);
  assert.equal((await post('/api/unknown/subject', example)).status, 404);
  assert.equal((await fetch(base + subject, { headers })).status, 405);
  assert.equal((await post(subject, example, { 'Content-Type': 'text/plain' })).status, 415);
  assert.equal((await fetch(base + now, { method: 'POST', headers, body: '{' })).status, 400);
  assert.equal((await post(now, { name: 'a'.repeat(1_048_576) })).status, 413);
});

test('request-scoped delays, errors and retry headers do not change subsequent results', async () => {
  for (const code of [401, 403, 422, 429, 500, 503]) {
    const response = await post(now, {}, { 'X-Demo-Scenario': String(code) });
    assert.equal(response.status, code);
    if ([429, 503].includes(code)) assert.equal(response.headers.get('retry-after'), '2');
  }
  assert.equal((await post(now, {}, { 'X-Demo-Scenario': 'error' })).status, 500);
  assert.equal((await post(now, {}, { 'X-Demo-Scenario': 'unknown' })).status, 400);
  assert.equal((await post(now, {}, { 'X-Demo-Delay-Ms': '30001' })).status, 400);
  const start = performance.now();
  const response = await post(now, {}, { 'X-Demo-Delay-Ms': '80' });
  assert.equal(response.status, 200);
  assert.ok(performance.now() - start >= 75);
});

test('only loopback origins may issue browser requests', async () => {
  const origin = 'http://localhost:5173';
  const preflight = await fetch(base + subject, { method: 'OPTIONS', headers: { origin } });
  assert.equal(preflight.status, 204);
  assert.equal(preflight.headers.get('access-control-allow-origin'), origin);
  assert.equal((await post(now, {}, { origin: 'https://localhost.example.com' })).status, 403);
  assert.equal((await fetch(base + '/health')).status, 200);
});

test('CLI rejects remote hosts, unknown scenarios and invalid numeric options', () => {
  for (const args of [['--host', '0.0.0.0'], ['--port', '99999'], ['--delay', '1.2'], ['--scenario', 'live']]) {
    const result = spawnSync(process.execPath, ['dist/cli.js', ...args], { timeout: 5000 });
    assert.equal(result.status, 1);
  }
});
