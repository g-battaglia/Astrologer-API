# Astrologer API v6.1 · 32 operations

Use an application subscribed to **v6.1** on [RapidAPI](https://rapidapi.com/gbattaglia/api/astrologer). Select the matching version in the playground. Use the complete paths below with `https://astrologer.p.rapidapi.com`; do not prepend another version.

Send `X-RapidAPI-Host: astrologer.p.rapidapi.com` and `X-RapidAPI-Key` from a server-side secret store. For POST requests, send the linked JSON body with `Content-Type: application/json`. Never put keys in a browser bundle, URL, chat, or example file.

| Method | Path | Request |
|---|---|---|
| `POST` | `/api/v6.1/analysis/dominants` | [JSON](examples/analysis-dominants.json) |
| `POST` | `/api/v6.1/chart-data/birth-chart` | [JSON](examples/chart-data-birth-chart.json) |
| `POST` | `/api/v6.1/chart-data/composite` | [JSON](examples/chart-data-composite.json) |
| `POST` | `/api/v6.1/chart-data/lunar-return` | [JSON](examples/chart-data-lunar-return.json) |
| `POST` | `/api/v6.1/chart-data/solar-return` | [JSON](examples/chart-data-solar-return.json) |
| `POST` | `/api/v6.1/chart-data/synastry` | [JSON](examples/chart-data-synastry.json) |
| `POST` | `/api/v6.1/chart-data/transit` | [JSON](examples/chart-data-transit.json) |
| `POST` | `/api/v6.1/chart/birth-chart` | [JSON](examples/chart-birth-chart.json) |
| `POST` | `/api/v6.1/chart/composite` | [JSON](examples/chart-composite.json) |
| `POST` | `/api/v6.1/chart/lunar-return` | [JSON](examples/chart-lunar-return.json) |
| `POST` | `/api/v6.1/chart/solar-return` | [JSON](examples/chart-solar-return.json) |
| `POST` | `/api/v6.1/chart/synastry` | [JSON](examples/chart-synastry.json) |
| `POST` | `/api/v6.1/chart/transit` | [JSON](examples/chart-transit.json) |
| `POST` | `/api/v6.1/compatibility-score` | [JSON](examples/compatibility-score.json) |
| `POST` | `/api/v6.1/context/birth-chart` | [JSON](examples/context-birth-chart.json) |
| `POST` | `/api/v6.1/context/composite` | [JSON](examples/context-composite.json) |
| `POST` | `/api/v6.1/context/lunar-return` | [JSON](examples/context-lunar-return.json) |
| `POST` | `/api/v6.1/context/solar-return` | [JSON](examples/context-solar-return.json) |
| `POST` | `/api/v6.1/context/subject` | [JSON](examples/context-subject.json) |
| `POST` | `/api/v6.1/context/synastry` | [JSON](examples/context-synastry.json) |
| `POST` | `/api/v6.1/context/transit` | [JSON](examples/context-transit.json) |
| `POST` | `/api/v6.1/moon-phase` | [JSON](examples/moon-phase.json) |
| `POST` | `/api/v6.1/moon-phase/context` | [JSON](examples/moon-phase-context.json) |
| `POST` | `/api/v6.1/moon-phase/now-utc` | [JSON](examples/moon-phase-now-utc.json) |
| `POST` | `/api/v6.1/moon-phase/now-utc/context` | [JSON](examples/moon-phase-now-utc-context.json) |
| `POST` | `/api/v6.1/now/chart` | [JSON](examples/now-chart.json) |
| `POST` | `/api/v6.1/now/context` | [JSON](examples/now-context.json) |
| `POST` | `/api/v6.1/now/subject` | [JSON](examples/now-subject.json) |
| `POST` | `/api/v6.1/subject` | [JSON](examples/subject.json) |
| `POST` | `/api/v6.1/sun/planetary-hours` | [JSON](examples/sun-planetary-hours.json) |
| `POST` | `/api/v6.1/sun/times` | [JSON](examples/sun-times.json) |
| `GET` | `/api/v6.1/info` | No body |

## Check the response

Check the HTTP status and the application result before rendering a chart. See the [OpenAPI document](openapi.json) for the response schema of each operation. Times for current-sky requests change on every call.

- **401/403:** check the application and subscription, not just the key.
- **404:** check the version, method and path against this table.
- **422:** compare the request body and field types with the schema.
- **429:** stop and check quota and rate limits. Respect `Retry-After` when supplied.
- **5xx:** keep the request ID for support; avoid unbounded retries.
