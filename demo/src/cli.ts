#!/usr/bin/env node
import { parseArgs } from 'node:util';
import { demoServer, maxDelay, scenarios } from './server.js';

const help = `Astrologer API Demo — offline development server

Usage: astrologer-api-demo [options]

  --port PORT       Loopback port (default 8000)
  --delay MS        Response delay, 0–${maxDelay} milliseconds
  --scenario NAME   ${scenarios.join(', ')}
  --help, -h        Show help

Use X-RapidAPI-Key: demo or X-API-Key: demo. Never supply real keys.
GET /__demo/routes lists every path and a synthetic request example.`;

function integer(text: string, name: string, min: number, max: number) {
  if (!/^\d+$/.test(text) || Number(text) < min || Number(text) > max) {
    throw new Error(`${name} must be an integer from ${min} to ${max}`);
  }
  return Number(text);
}

function main() {
  const { values } = parseArgs({ options: {
    port: { type: 'string', default: '8000' },
    delay: { type: 'string', default: '0' },
    scenario: { type: 'string', default: 'default' },
    help: { type: 'boolean', short: 'h' },
  } });
  if (values.help) return console.log(help);
  const port = integer(values.port, '--port', 1, 65535);
  const delay = integer(values.delay, '--delay', 0, maxDelay);
  if (!scenarios.includes(values.scenario)) throw new Error('Unknown scenario; see --help');

  const server = demoServer({ delay, scenario: values.scenario });
  server.on('error', (error: NodeJS.ErrnoException) => {
    console.error(`Cannot listen on 127.0.0.1:${port} (${error.code}). Try --port ${port === 8000 ? 8001 : 8000}.`);
    process.exitCode = 1;
  });
  server.listen(port, '127.0.0.1', () => {
    console.log(`Astrologer API Demo · http://127.0.0.1:${port}`);
    console.log('Fixed synthetic responses, not live calculations. Press Ctrl+C to stop.');
    console.log(`Examples: http://127.0.0.1:${port}/__demo/routes`);
    console.log(`curl -H 'X-RapidAPI-Key: demo' -H 'Content-Type: application/json' -d '{}' http://127.0.0.1:${port}/api/v6.1/now/subject`);
  });
}

try {
  main();
} catch (error) {
  console.error(error instanceof Error ? error.message : 'Invalid arguments');
  process.exitCode = 1;
}
