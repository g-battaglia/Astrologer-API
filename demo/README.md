# Astrologer API Demo

Build your integration locally, without an API subscription or an ephemeris engine. This small HTTP server returns **fixed, synthetic responses** for 182 Astrologer API operations, including JSON, SVG charts and XML context. It never forwards requests to a live API.

## Run locally

The demo is part of [Astrologer API](../README.md). With Node.js 22+ and npm, run the following from the repository root:

```sh
cd demo
npm ci
npm start
```

If you only need the mock, you can check out just this directory:

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/g-battaglia/Astrologer-API.git
cd Astrologer-API
git sparse-checkout set demo
npm ci --prefix demo
npm start --prefix demo
```

The first installation needs internet access. The server listens only on `127.0.0.1:8000`. Stop it with Ctrl+C. To use another port, run `npm start -- --port 8080` from `demo/`.

## Try a request

Use `demo` instead of a real key. Open a second terminal and try:

```sh
curl -sS http://127.0.0.1:8000/api/v6.1/subject \
  -H 'X-RapidAPI-Key: demo' \
  -H 'Content-Type: application/json' \
  -d '{"subject":{"name":"Ada","year":1990,"month":5,"day":1,"hour":10,"minute":0,"city":"Rome","latitude":41.9028,"longitude":12.4964,"timezone":"Europe/Rome"}}'
```

Expect HTTP 200, `status: "OK"` and a `subject` object. Change the name or date and the **response stays the same**. The server validates the JSON structure, not the astronomy. Even `now` routes return a snapshot. All replies include `X-Astrologer-Demo: true`.

[Browse the local examples](http://127.0.0.1:8000/__demo/routes) for every path, method, request body and available variant. `GET /health` checks the mock itself. Both work without a key.

| Version | Prefix | Operations | Example |
|---|---|---:|---|
| v3 | `/api/v3` | 5 | `GET /now` |
| v4 | `/api/v4` | 11 | `POST /birth-data` |
| v5 | `/api/v5` | 28 | `POST /chart/birth-chart` |
| v6 | `/api/v6` | 31 | `POST /context/birth-chart` |
| v6.1 | `/api/v6.1` | 31 | `POST /now/subject` |
| v7.0 REST preview | `/api/v7.0` | 76 | `GET /fixed-stars/catalog` |

The preview is for client development. It does **not** mean v7.0 is available through RapidAPI. No version silently falls back to another.

## Develop against the mock

Keep the origin and key configurable in your client. For a RapidAPI-style integration, a local development configuration might look like this:

```dotenv
ASTROLOGER_ORIGIN=http://127.0.0.1:8000
ASTROLOGER_API_KEY=demo
```

```js
// Server-side JavaScript, with the environment variables above set.
const response = await fetch(`${process.env.ASTROLOGER_ORIGIN}/api/v6.1/now/chart`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-RapidAPI-Host': 'astrologer.p.rapidapi.com',
    'X-RapidAPI-Key': process.env.ASTROLOGER_API_KEY,
  },
  body: JSON.stringify({ split_chart: true }),
});
const result = await response.json();
if (!response.ok || result.status !== 'OK') throw new Error(`Chart failed: ${response.status}`);
console.log(result.chart_wheel.length, result.chart_grid.length);
```

Use `X-API-Key: demo` for a direct REST client. Missing keys return 401; keys other than `demo` return 403. Local browser origins are allowed for development; never ship real credentials to a browser. Treat returned SVG as untrusted markup.

### Exercise loading and error states

Set `X-Demo-Scenario` per request, or choose a default with `--scenario` when starting the server. For example, test a rate-limited response:

```sh
curl -i http://127.0.0.1:8000/api/v6.1/now/subject \
  -H 'X-RapidAPI-Key: demo' -H 'X-Demo-Scenario: 429' \
  -H 'Content-Type: application/json' -d '{}'
```

| Scenario | Behavior |
|---|---|
| `default` | Standard response for the route. |
| `minimal` | A smaller selection of chart points on supported operations. |
| `complex` | Extra subject details such as dignities and nutation where supported. |
| `slow` | Two-second delay unless a positive custom delay is set. |
| `401`, `403`, `422`, `429`, `500`, `503` | Simulated error after demo authentication. `error` is an alias for `500`. `429` and `503` include `Retry-After`. |

Use `X-Demo-Delay-Ms` or `--delay` for a delay of 0–30000 ms. `split_chart: true` selects the recorded wheel and grid where supported, ahead of `minimal` or `complex`. If no variant exists, the route returns its default fixture. Inspect `X-Demo-Fixture` to see which one was served.

## What to verify before launch

- The mock checks the method, content type, request shape and selected input alternatives. It is not a full implementation of time-zone, location, date or calculation rules. POST requires a JSON body up to 1 MiB. Simulated errors are not exact provider error payloads.
- It does not process personal data into charts, call geocoders, store requests or contact upstream services. Use fictional inputs only. There is no live mode.
- Before switching your client, check the [published API](https://rapidapi.com/gbattaglia/api/astrologer) for the version, available routes, headers, quotas and pricing. Remove demo headers and use real credentials only on your server. Verify live calculations separately with synthetic data.

## Development and license

Run `npm test` to build TypeScript and exercise every recorded response over loopback. `fixtures/` contains only request constraints, synthetic examples and saved JSON responses, not API source or ephemeris files.

Astrologer API Demo by Giacomo Battaglia. Licensed under [AGPL-3.0-only](LICENSE). Charts and calculations were generated with [Kerykeion](https://github.com/g-battaglia/kerykeion) and [LibEphemeris](https://github.com/g-battaglia/libephemeris). Embedded chart credits are preserved.
