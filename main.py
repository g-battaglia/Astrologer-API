"""
    This is part of Astrologer API (C) 2023 Giacomo Battaglia
"""


import logging
import libephemeris as ephe
import os

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.middleware.base import BaseHTTPMiddleware

from .routers import astrology
from .routers import geonames
from .config.settings import settings
from .middleware.rapidapi_middleware import RapidApiMiddleware
from .middleware.status_middleware import add_process_time_header
from .utils.legacy_validation import legacy_request_validation


logging.basicConfig(
    force=True,
    format="[%(asctime)s] %(levelname)4s - %(message)s - Module: %(name)s",
    level=settings.log_level,
)

app = FastAPI(
    debug=settings.debug,
    title=settings.app_name,
    version=settings.version,
    description=settings.description,
    docs_url=settings.docs_url,
    redoc_url=settings.redoc_url,
)

# Require an explicit, locally provisioned coefficient file. Historical
# coverage remains part of the API contract; no network fallback is used.
leb_file = os.environ.get('ASTROLOGER_EPHEMERIS_FILE')
if not leb_file:
    raise RuntimeError('ASTROLOGER_EPHEMERIS_FILE is required')
os.environ.setdefault('LIBEPHEMERIS_LEB_READER', 'indexed')
ephe.set_precision_tier('extended')
ephe.set_leb_file(leb_file)
ephe.set_network_policy('sealed')
ephe.set_auto_spk_download(False)
ephe.set_calc_mode('leb')

# Fail startup if the immutable data inventory cannot serve all legacy bodies.
for body_id in range(12):
    ephe.calc(2451545.0, body_id, 258)

# Internal deployment readiness; intentionally omitted from the public schema.
# The import-time preflight above must have succeeded before this is reachable.
@app.get('/ready', include_in_schema=False)
def ready():
    return {'status': 'ready', 'backend': 'libephemeris'}

# Routers #
app.include_router(astrology.router, tags=["Astrology"])
app.include_router(geonames.router, tags=["Geonames"])
app.add_exception_handler(RequestValidationError, legacy_request_validation)

# Middleware #
app.add_middleware(BaseHTTPMiddleware, dispatch=add_process_time_header)
# With the decorator function would be:
# app.middleware("http")(add_process_time_header)

if settings.debug is False:
    if not settings.rapid_api_secret_key:
        raise RuntimeError('RAPID_API_SECRET_KEY must be configured for deployed services')
    app.add_middleware(
        RapidApiMiddleware,
        secret_keys=[
            settings.rapid_api_secret_key,
        ],
    )
