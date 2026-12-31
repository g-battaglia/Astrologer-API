# Astrologer API v3 · 6 operations

Use an application subscribed to **v3** on [RapidAPI](https://rapidapi.com/gbattaglia/api/astrologer). Select the matching version in the playground. Use the complete paths below with `https://astrologer.p.rapidapi.com`; do not prepend another version.

Send `X-RapidAPI-Host: astrologer.p.rapidapi.com` and `X-RapidAPI-Key` from a server-side secret store. For POST requests, send the linked JSON body with `Content-Type: application/json`. Never put keys in a browser bundle, URL, chat, or example file.

| Method | Path | Request |
|---|---|---|
| `GET` | `/api/v3/now` | No body |
| `POST` | `/api/v3/birth-chart` | [JSON](examples/birth-chart.json) |
| `POST` | `/api/v3/birth-data` | [JSON](examples/birth-data.json) |
| `POST` | `/api/v3/composite-chart` | [JSON](examples/composite-chart.json) |
| `POST` | `/api/v3/discepolo-score` | [JSON](examples/discepolo-score.json) |
| `GET` | `/api/v3/info` | No body |

## Check the response

Check the HTTP status and the application result before rendering a chart. See the [OpenAPI document](openapi.json) for the response schema of each operation. Times for current-sky requests change on every call.

- **401/403:** check the application and subscription, not just the key.
- **404:** check the version, method and path against this table.
- **422:** compare the request body and field types with the schema.
- **429:** stop and check quota and rate limits. Respect `Retry-After` when supplied.
- **5xx:** keep the request ID for support; avoid unbounded retries.
