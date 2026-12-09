# Astrologer API v3

Legacy v3 HTTP astrology API using LibEphemeris and the original Kerykeion 3.4.4 chart and compatibility logic. The API code and adapted Kerykeion implementation are covered by the GNU AGPL v3; see `LICENSE` and the original attribution in the modules.

The service expects Python 3.12, the dependencies declared in `pyproject.toml`, an `ASTROLOGER_RUNTIME_CONFIG` path to a TOML configuration, and `ASTROLOGER_EPHEMERIS_FILE` pointing to a compatible local Extended Core coefficient file. Set `RAPID_API_SECRET_KEY` when running with debug disabled and supply `GEONAMES_USERNAME` for location lookup. The configuration contains app name, version, description, debug flag, docs paths, log level, admin email and allowed-origin/host lists. Launch `uvicorn app.main:app` after installing the API and providing the configuration. The public API paths are `/api/v3/*` and `/api/v1/city-data`; readiness is excluded from the public schema.
