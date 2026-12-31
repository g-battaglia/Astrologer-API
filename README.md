# High Precision Astrology API

Astrologer API lets you add **professional-grade astrology features** to any app — fast.  
It delivers **plug-and-play SVG charts**, **rich astrological data**, and **AI-optimized XML context** for natal, synastry, transits, composites, returns, and moon phases.

Astrologer API uses [Kerykeion](https://github.com/g-battaglia/kerykeion) and [LibEphemeris](https://github.com/g-battaglia/libephemeris) for planetary and lunar calculations. The hosted API works in commercial and closed-source apps under your RapidAPI plan.

-   NASA-grade astronomical accuracy
-   Production-ready JSON + beautiful SVGs
-   Used in astrology apps, compatibility/dating systems, dashboards and SaaS tools
-   Check engine versions and the `.leb2` data profile with `GET /api/v6.1/info`

👉 Ready to use it? Subscribe on RapidAPI: <a href="https://www.kerykeion.net/astrologer-api/subscribe" target="_blank">https://www.kerykeion.net/astrologer-api/subscribe</a>

![John Lennon natal chart in Modern Light, the API 6.1 default](https://raw.githubusercontent.com/g-battaglia/kerykeion/6ed3438f9ac9bb5b3bef1d3e1386923b3caef292/docs/charts/modern_default_natal.svg)

## Quick start

[Subscribe to Astrologer API on RapidAPI](https://rapidapi.com/gbattaglia/api/astrologer/pricing) and use your RapidAPI key in the request below.

Headers:

```javascript
{
    'X-RapidAPI-Host': 'astrologer.p.rapidapi.com',
    'X-RapidAPI-Key': 'YOUR_API_KEY',
    'Content-Type': 'application/json'
}
```

Minimal birth chart request (SVG + data):

```bash
curl -X POST 'https://astrologer.p.rapidapi.com/api/v6.1/chart/birth-chart' \
    -H 'Content-Type: application/json' \
    -H 'X-RapidAPI-Host: astrologer.p.rapidapi.com' \
    -H 'X-RapidAPI-Key: YOUR_API_KEY' \
    -d '{
        "subject": {
            "name": "John Doe",
            "year": 1980,
            "month": 12,
            "day": 12,
            "hour": 12,
            "minute": 12,
            "city": "London",
            "longitude": 0,
            "latitude": 51.4825766,
            "timezone": "Europe/London"
        }
    }'
```

Response shape:

```json
{
    "status": "OK",
    "chart": "SVG markup string",
    "chart_data": { "...": "aspects, houses, distributions, subjects" }
}
```

Prefer separate SVGs? Use "split_chart": true. You'll receive chart_wheel and chart_grid instead of chart. See the split example below.

NOTE: The rendered SVG chart is returned in the `chart` key of the JSON response.

## Endpoints

The 32 endpoints are grouped by function below.

### Chart Endpoints (SVG charts + data)

The API provides chart endpoints that return rendered SVG charts (found in the `chart` key, or `chart_wheel` and `chart_grid` when split) together with full astrological data.

-   `/api/v6.1/chart/birth-chart` (POST) - Natal chart SVG + data
-   `/api/v6.1/chart/synastry` (POST) - Synastry chart SVG + combined data
-   `/api/v6.1/chart/transit` (POST) - Transit chart SVG + natal and transit data
-   `/api/v6.1/chart/composite` (POST) - Composite chart SVG + midpoint data
-   `/api/v6.1/chart/solar-return` (POST) - Solar return chart SVG + data
-   `/api/v6.1/chart/lunar-return` (POST) - Lunar return chart SVG + data
-   `/api/v6.1/now/chart` (POST) - Current moment chart SVG + data

### Data Endpoints (JSON only, no SVG)

Use these endpoints when you only need structured astrological data without rendered charts.

-   `/api/v6.1/chart-data/birth-chart` (POST) - Natal chart data only
-   `/api/v6.1/chart-data/synastry` (POST) - Synastry data only
-   `/api/v6.1/chart-data/transit` (POST) - Transit data only
-   `/api/v6.1/chart-data/composite` (POST) - Composite data only
-   `/api/v6.1/chart-data/solar-return` (POST) - Solar return data only
-   `/api/v6.1/chart-data/lunar-return` (POST) - Lunar return data only
-   `/api/v6.1/subject` (POST) - Normalized subject object only
-   `/api/v6.1/now/subject` (POST) - Current UTC subject data
-   `/api/v6.1/compatibility-score` (POST) - Ciro Discepolo compatibility score + summary

### Moon Phase Endpoints

Dedicated endpoints for detailed lunar phase analysis. These use a simplified request model (no `subject` wrapper — just date/time and coordinates).

-   `/api/v6.1/moon-phase` (POST) - Detailed moon phase for a specific date/time and location
-   `/api/v6.1/moon-phase/now-utc` (POST) - Current moon phase at Greenwich (UTC)
-   `/api/v6.1/moon-phase/context` (POST) - Moon phase data with XML context
-   `/api/v6.1/moon-phase/now-utc/context` (POST) - Current moon phase with XML context

### Context Endpoints (AI/LLM Integration)

Context endpoints return structured XML for use in model prompts:

-   `/api/v6.1/context/subject` (POST) - Subject data with AI context
-   `/api/v6.1/context/birth-chart` (POST) - Natal chart data with AI context
-   `/api/v6.1/context/synastry` (POST) - Synastry data with AI context
-   `/api/v6.1/context/composite` (POST) - Composite data with AI context
-   `/api/v6.1/context/transit` (POST) - Transit data with AI context
-   `/api/v6.1/context/solar-return` (POST) - Solar return data with AI context
-   `/api/v6.1/context/lunar-return` (POST) - Lunar return data with AI context
-   `/api/v6.1/now/context` (POST) - Current moment with AI context

Chart context endpoints accept the same computation parameters as their corresponding chart-data endpoints and return `context` (XML context string) alongside `chart_data`, without SVG charts. `/context/subject` and `/now/context` return `subject` instead; moon-phase context endpoints return `moon_phase_overview`.

### Sun & Planetary Hours

-   `/api/v6.1/sun/times` (POST) - Sunrise, sunset, twilight and solar position for a date and location
-   `/api/v6.1/sun/planetary-hours` (POST) - Planetary hours and their rulers for a date and location

### Dominants

-   `/api/v6.1/analysis/dominants` (POST) - Dominant-planet ranking and element/quality analysis

### Engine and data

-   `GET /api/v6.1/info` returns the Kerykeion and LibEphemeris versions, the configured profile and a link to the `.leb2` file inventory. Use the same RapidAPI headers as above, with no request body.

The [LEB2 inventory](https://github.com/g-battaglia/Astrologer-API/blob/96e373ea2381ab29380e607ae5b9717b6e2ad110/transparency/v6.1/pypi-5.1.0-20261231/leb2.json) lists files available to this release, not which files a calculation reads. See [licensing and attribution](https://github.com/g-battaglia/Astrologer-API/blob/96e373ea2381ab29380e607ae5b9717b6e2ad110/LICENSING.md). Use the key for an application subscribed to v6.1.

```bash
curl --request GET 'https://astrologer.p.rapidapi.com/api/v6.1/info' \
  --header 'X-RapidAPI-Host: astrologer.p.rapidapi.com' \
  --header "X-RapidAPI-Key: $RAPIDAPI_KEY"
```

## Documentation

The [RapidAPI playground](https://rapidapi.com/gbattaglia/api/astrologer/playground/) contains request schemas and examples. [View the source code](https://github.com/g-battaglia/Astrologer-API/tree/v6.1).

Existing `/api/v6/` integrations keep the Classic default. When migrating to `/api/v6.1/`, pass `"style": "classic"` to keep that layout.

Documentation for earlier versions is preserved on their respective branches:

-   [API 6.0](https://github.com/g-battaglia/Astrologer-API/tree/v6)

| Version | Documentation and source |
| --- | --- |
| v5 | [v5 README](https://github.com/g-battaglia/Astrologer-API/blob/v5/README.md) · [v5 source](https://github.com/g-battaglia/Astrologer-API/tree/v5) |
| v4 | [v4 README](https://github.com/g-battaglia/Astrologer-API/blob/v4/README.md) · [v4 source](https://github.com/g-battaglia/Astrologer-API/tree/v4) |
| v3 | [v3 README](https://github.com/g-battaglia/Astrologer-API/blob/v3/README.md) · [v3 source](https://github.com/g-battaglia/Astrologer-API/tree/v3) |

The earlier [website documentation](https://www.kerykeion.net/content/astrologer-api/) and [LLM reference](https://kerykeion.net/astrologer-api/llms-full.txt) cover v5.

## Use with AI coding agents

Let your coding agent build with Astrologer API — two paths depending on agent type.

**Agents with skill support** — install the [v6.1 API skill](https://github.com/g-battaglia/Astrologer-API/tree/v6.1/skills/astrologer-api):

```sh
npx skills add https://github.com/g-battaglia/Astrologer-API/tree/v6.1/skills/astrologer-api
```

Or ask your agent to install it:

```text
Install the Astrologer API skill: https://github.com/g-battaglia/Astrologer-API/tree/v6.1/skills/astrologer-api
```

The skill covers all 32 RapidAPI endpoints, complete request examples, chart options, SVG responses, server-side Python and JavaScript clients, and error handling.

**For agents without skill support** — paste this prompt:

```text
Use the Astrologer API v6.1 to build [feature].
Read the API skill and its linked references first:
https://github.com/g-battaglia/Astrologer-API/blob/v6.1/skills/astrologer-api/SKILL.md
Use the /api/v6.1 endpoints and keep the RapidAPI key on the server.
```

## Copy‑paste examples

### 1) Natal chart (SVG + data)

```bash
curl -X POST 'https://astrologer.p.rapidapi.com/api/v6.1/chart/birth-chart' \
    -H 'Content-Type: application/json' \
    -H 'X-RapidAPI-Host: astrologer.p.rapidapi.com' \
    -H 'X-RapidAPI-Key: YOUR_API_KEY' \
    -d '{
        "subject": {"name": "Ada", "year": 1990, "month": 5, "day": 1, "hour": 10, "minute": 0, "city": "Rome", "longitude": 12.4964, "latitude": 41.9028, "timezone": "Europe/Rome"}
    }'
```

To save the SVG, add `-o response.json` to the request above, then run:

```sh
python3 -c 'import json; from pathlib import Path; data = json.loads(Path("response.json").read_text(encoding="utf-8")); assert data["status"] == "OK"; Path("chart.svg").write_text(data["chart"], encoding="utf-8")'
```

Two SVGs (wheel + grid) with split_chart:

-   When you add "split_chart": true, the response does not include the single "chart" key.
-   Instead you get two SVGs:
    -   chart_wheel: the zodiac wheel (signs, houses, degrees, glyphs)
    -   chart_grid: the aspect grid/table and legend
-   Useful when you need separate positioning, animation, or different sizes for wheel and grid.
-   Works with all `/chart/*` endpoints and can be combined with `transparent_background`.

Request:

```bash
curl -X POST 'https://astrologer.p.rapidapi.com/api/v6.1/chart/birth-chart' \
    -H 'Content-Type: application/json' \
    -H 'X-RapidAPI-Host: astrologer.p.rapidapi.com' \
    -H 'X-RapidAPI-Key: YOUR_API_KEY' \
    -d '{
        "subject": {"name": "Ada", "year": 1990, "month": 5, "day": 1, "hour": 10, "minute": 0, "city": "Rome", "longitude": 12.4964, "latitude": 41.9028, "timezone": "Europe/Rome"},
        "split_chart": true
    }'
```

Response (shape):

```json
{
    "status": "OK",
    "chart_wheel": "SVG markup string for the wheel",
    "chart_grid": "SVG markup string for the grid",
    "chart_data": { "...": "chart data" }
}
```

<img src="https://raw.githubusercontent.com/g-battaglia/kerykeion/6ed3438f9ac9bb5b3bef1d3e1386923b3caef292/tests/data/svg/John%20Lennon%20-%20Natal%20Chart%20-%20Modern%20Wheel%20Only.svg" width="460" alt="John Lennon’s Modern Light natal wheel without the aspect grid">

To make the SVG background transparent, add `"transparent_background": true` to the natal chart request body above.

Data‑only variant:

```bash
curl -X POST 'https://astrologer.p.rapidapi.com/api/v6.1/chart-data/birth-chart' \
    -H 'Content-Type: application/json' \
    -H 'X-RapidAPI-Host: astrologer.p.rapidapi.com' \
    -H 'X-RapidAPI-Key: YOUR_API_KEY' \
    -d '{
        "subject": {"name": "Ada", "year": 1990, "month": 5, "day": 1, "hour": 10, "minute": 0, "city": "Rome", "longitude": 12.4964, "latitude": 41.9028, "timezone": "Europe/Rome"}
    }'
```

### 2) Synastry chart

```bash
curl -X POST 'https://astrologer.p.rapidapi.com/api/v6.1/chart/synastry' \
    -H 'Content-Type: application/json' \
    -H 'X-RapidAPI-Host: astrologer.p.rapidapi.com' \
    -H 'X-RapidAPI-Key: YOUR_API_KEY' \
    -d '{
        "first_subject": {"name": "Alice", "year": 1990, "month": 7, "day": 5, "hour": 9, "minute": 30, "city": "London", "longitude": -0.1278, "latitude": 51.5074, "timezone": "Europe/London"},
        "second_subject": {"name": "Bob", "year": 1988, "month": 1, "day": 20, "hour": 18, "minute": 15, "city": "Paris", "longitude": 2.3522, "latitude": 48.8566, "timezone": "Europe/Paris"}
    }'
```

Compatibility score only (fast):

```bash
curl -X POST 'https://astrologer.p.rapidapi.com/api/v6.1/compatibility-score' \
    -H 'Content-Type: application/json' \
    -H 'X-RapidAPI-Host: astrologer.p.rapidapi.com' \
    -H 'X-RapidAPI-Key: YOUR_API_KEY' \
    -d '{
        "first_subject": {"name": "Alice", "year": 1990, "month": 7, "day": 5, "hour": 9, "minute": 30, "city": "London", "longitude": -0.1278, "latitude": 51.5074, "timezone": "Europe/London"},
        "second_subject": {"name": "Bob", "year": 1988, "month": 1, "day": 20, "hour": 18, "minute": 15, "city": "Paris", "longitude": 2.3522, "latitude": 48.8566, "timezone": "Europe/Paris"}
    }'
```

### 3) Transits (now or custom moment)

Current time (simple POST):

```bash
curl -X POST 'https://astrologer.p.rapidapi.com/api/v6.1/now/chart' \
    -H 'Content-Type: application/json' \
    -H 'X-RapidAPI-Host: astrologer.p.rapidapi.com' \
    -H 'X-RapidAPI-Key: YOUR_API_KEY' \
    -d '{}'
```

Transit for a natal subject at a chosen moment:

```bash
curl -X POST 'https://astrologer.p.rapidapi.com/api/v6.1/chart/transit' \
    -H 'Content-Type: application/json' \
    -H 'X-RapidAPI-Host: astrologer.p.rapidapi.com' \
    -H 'X-RapidAPI-Key: YOUR_API_KEY' \
    -d '{
        "first_subject": {"name": "John Doe", "year": 1980, "month": 12, "day": 12, "hour": 12, "minute": 12, "city": "London", "longitude": 0, "latitude": 51.4826, "timezone": "Europe/London"},
        "transit_subject": {"name": "Transit", "year": 2025, "month": 1, "day": 1, "hour": 0, "minute": 0, "city": "London", "longitude": 0, "latitude": 51.48, "timezone": "Europe/London"}
    }'
```

### 4) Solar return

```bash
curl -X POST 'https://astrologer.p.rapidapi.com/api/v6.1/chart/solar-return' \
    -H 'Content-Type: application/json' \
    -H 'X-RapidAPI-Host: astrologer.p.rapidapi.com' \
    -H 'X-RapidAPI-Key: YOUR_API_KEY' \
    -d '{
        "subject": {"name": "John Doe", "year": 1980, "month": 12, "day": 12, "hour": 12, "minute": 12, "city": "London", "longitude": 0, "latitude": 51.4826, "timezone": "Europe/London"},
        "year": 2025
    }'
```

### 5) Moon phase

Get detailed lunar phase info (no `subject` wrapper needed):

```bash
curl -X POST 'https://astrologer.p.rapidapi.com/api/v6.1/moon-phase' \
    -H 'Content-Type: application/json' \
    -H 'X-RapidAPI-Host: astrologer.p.rapidapi.com' \
    -H 'X-RapidAPI-Key: YOUR_API_KEY' \
    -d '{
        "year": 1993,
        "month": 10,
        "day": 10,
        "hour": 12,
        "minute": 12,
        "latitude": 51.5074,
        "longitude": -0.1276,
        "timezone": "Europe/London"
    }'
```

Response (excerpt):

```json
{
    "status": "OK",
    "moon_phase_overview": {
        "timestamp": 750251520,
        "sun": { "sunrise": "1993-10-10T07:15:58+01:00", "sunset": "1993-10-10T18:18:08+01:00" },
        "moon": { "phase": 0.807, "phase_name": "Waning Crescent", "illumination": "32%", "emoji": "🌘" },
        "location": { "latitude": 52, "longitude": 0, "precision": 0 }
    }
}
```

Current moon phase (empty body):

```bash
curl -X POST 'https://astrologer.p.rapidapi.com/api/v6.1/moon-phase/now-utc' \
    -H 'Content-Type: application/json' \
    -H 'X-RapidAPI-Host: astrologer.p.rapidapi.com' \
    -H 'X-RapidAPI-Key: YOUR_API_KEY' \
    -d '{}'
```

Moon phase with AI context (same request, XML context added):

```bash
curl -X POST 'https://astrologer.p.rapidapi.com/api/v6.1/moon-phase/context' \
    -H 'Content-Type: application/json' \
    -H 'X-RapidAPI-Host: astrologer.p.rapidapi.com' \
    -H 'X-RapidAPI-Key: YOUR_API_KEY' \
    -d '{
        "year": 1993,
        "month": 10,
        "day": 10,
        "hour": 12,
        "minute": 12,
        "latitude": 51.5074,
        "longitude": -0.1276,
        "timezone": "Europe/London"
    }'
```

### 6) AI Context (for LLM integration)

Every chart type has a matching `/context/` endpoint that returns an XML context string instead of SVG. Use it to feed astrological data directly into an LLM prompt:

```bash
curl -X POST 'https://astrologer.p.rapidapi.com/api/v6.1/context/birth-chart' \
    -H 'Content-Type: application/json' \
    -H 'X-RapidAPI-Host: astrologer.p.rapidapi.com' \
    -H 'X-RapidAPI-Key: YOUR_API_KEY' \
    -d '{
        "subject": {"name": "Ada", "year": 1990, "month": 5, "day": 1, "hour": 10, "minute": 0, "city": "Rome", "longitude": 12.4964, "latitude": 41.9028, "timezone": "Europe/Rome"}
    }'
```

Response (shape):

```json
{
    "status": "OK",
    "context": "XML chart_analysis element with type Natal",
    "chart_data": { "...": "same structure as /chart-data/birth-chart" }
}
```

The `context` string is structured XML with planetary positions, aspects, houses, and distributions — ready to inject into any AI prompt. Available for all chart types, subject, now, and moon phase.

## Options at a glance

There are two kinds of options:

-   Computation options (work everywhere, including /chart-data/\*):

    -   active_points, active_aspects
    -   distribution_method: "weighted" (default) or "pure_count"
    -   custom_distribution_weights: override weights selectively

-   Rendering options (only for `/chart/*` endpoints):
    -   theme: classic (default), dark, black-and-white
    -   language: EN, FR, PT, ES, TR, RU, IT, CN, DE, HI
    -   style: "modern" (default) or "classic" — selects the chart wheel layout
    -   show_zodiac_background_ring: true (default) — colored zodiac wedges behind the wheel (modern style only)
    -   double_chart_aspect_grid_type: "list" (default) or "table" — aspect display format for dual charts
    -   split_chart: true to receive wheel and grid separately
    -   transparent_background: true for transparent SVG background
    -   show_house_position_comparison: false hides the house comparison table on dual charts
    -   show_cusp_position_comparison: false hides cusp comparison grids on dual charts (Synastry, Transit dual wheels, DualReturnChart)
    -   show_degree_indicators: false hides radial lines and degree numbers around the wheel (single and dual charts)
    -   show_aspect_icons: false hides aspect icons on aspect lines
    -   custom_title: short (≤40 chars) override for the title printed on the chart

Quick example with custom weights:

```json
{
    "distribution_method": "weighted",
    "custom_distribution_weights": {
        "sun": 2.0,
        "moon": 2.0,
        "ascendant": 2.0,
        "medium_coeli": 1.5,
        "mercury": 1.5,
        "venus": 1.5,
        "mars": 1.5,
        "jupiter": 1.0,
        "saturn": 1.0
    }
}
```

For all options and defaults, see the request schemas in the [RapidAPI playground](https://rapidapi.com/gbattaglia/api/astrologer/playground/).

## Languages

Localize chart labels and texts by setting the language parameter (default: EN).

Supported codes:

-   EN (English)
-   FR (French)
-   PT (Portuguese)
-   ES (Spanish)
-   TR (Turkish)
-   RU (Russian)
-   IT (Italian)
-   CN (Chinese)
-   DE (German)
-   HI (Hindi)

Add `"language": "RU"` to the body of a `/chart/*` request.

## Transparent background

Render charts without a background fill so you can overlay them on any design. Works with any theme and across all `/chart/*` endpoints. Can be combined with `split_chart`.

Add `"theme": "dark"` and `"transparent_background": true` to a `/chart/*` request body.

## Hide comparison tables and degree indicators

On dual charts (Synastry, Transit dual wheels, DualReturnChart), set `show_house_position_comparison` to `false` to hide the house comparison table. On a single natal wheel this option has no effect.

Dual charts also render cusp comparison grids by default. Set `show_cusp_position_comparison` to `false` to hide those tables while keeping the wheel.

All chart types now display radial lines and degree numbers for planet positions; you can turn them off with `show_degree_indicators: false` for a cleaner look.

Add `"show_house_position_comparison": false` and `"show_cusp_position_comparison": false` to a dual chart request; add `"show_degree_indicators": false` to any chart request.

## Custom chart titles

Provide a short (40 characters or fewer) `custom_title` to override the text rendered above the chart for that single request. Whitespace is trimmed and empty strings are ignored.

For example, add `"custom_title": "Alice & Bob (Q1 2025)"` to a `/chart/*` request body.

## Chart style (Classic vs Modern)

Choose between two chart wheel layouts using the `style` parameter (default: `"modern"`).

- `"classic"` — traditional concentric wheel with houses and planets
- `"modern"` — concentric ring layout with a contemporary aesthetic

When using `"modern"`, you can also control the colored zodiac wedges behind the wheel with `show_zodiac_background_ring` (default: `true`).

For dual charts (synastry, transit, composite, returns), you can choose how aspects are displayed with `double_chart_aspect_grid_type`:

- `"list"` (default) — vertical list of aspects
- `"table"` — grid/matrix table of aspects

To use a modern dark wheel, add `"style": "modern"`, `"show_zodiac_background_ring": true` and `"theme": "dark"` to a chart request. To render the aspect grid as a table, add `"double_chart_aspect_grid_type": "table"` to a dual chart request.

Chart examples:

<table>
  <tr>
    <td align="center"><strong>Classic Default</strong></td>
    <td align="center"><strong>Classic Dark</strong></td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/g-battaglia/kerykeion/6ed3438f9ac9bb5b3bef1d3e1386923b3caef292/tests/data/svg/John%20Lennon%20-%20Natal%20Chart%20-%20Classic.svg" width="450" alt="Classic Default Natal Chart"></td>
    <td><img src="https://raw.githubusercontent.com/g-battaglia/kerykeion/6ed3438f9ac9bb5b3bef1d3e1386923b3caef292/tests/data/svg/John%20Lennon%20-%20Dark%20Theme%20-%20Natal%20Chart%20-%20Classic.svg" width="450" alt="Classic Dark Natal Chart"></td>
  </tr>
  <tr>
    <td align="center"><strong>Modern Default</strong></td>
    <td align="center"><strong>Modern Dark</strong></td>
  </tr>
  <tr>
    <td><img src="https://raw.githubusercontent.com/g-battaglia/kerykeion/6ed3438f9ac9bb5b3bef1d3e1386923b3caef292/tests/data/svg/John%20Lennon%20-%20Natal%20Chart%20-%20Modern.svg" width="450" alt="Modern Default Natal Chart"></td>
    <td><img src="https://raw.githubusercontent.com/g-battaglia/kerykeion/6ed3438f9ac9bb5b3bef1d3e1386923b3caef292/tests/data/svg/John%20Lennon%20-%20Dark%20Theme%20-%20Natal%20Chart%20-%20Modern.svg" width="450" alt="Modern Dark Natal Chart"></td>
  </tr>
</table>

## Zodiac types (Tropical vs Sidereal)

Choose the zodiac in the subject object:

-   zodiac_type: "Tropical" (default) or "Sidereal"
-   If "Sidereal", also set sidereal_mode (ayanamsha)

Supported sidereal_mode values (47 named modes + USER, 48 total):

-   **Indian / Vedic:** FAGAN_BRADLEY, LAHIRI, LAHIRI_1940, LAHIRI_ICRC, LAHIRI_VP285, DELUCE, RAMAN, USHASHASHI, KRISHNAMURTI, KRISHNAMURTI_VP291, DJWHAL_KHUL, YUKTESHWAR, JN_BHASIN, ARYABHATA, ARYABHATA_522, ARYABHATA_MSUN, SURYASIDDHANTA, SURYASIDDHANTA_MSUN, SS_CITRA, SS_REVATI
-   **Galactic center / equator:** GALCENT_0SAG, GALCENT_COCHRANE, GALCENT_MULA_WILHELM, GALCENT_RGILBRAND, GALEQU_FIORENZA, GALEQU_IAU1958, GALEQU_MULA, GALEQU_TRUE, GALALIGN_MARDYKS
-   **True star / nakshatra:** TRUE_CITRA, TRUE_MULA, TRUE_PUSHYA, TRUE_REVATI, TRUE_SHEORAN, ALDEBARAN_15TAU, HIPPARCHOS, SASSANIAN, VALENS_MOON
-   **Babylonian:** BABYL_KUGLER1, BABYL_KUGLER2, BABYL_KUGLER3, BABYL_HUBER, BABYL_ETPSC, BABYL_BRITTON
-   **Epoch-based:** J2000, J1900, B1950
-   **Custom:** USER (requires `custom_ayanamsa_t0` and `custom_ayanamsa_ayan_t0` on the subject)

Example (Sidereal):

```json
{
    "subject": {
        "name": "John Doe",
        "city": "London",
        "year": 1980,
        "month": 12,
        "day": 12,
        "hour": 12,
        "minute": 12,
        "longitude": 0,
        "latitude": 51.4826,
        "timezone": "Europe/London",
        "zodiac_type": "Sidereal",
        "sidereal_mode": "FAGAN_BRADLEY"
    }
}
```

### Custom ayanamsa (USER mode)

When using `sidereal_mode: "USER"`, you must also provide two custom ayanamsa parameters on the subject:

- `custom_ayanamsa_t0`: Julian Day number for the reference epoch (e.g., `2451545.0` for J2000.0)
- `custom_ayanamsa_ayan_t0`: Ayanamsa offset in degrees at the reference epoch (e.g., `23.5`)

Both fields are required when `sidereal_mode` is `"USER"` and are ignored for all other modes.

```json
{
    "subject": {
        "name": "Custom Sidereal",
        "city": "Rome",
        "year": 1990,
        "month": 6,
        "day": 15,
        "hour": 14,
        "minute": 30,
        "longitude": 12.4964,
        "latitude": 41.9028,
        "timezone": "Europe/Rome",
        "zodiac_type": "Sidereal",
        "sidereal_mode": "USER",
        "custom_ayanamsa_t0": 2451545.0,
        "custom_ayanamsa_ayan_t0": 23.5
    }
}
```

## Fixed stars

Specify fixed stars in `subject.active_fixed_stars`. No stars are included by default. The example below uses Sirius, Spica and Regulus. Fixed-star catalogue lookup is not available through RapidAPI.

```json
{
    "subject": {
        "name": "Ada", "city": "Rome", "year": 1990, "month": 5, "day": 1,
        "hour": 10, "minute": 0, "longitude": 12.4964,
        "latitude": 41.9028, "timezone": "Europe/Rome",
        "active_fixed_stars": ["Sirius", "Spica", "Regulus"]
    }
}
```

## Response fields

Chart data includes calculated positions, aspects, houses and distributions; subject data can include motion, declination and calculation metadata. The fields available depend on the requested calculation and options. Fixed stars are returned separately from planetary `active_points`.

## House systems

Select the house system via subject.houses_system_identifier using one of the codes:

-   A: Equal
-   B: Alcabitius
-   C: Campanus
-   D: Equal (MC)
-   F: Carter poli-equ.
-   H: Horizon/Azimut
-   I: Sunshine
-   i: Sunshine/Alt.
-   K: Koch
-   L: Pullen SD
-   M: Morinus
-   N: Equal/1=Aries
-   O: Porphyry
-   P: Placidus (common default)
-   Q: Pullen SR
-   R: Regiomontanus
-   S: Sripati
-   T: Polich/Page (Koch/Topocentric variant)
-   U: Krusinski-Pisa-Goelzer
-   V: Equal/Vehlow
-   W: Equal/Whole Sign
-   X: Axial rotation/Meridian houses
-   Y: APC houses

Example:

```json
{
    "subject": {
        "name": "John Doe",
        "city": "London",
        "year": 1980,
        "month": 12,
        "day": 12,
        "hour": 12,
        "minute": 12,
        "longitude": 0,
        "latitude": 51.4826,
        "timezone": "Europe/London",
        "zodiac_type": "Tropical",
        "houses_system_identifier": "P"
    }
}
```

## Automatic coordinates (optional)

Astrologer API can automatically resolve **latitude**, **longitude**, and **timezone** from a city name using GeoNames.
When `geonames_username` is present in `subject`, explicit `latitude` / `longitude` / `timezone` fields are not required and the API will look them up for you.

1. **Create a free GeoNames account**
   Sign up for a free username here:
   <a href="https://www.geonames.org/login" target="_blank" rel="noopener noreferrer">https://www.geonames.org/login</a>

2. **Send `city`, `nation`, and your `geonames_username`**
   - `city`: full city name, including state/region if helpful
     - e.g. `"city": "Jamaica, New York"`
   - `nation`: 2-letter ISO country code (e.g. `"US"`, `"GB"`, `"IT"`)
   - `geonames_username`: the username you registered on GeoNames

Example request:

```json
{
	"subject": {
		"city": "Jamaica, New York",
		"nation": "US",
		"year": 1980,
		"month": 12,
		"day": 12,
		"hour": 12,
		"minute": 12,
		"geonames_username": "YOUR_GEONAMES_USERNAME"
	}
}
```

Tip: For reliable, reproducible requests, send coordinates and timezone when available; otherwise consider caching GeoNames results or checking its current usage limits.

## Troubleshooting

During engine initialization, authenticated calculation requests may return `503 ServiceInitializing` with `Retry-After`; REST overload returns `503 ServerBusy` with `Retry-After`. Use bounded retries and handle gateway rate limits separately.

### Strict Input Validation

The API enforces strict input validation and **does not allow extra fields** in requests. If you send a field that doesn't exist in the schema, you'll receive a 422 error with a helpful suggestion.

### Common Field Name Mistakes

| ❌ Wrong              | ✅ Correct                 | Notes                                                               |
| --------------------- | -------------------------- | ------------------------------------------------------------------- |
| `country`             | `nation`                   | Use 2-letter ISO 3166-1 alpha-2 code (e.g., "US", "GB")             |
| `state`               | Include in `city`          | Write `"city": "Amherst, Massachusetts"` instead of separate fields |
| `house_system`        | `houses_system_identifier` | Use single-letter identifier (e.g., "P" for Placidus)               |
| `lat` / `lng` / `lon` | `latitude` / `longitude`   | Use full field names                                                |
| `tz`                  | `timezone`                 | Use IANA timezone (e.g., "America/New_York")                        |

### City and State Format

**Important:** The `state` field does not exist. Include the state or region in the `city` field:

```json
{
    "city": "Amherst, Massachusetts",
    "nation": "US"
}
```

This also applies to other administrative divisions:

-   `"city": "Milan, Lombardy"` or just `"city": "Milan"`
-   `"city": "Paris, Île-de-France"` or just `"city": "Paris"`

### Other Common Issues

-   **422 Unprocessable Entity**: Double‑check required fields (`subject.year/month/day/hour/minute/city` and either coordinates plus timezone or a GeoNames username). `/chart-data/*` endpoints reject rendering options such as theme, language, split_chart, transparent_background, show_house_position_comparison, show_cusp_position_comparison, show_degree_indicators, show_aspect_icons, custom_title. Fixed stars go in `subject.active_fixed_stars`, not `active_points`.
-   **Timezone errors**: Use a valid tz database name (e.g. "Europe/Rome").
-   **Empty SVG or missing wheel/grid**: Use `/chart/*` endpoints for rendering. `/chart-data/*` never return SVG.

## Integration Guide

Render the returned SVG string in your web application:

### 1. Pure HTML/Javascript

Run this after the document body is available:

```javascript
// Assume 'data' is the JSON response from the API.
const container = document.createElement('div');
container.className = 'chart-wrapper';
container.innerHTML = data.chart;
document.body.appendChild(container);
```

### 2. React (Next.js / CRA)

Use `dangerouslySetInnerHTML` to render the SVG string.

```javascript
import { createElement } from 'react';

function AstrologyChart({ svgString }) {
    return createElement('div', {
        className: 'chart-wrapper',
        dangerouslySetInnerHTML: { __html: svgString }
    });
}
```

### 3. Vue.js (Nuxt / Vite)

Use a render function with the `innerHTML` property:

```javascript
import { h } from 'vue';

export default {
    props: { svgString: String },
    setup(props) {
        return function renderChart() {
            return h('div', {
                class: 'chart-wrapper',
                innerHTML: props.svgString
            });
        };
    }
};
```

### Styling

The SVGs are responsive by default. You can control their size via the container:

```css
.chart-wrapper svg {
    width: 100%;
    height: auto;
    max-width: 600px;
}
```

## Subscription and support

Subscribe: <a href="https://rapidapi.com/gbattaglia/api/astrologer/pricing" target="_blank">https://rapidapi.com/gbattaglia/api/astrologer/pricing</a>

[Hosted API licensing](https://kerykeion.net/astrologer-api/licensing).

Your RapidAPI plan and the applicable service terms govern access to Astrologer API. Our [LibEphemeris](https://github.com/g-battaglia/libephemeris) engine uses NASA/JPL ephemeris data as the foundation for Astrologer API’s astrological calculations.

If you need higher quotas or a custom plan beyond the default tiers, reach out via [kerykeion.astrology@gmail.com](mailto:kerykeion.astrology@gmail.com) to discuss tailored options.

## Frequently asked questions

**What does “NASA precision” mean for Astrologer API?** LibEphemeris uses [NASA/JPL ephemerides](https://ssd.jpl.nasa.gov/doc/de440_de441.html) to calculate high-precision positions for the planets and the Moon.

**What is a `.leb2` file?** It stores coefficients that LibEphemeris uses to calculate positions. The release inventory lists file names, sizes and SHA-256 checksums.

**Do I need to download these files?** No. The hosted API handles the astronomical data for you.

**Can I use the hosted API in a commercial or closed-source app?** Yes. Calling the hosted API does not require publishing your application's source code.

**Can I get the data without an image?** Yes. Use a Chart Data endpoint for structured JSON without a rendered chart.

**How do I display the chart?** The `chart` field contains SVG markup, not an image URL. To display the wheel and grid separately, request `"split_chart": true` and use `chart_wheel` and `chart_grid`.

**What's the difference between `style` and `theme`?** `style` controls the wheel layout; `theme` controls its colors. Neither changes the astrological calculations.

**Should I convert the birth time to UTC?** No manual conversion is needed. Send the recorded local date and time together with the birthplace's time zone, such as `Europe/Rome`.

**Where should I keep my RapidAPI key?** Keep it on your backend, not in browser JavaScript, mobile app bundles, or public repositories.


**Do older API versions also use LibEphemeris?** Yes. Hosted v3, v4, v5, v6 and v6.1 all use LibEphemeris. No API version upgrade is needed. See the [v6.1 FAQ](https://kerykeion.net/astrologer-api/docs/v6.1/faq) and [licensing details](https://kerykeion.net/astrologer-api/licensing).


## Try the API locally

The offline demo serves fixed synthetic JSON, SVG charts and XML context without a subscription. Download the [v6.1 archive](https://github.com/g-battaglia/Astrologer-API/archive/refs/heads/v6.1.zip), extract it, open the folder containing `demo` and run these commands with Node.js 22+ and npm:

```sh
cd demo
npm ci
npm start
```

Open [the local request examples](http://127.0.0.1:8000/__demo/routes) and use `demo` as the key. The mock does not perform live calculations or forward requests.

## Hosted API v6.1 — consumer resources

-   [RapidAPI Playground](https://rapidapi.com/gbattaglia/api/astrologer/playground/)
-   [Integration guide](https://kerykeion.net/astrologer-api/docs/v6.1)
-   [Engine and licensing FAQ](https://kerykeion.net/astrologer-api/docs/v6.1/faq)

- [Request examples for 32 operations](https://github.com/g-battaglia/Astrologer-API/blob/v6.1/ENDPOINTS.md)
- [OpenAPI contract](https://github.com/g-battaglia/Astrologer-API/blob/v6.1/openapi.json)
- [Agent skill](https://github.com/g-battaglia/Astrologer-API/blob/v6.1/skills/astrologer-api/SKILL.md)
