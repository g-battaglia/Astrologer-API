---
name: astrologer-api
description: Integrate Astrologer API v4 through RapidAPI for legacy clients requesting chart calculations and birth data.
---

# Astrologer API v4

Use `GET /api/v4/info` with the usual RapidAPI headers and no body for Kerykeion and LibEphemeris versions and the LEB2 profile.

1. Confirm the application is subscribed to v4. Use the [operation list](../../ENDPOINTS.md) to choose a supported method and route. Never silently change API version.
2. Start from the linked JSON example and validate input against the [OpenAPI contract](../../openapi.json). Confirm the birth time, location and timezone; ask about missing values rather than inventing them.
3. Use `https://astrologer.p.rapidapi.com` with `X-RapidAPI-Host: astrologer.p.rapidapi.com` and a server-side `X-RapidAPI-Key`. Do not ask the user to paste a key or send it to any other host.
4. Check the status and response shape. Treat returned SVG as untrusted content, handle validation errors explicitly, and never retry quota errors in a loop.
