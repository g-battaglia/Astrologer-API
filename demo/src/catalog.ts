import { readFileSync } from 'node:fs';
import { readFile } from 'node:fs/promises';
import { Ajv2020 } from 'ajv/dist/2020.js';

const versions = ['v3', 'v4', 'v5', 'v6', 'v6.1', 'v7.0'];
const validator = new Ajv2020({ ownProperties: true, strictTypes: false });

interface RecordedRoute {
  method: 'GET' | 'POST';
  example: Record<string, unknown> | null;
  fixtures: { default: string; split?: string; minimal?: string; complex?: string };
  schema?: { $ref: string };
}

interface Catalog {
  routes: Record<string, RecordedRoute>;
  schemas: Record<string, { properties: Record<string, unknown> }>;
}

interface Route extends RecordedRoute {
  folder: URL;
  schemaId?: string;
}

export const routes = new Map<string, Route>();

for (const version of versions) {
  const folder = new URL(`../fixtures/${version}/`, import.meta.url);
  const catalog: Catalog = JSON.parse(readFileSync(new URL('catalog.json', folder), 'utf8'));
  // Model names repeat across versions; keep each reference graph separate.
  const id = `urn:astrologer:${version}`;
  validator.addSchema({ $id: id, $defs: catalog.schemas });
  for (const [path, route] of Object.entries(catalog.routes)) {
    const schemaId = route.schema && id + route.schema.$ref;
    if (!schemaId && route.method === 'POST') throw new Error(`Missing request schema for ${path}`);
    routes.set(path, { ...route, folder, schemaId });
  }
}

/** A public route index with copyable synthetic bodies, never filesystem paths. */
export const examples = Array.from(routes, ([path, route]) => ({
  path, method: route.method, example: route.example, variants: Object.keys(route.fixtures),
}));

export function validationError(route: Route, body: unknown) {
  if (!route.schemaId) return;
  // Ajv compiles on first use and caches by full schema ID.
  const validate = validator.getSchema(route.schemaId);
  if (!validate) throw new Error(`Unknown schema: ${route.schemaId}`);
  if (!validate(body)) {
    const error = validate.errors?.[0];
    const loc = ['body', ...(error?.instancePath.split('/').slice(1) ?? [])];
    if (error?.keyword === 'required') loc.push(error.params.missingProperty);
    return { loc, msg: error?.message ?? 'Invalid request', type: error?.keyword ?? 'validation' };
  }

  // In chart-data requests the wire schema marks both alternatives optional.
  // Require either stored chart data or all subjects used by the selected technique.
  const input = body as Record<string, unknown>;
  if (input.chart_data == null && route.example) {
    for (const key of ['subject', 'first_subject', 'second_subject', 'transit_subject']) {
      if (key in route.example && input[key] == null) {
        return { loc: ['body', key], msg: 'Subject required', type: 'missing' };
      }
    }
  }
}

/** Resolve only filenames from the bundled catalog. Never use a URL or header as a path. */
export async function fixture(route: Route, body: unknown, scenario: string) {
  const files = route.fixtures;
  let variant: keyof typeof files = 'default';
  if (files.split && (body as { split_chart?: boolean } | null)?.split_chart === true) {
    variant = 'split';
  } else if ((scenario === 'minimal' || scenario === 'complex') && files[scenario]) {
    variant = scenario;
  }
  const bytes = await readFile(new URL(files[variant]!, route.folder));
  return { bytes, variant };
}
