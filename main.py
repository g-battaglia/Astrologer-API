"""
This is part of Astrologer API (C) 2023 Giacomo Battaglia
"""

from __future__ import annotations

import asyncio
import logging
import logging.config
import os
import threading
import time
from collections.abc import Awaitable, Callable
from contextlib import asynccontextmanager, suppress
from typing import cast

import anyio
from .utils.occultation import acquire_native_search_pool, release_native_search_pool, native_search_reuse_enabled
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute, iter_route_contexts

from .routers import (
    misc,
    charts,
    data,
    context,
    moon_phase,
    astro_calendar,
    fixed_stars,
    fixed_star_discovery,
    sun_times,
    moon_voc,
    dominants,
    returns,
    predictive,
    events,
    transits,
    ephemeris,
    analysis,
    traditional,
    locational,
    reports,
)
from .config.version import API_PREFIX, API_VERSION
from .routers.legacy import register_legacy_v6_routes
from .config.settings import settings
from .mcp.server import create_mcp_server, mcp as default_mcp_server
from .middleware.secret_key_checker_middleware import SecretKeyCheckerMiddleware, auth_is_open
from .middleware.ephemeris_debug_middleware import EphemerisDebugMiddleware
from .middleware.ephemeris_readiness_middleware import EphemerisReadinessMiddleware
from .middleware.request_logging_middleware import RequestLoggingMiddleware
from .utils.cache_release import cache_release_loop, release_cache
from .utils.ephemeris_readiness import is_ephemeris_ready
from .types.response_models import Public422Response
from .utils.logging_utils import get_request_id, log_exception
from .utils.observability import emit, engine_event, register_routes, request_fields
from .utils.operational_alerts import shutdown as stop_alerts, startup as start_alerts
from .utils.source_errors import source_failure
from .utils.validation_helpers import format_extra_field_error


logging.config.dictConfig(settings.LOGGING_CONFIG)

# Installed package versions are attached by the closed formatter. Importing
# the app does not prove inventory validation or worker warm-up succeeded.
_logger = logging.getLogger(__name__)
try:
    from kerykeion.ephemeris_backend import BACKEND_NAME as _backend
except Exception:
    _backend = "unknown"
emit(_logger, "engine.starting", backend=_backend, outcome="initializing", availability_impact="unknown")


# Pre-warm polling. Marker-absent polls cost one stat(), so a short interval is
# cheap; the deadline stops an unprovisionable worker from polling forever.
_PREWARM_POLL_INTERVAL_S = 2.0
_PREWARM_MAX_WAIT_S = 900.0
# Retained until a retry's worker really exits, including after its awaiter is
# cancelled. A later lifespan never queues another inventory scan behind it.
_PREWARM_CACHE_RETRY_LOCK = threading.Lock()


def _prewarm_enabled() -> bool:
    return os.environ.get("EPHEMERIS_PREWARM", "true").lower() not in ("0", "false", "no")


def _prewarm_required() -> bool:
    return os.environ.get("EPHEMERIS_REQUIRE_PREWARM", "false").lower() in ("1", "true", "yes")


def _warm_ephemeris_readers() -> bool:
    """Open, warm and then release the sealed readers. Blocking — thread only.

    Cooling an unvalidated reader would violate the startup boundary, so this
    only ever runs once the manifest-backed readiness gate has passed.
    """
    from kerykeion import AstrologicalSubjectFactory

    AstrologicalSubjectFactory.from_birth_data(
        name="warmup",
        year=2000,
        month=1,
        day=1,
        hour=0,
        minute=0,
        city="Greenwich",
        nation="GB",
        lng=0.0,
        lat=51.48,
        tz_str="Etc/UTC",
        online=False,
        suppress_geonames_warning=True,
    )
    # Prime the required cumulative tiers in this worker. Minor bodies have
    # narrower source windows, so the historical probes use core planets only.
    tier = os.environ.get("EPHEMERIS_REQUIRED_TIER", "base").strip().lower()
    years = {"base": (), "medium": (1700,), "extended": (1700, 1000, -1000)}[tier]
    for year in years:
        AstrologicalSubjectFactory.from_birth_data(
            name="warmup",
            year=year,
            month=1,
            day=1,
            hour=12,
            minute=0,
            city="Greenwich",
            nation="GB",
            lng=0.0,
            lat=51.48,
            tz_str="Etc/UTC",
            online=False,
            suppress_geonames_warning=True,
            active_points=["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto"],
        )
    released = release_cache()
    if released:
        _logger.info("Ephemeris page cache release requested")
    return released


async def _retry_warmup_cache_release(deadline: float) -> None:
    """Bound best-effort retry waits without delaying availability or shutdown."""
    stopped = threading.Event()

    def attempt() -> bool:
        # Worker cancellation cannot interrupt native I/O. Keep single-flight
        # ownership until it exits, and skip the next step after cancellation.
        # No application/request objects or lifespan resources enter this job.
        if not _PREWARM_CACHE_RETRY_LOCK.acquire(blocking=False):
            return False
        try:
            if stopped.is_set() or time.monotonic() >= deadline:
                return False
            if not is_ephemeris_ready():
                return False
            if stopped.is_set() or time.monotonic() >= deadline:
                return False
            # An already-running call may finish after its awaiter is gone.
            # Readiness publishes under its own lock; cache advice retains
            # acquired image owners and decoded coefficients, without closing
            # readers. Neither operation publishes worker warm-up state.
            return release_cache()
        finally:
            _PREWARM_CACHE_RETRY_LOCK.release()

    try:
        while (remaining := deadline - time.monotonic()) > 0:
            released = False
            with anyio.move_on_after(remaining) as waiting:
                released = await anyio.to_thread.run_sync(attempt, abandon_on_cancel=True)
            if waiting.cancel_called:
                break
            if released:
                _logger.info("Ephemeris page cache release requested after readiness refresh")
                return
            await asyncio.sleep(min(_PREWARM_POLL_INTERVAL_S, max(0.0, deadline - time.monotonic())))
        _logger.warning("Ephemeris warm-up cache release retry deadline reached")
    except asyncio.CancelledError:
        raise
    except Exception as exc:
        # Cache advice is best effort; a retry failure does not undo warm-up.
        _logger.warning("Ephemeris warm-up cache release retry failed (%s)", type(exc).__name__)
    finally:
        stopped.set()


async def _prewarm_when_ready(application: FastAPI | None = None) -> None:
    """Wait for provisioning and prepare readers outside request handling.

    The marker may appear after HTTP startup. Polling validates and warms the
    data in a worker thread without blocking the event loop. Without a managed
    data directory, readiness proceeds directly to warm-up.
    """
    try:
        deadline = time.monotonic() + _PREWARM_MAX_WAIT_S
        while True:
            # Cheap until the marker lands (a bare stat); the single expensive
            # validation then runs here, in a thread — never on the event loop
            # and never inside a request holding _cache_lock.
            if await anyio.to_thread.run_sync(is_ephemeris_ready):
                break
            if time.monotonic() >= deadline:
                engine_event(_logger, "engine.unavailable", backend=_backend)
                if application is not None:
                    application.state.ephemeris_warmup_state = "warmup-failed"
                return
            await asyncio.sleep(_PREWARM_POLL_INTERVAL_S)

        released = await anyio.to_thread.run_sync(_warm_ephemeris_readers)
        if application is not None:
            pool = acquire_native_search_pool()
            application.state.native_search_pool = pool
            if pool is not None:
                await pool.start()
        if application is not None:
            application.state.ephemeris_warmup_state = "ready"
        from .utils.ephemeris_readiness import get_cached_ephemeris_status

        engine_event(_logger, "engine.ready", get_cached_ephemeris_status(), backend=_backend)
        if released is False:
            await _retry_warmup_cache_release(deadline)
    except asyncio.CancelledError:
        raise
    except Exception:
        # Keep liveness available, but required warm-up must fail closed.
        if application is not None:
            application.state.ephemeris_warmup_state = "warmup-failed"
        engine_event(_logger, "engine.unavailable", backend=_backend)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Warm the sealed runtime and own this app's MCP session manager."""
    start_alerts()
    prewarm_task: asyncio.Task | None = None
    app.state.ephemeris_warmup_required = _prewarm_required()
    app.state.ephemeris_warmup_state = "warming"
    app.state.native_search_pool = None
    if native_search_reuse_enabled() and not _prewarm_enabled():
        raise RuntimeError("NATIVE_SEARCH_REUSE requires EPHEMERIS_PREWARM")
    if app.state.ephemeris_warmup_required and not _prewarm_enabled():
        raise RuntimeError("EPHEMERIS_REQUIRE_PREWARM requires EPHEMERIS_PREWARM")
    cache_stop = asyncio.Event()
    cache_task = asyncio.create_task(cache_release_loop(cache_stop))
    if _prewarm_enabled():
        prewarm_task = asyncio.create_task(_prewarm_when_ready(app))
    else:
        _logger.info("Ephemeris pre-warm skipped (EPHEMERIS_PREWARM=false)")
    try:
        mcp_server = app.state.mcp_server
        async with mcp_server.session_manager.run():
            yield
    finally:
        # Stop polling and cancel the retry wait. A native retry already in
        # flight may finish safely with process-owned state; its stop token
        # prevents further steps and its single-flight ownership prevents
        # replacement retries from piling up across lifespan cycles.
        if prewarm_task is not None:
            prewarm_task.cancel()
            with suppress(asyncio.CancelledError):
                await prewarm_task
        try:
            await release_native_search_pool(app.state.native_search_pool)
        finally:
            app.state.native_search_pool = None
            cache_stop.set()
            with suppress(asyncio.CancelledError):
                await cache_task
            await anyio.to_thread.run_sync(stop_alerts)
        # The heavy pool is deliberately NOT shut down here: it is module-level
        # state shared across lifespan cycles, so shutting it down would break
        # any process that starts the app twice (sequential TestClient context
        # managers, in-process restarts) with "cannot schedule new futures after
        # shutdown". Its non-daemon workers are joined at interpreter exit.


def generate_operation_id(route: APIRoute) -> str:
    """Derive a readable, stable operationId from the route path.

    FastAPI's default mangles the function name together with the whole path
    and the verb — ``transit_batch_data_api_v6_chart_data_transit_batch_post``.
    That string is not an internal detail: RapidAPI shows the operationId as
    the endpoint's NAME in its UI, and SDK generators turn it into a method
    name. The path alone already identifies the operation uniquely, so this
    builds camelCase from it: ``chartDataTransitBatch``.

    Stability matters more than beauty here — the id is a public identifier
    that SDK users call, so it is derived only from the URL, which changing
    would be a breaking change anyway.
    """
    segments = [segment for segment in route.path.removeprefix(API_PREFIX + "/").split("/") if segment]
    words: list[str] = []
    for segment in segments:
        # Path params ({planet}) describe the same operation; the literal
        # segments already disambiguate it.
        if segment.startswith("{"):
            continue
        words.extend(part for part in segment.replace("-", "_").split("_") if part)

    if not words:
        return route.name

    head, *tail = words
    return head.lower() + "".join(word.capitalize() for word in tail)


# ------------------------------------------------------------------------------
# OpenAPI metadata: tag descriptions and the error responses every calculation
# route can actually emit (kept in sync with app/utils/router_utils.handle_exception
# and the auth/readiness middleware).
# ------------------------------------------------------------------------------

OPENAPI_TAGS = [
    {"name": "Charts", "description": "Rendered SVG wheels plus the full chart data: natal, synastry, composite, transit, solar and lunar returns, and the current sky."},
    {"name": "Chart Data", "description": "The same calculations as Charts, JSON only (no SVG rendering): subjects, chart data, transit batches and the compatibility score."},
    {"name": "AI Context", "description": "Chart data plus an AI-optimized prose `context` string, ready to feed to a language model."},
    {"name": "Moon Phase", "description": "Moon phase details for a moment and location, with `now-utc` variants and AI context."},
    {"name": "Sun & Planetary Hours", "description": "Sunrise, sunset, twilights and the 24 Chaldean planetary hours for a civil date and location."},
    {"name": "Void of Course Moon", "description": "Void-of-course state at a moment and VoC windows over a date range."},
    {"name": "Dominants", "description": "Chart dominants: planet, sign, element, modality and house, with selectable strategy."},
    {"name": "Returns", "description": "Heliocentric and lunar-node-crossing returns, available as charts, data and context."},
    {"name": "Predictive", "description": "Progressions, solar arc directions and primary directions."},
    {"name": "Events", "description": "Astronomical events and bounded searches."},
    {"name": "Transits", "description": "Transit batches, timelines and daily aspects."},
    {"name": "Ephemeris", "description": "Bounded ephemeris tables."},
    {"name": "Analysis", "description": "Midpoints, declinations and planetary-node analysis."},
    {"name": "Traditional", "description": "Time lords and horary indicators."},
    {"name": "Locational", "description": "Relocated charts and astro-cartography."},
    {"name": "Reports", "description": "Text reports from astrological calculations."},
    {"name": "Astro Calendar", "description": "A month-grid aggregator: ingresses, lunations, eclipses, stations, VoC windows, aspectarian, sign and retrograde periods."},
    {"name": "Fixed Stars", "description": "The fixed-star catalog usable with `subject.active_fixed_stars`."},
]

_ERROR_EXAMPLE = {"status": "ERROR", "message": "..."}
CALCULATION_ERROR_RESPONSES: dict = {
    400: {
        "description": "Typed calculation error (`error_type`: `DstTransitionError`, `DateRangeError`, `GeoNamesLookupError`, or a kerykeion domain error). Fix the input; do not retry unchanged.",
        "content": {"application/json": {"example": {"status": "ERROR", "message": "Ambiguous local time.", "error_type": "DstTransitionError"}}},
    },
    403: {
        "description": "Missing or invalid API secret header.",
        "content": {"application/json": {"example": {"status": "KO", "message": "Forbidden: Invalid or missing secret key"}}},
    },
    500: {
        "description": "Unexpected server error (sanitized).",
        "content": {"application/json": {"example": {"status": "ERROR", "message": "Internal server error. The failure has been logged.", "error_type": "InternalServerError"}}},
    },
    502: {
        "description": "Upstream GeoNames lookup unreachable (only when resolving a city via `geonames_username`).",
        "content": {"application/json": {"example": _ERROR_EXAMPLE}},
    },
    503: {
        "description": "Sealed ephemeris runtime still provisioning (`error_type`: `ServiceInitializing`, `Retry-After: 60`) or a feature unsupported by the deployment.",
        "content": {"application/json": {"example": {"status": "ERROR", "message": "Service initializing", "error_type": "ServiceInitializing"}}},
    },
    504: {
        "description": "A long search exceeded its time budget; reduce the span, `count` or resolution and retry.",
        "content": {"application/json": {"example": _ERROR_EXAMPLE}},
    },
}
CALCULATION_ERROR_RESPONSES[422] = {
    "description": "Request validation or a typed capability/resource refusal.",
    "model": Public422Response,
}
READONLY_ERROR_RESPONSES: dict = {k: CALCULATION_ERROR_RESPONSES[k] for k in (403, 500, 503)}


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Custom handler for validation errors that provides helpful suggestions
    when users send incorrect field names.
    """
    enriched_errors = []

    for error in exc.errors():
        error_type = error.get("type", "")

        # Check if this is an "extra fields not permitted" error
        if error_type == "extra_forbidden":
            # Get the field name from the location
            location = error.get("loc", [])
            if location:
                field_name = str(location[-1])
                enriched_message = format_extra_field_error(field_name, list(location))
                enriched_errors.append(
                    {
                        "loc": location,
                        "msg": enriched_message,
                        "type": error_type,
                    }
                )
                continue

        # Enrich "missing" errors with a readable field path
        if error_type == "missing":
            location = error.get("loc", [])
            parts = [str(loc) for loc in location if loc != "body"]
            if len(parts) >= 2:
                field_name = parts[-1]
                parent_path = ".".join(parts[:-1])
                msg = f"Field required: '{field_name}' is missing in '{parent_path}'."
            elif len(parts) == 1:
                msg = f"Field required: '{parts[0]}' is missing."
            else:
                msg = error.get("msg", "Field required")
            enriched_errors.append({"loc": location, "msg": msg, "type": error_type})
            continue

        # For other errors, sanitize the error to be JSON serializable
        # Remove 'ctx' which may contain non-serializable objects like ValueError
        sanitized_error = {
            "loc": error.get("loc"),
            "msg": error.get("msg"),
            "type": error_type,
        }
        enriched_errors.append(sanitized_error)

    emit(
        _logger,
        "api.validation",
        level=logging.WARNING,
        request_id=get_request_id(request),
        issue_count=len(enriched_errors),
        http_status=422,
        outcome="invalid_arguments",
        availability_impact="none",
        **request_fields(request),
    )

    return JSONResponse(
        status_code=422,
        content={
            "status": "ERROR",
            "message": "Validation failed",
            "errors": enriched_errors,
        },
    )


async def global_exception_handler(request: Request, exc: Exception):
    source_result = source_failure(exc)
    if source_result is not None:
        status_code, content = source_result
        emit(_logger, "api.source", level=logging.WARNING, http_status=status_code, fault="source", outcome="unavailable", availability_impact="unavailable", **request_fields(request))
        return JSONResponse(
            status_code=status_code,
            headers={"Retry-After": "2"} if status_code == 503 else None,
            content=content,
        )
    log_exception(_logger, request, "unhandled request", exc)
    return JSONResponse(
        status_code=500,
        content={"status": "ERROR", "message": "Internal Server Error"},
    )


async def deprecated_mcp_sse(request: Request) -> Response:
    """Retire the stateful legacy transport without redirecting protocols."""
    return JSONResponse(
        status_code=410,
        content={
            "status": "ERROR",
            "message": "The legacy MCP SSE transport has been retired. Use Streamable HTTP at /api/v6.1/mcp/.",
            "error_type": "TransportRetired",
        },
    )


def _describe_moon_phase_event_times(schema: dict) -> None:
    """Document the API wire exception without changing dependency model types."""
    contract = (
        "API event timestamps normally retain the subject's local offset. "
        "Historical offsets containing seconds are represented in UTC because "
        "RFC 3339 cannot encode such offsets. The instant and available fractional "
        "seconds are preserved; the requested timezone and civil day are unchanged."
    )
    schemas = schema.get("components", {}).get("schemas", {})
    for name, fields in (
        ("MoonPhaseSunInfoModel", ("sunrise", "sunset", "solar_noon")),
        ("MoonPhaseMoonSummaryModel", ("moonrise", "moonset")),
    ):
        model = schemas.get(name)
        if model is None:
            continue
        description = model.get("description", "")
        if contract not in description:
            model["description"] = f"{description}\n\n{contract}".strip()
        for field in fields:
            model["properties"][field]["description"] = f"{contract} Null when no event is supplied."


def _install_openapi_security(application: FastAPI) -> None:
    base_openapi = application.openapi

    def openapi_with_security():
        schema = base_openapi()
        _describe_moon_phase_event_times(schema)
        names = settings.secret_key_names
        if isinstance(names, str):
            names = [names] if names else []
        if names:
            schemes = {name.replace("-", ""): {"type": "apiKey", "name": name, "in": "header"} for name in names}
            schema.setdefault("components", {}).setdefault("securitySchemes", {}).update(schemes)
            security = [{key: []} for key in schemes]
            public_paths = {"/health", "/ready"}
            for path, path_item in schema.get("paths", {}).items():
                for operation in path_item.values():
                    if isinstance(operation, dict) and "responses" in operation:
                        operation["security"] = [] if path in public_paths else security
        return schema

    application.openapi = openapi_with_security  # type: ignore[method-assign]


class MarketplaceFastAPI(FastAPI):
    def build_middleware_stack(self):
        # The wrapper observes the response from Starlette's outer error
        # handler as well as responses returned by application middleware.
        return RequestLoggingMiddleware(super().build_middleware_stack())


def create_app(mcp_server=None) -> FastAPI:
    """Create an independent application and MCP lifecycle."""
    if mcp_server is None:
        mcp_server = create_mcp_server()

    app_class = MarketplaceFastAPI if os.getenv("OBSERVABILITY_ROLE") == "marketplace" else FastAPI
    application = app_class(
        debug=settings.debug,
        docs_url=settings.docs_url,
        redoc_url=settings.redoc_url,
        generate_unique_id_function=generate_operation_id,
        title="Astrologer API",
        version=API_VERSION,
        summary="Data Driven Astrology",
        description=(
            "The Astrologer API is a RESTful service providing extensive astrology calculations, designed for seamless "
            "integration into projects. It offers a rich set of astrological charts and data, making it an invaluable tool "
            "for both developers and astrology enthusiasts.\n\n"
            "All calculation routes live under `/api/v6.1` and are POST unless noted; requests authenticate with an API secret "
            "header (see the security schemes). A stateless Model Context Protocol server is mounted at `/api/v6.1/mcp/` "
            "(Streamable HTTP). `GET /health` and `GET /ready` are unauthenticated liveness/readiness probes."
        ),
        openapi_tags=OPENAPI_TAGS,
        contact={
            "name": "Kerykeion Astrology",
            "url": "https://www.kerykeion.net/",
            "email": settings.admin_email,
        },
        license_info={
            "name": "AGPL-3.0",
            "url": "https://www.gnu.org/licenses/agpl-3.0.html",
        },
        lifespan=lifespan,
    )
    application.state.mcp_server = mcp_server

    application.include_router(charts.router, tags=["Charts"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(data.router, tags=["Chart Data"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(context.router, tags=["AI Context"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(moon_phase.router, tags=["Moon Phase"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(sun_times.router, tags=["Sun & Planetary Hours"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(moon_voc.router, tags=["Void of Course Moon"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(dominants.router, tags=["Dominants"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(returns.router, tags=["Returns"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(predictive.router, tags=["Predictive"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(events.router, tags=["Events"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(transits.router, tags=["Transits"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(ephemeris.router, tags=["Ephemeris"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(analysis.router, tags=["Analysis"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(traditional.router, tags=["Traditional"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(locational.router, tags=["Locational"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(reports.router, tags=["Reports"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(astro_calendar.router, tags=["Astro Calendar"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(fixed_stars.router, tags=["Fixed Stars"], responses=READONLY_ERROR_RESPONSES)
    application.include_router(fixed_star_discovery.router, tags=["Fixed Stars"], responses=CALCULATION_ERROR_RESPONSES)
    application.include_router(misc.router, tags=["Miscellaneous"])

    register_legacy_v6_routes(application)

    # Mounted directly: FastAPI routers do not propagate Starlette Mounts.
    application.mount("/api/v6.1/mcp", mcp_server.streamable_http_app())
    application.add_route("/api/v6.1/mcp-sse", deprecated_mcp_sse, methods=["GET", "POST"])
    application.add_route("/api/v6.1/mcp-sse/{legacy_path:path}", deprecated_mcp_sse, methods=["GET", "POST"])

    application.add_exception_handler(
        RequestValidationError,
        cast(Callable[[Request, Exception], Response | Awaitable[Response]], validation_exception_handler),
    )
    application.add_exception_handler(Exception, global_exception_handler)
    _install_openapi_security(application)

    # Added first = innermost, so authentication still precedes readiness.
    application.add_middleware(EphemerisReadinessMiddleware)

    if not settings.debug:
        configured_secret_keys = [
            key
            for key in (
                settings.rapid_api_secret_key,
                settings.astrologer_studio_secret_key,
                settings.private_astrologer_api_secret_key,
                settings.rapid_api_key,
            )
            if key
        ]
        allow_no_auth = os.environ.get("ASTROLOGER_ALLOW_NO_AUTH", "").lower() in ("1", "true", "yes")
        if auth_is_open(settings.secret_key_names, configured_secret_keys) and not allow_no_auth:
            raise RuntimeError(
                "Authentication is not configured while debug=false: secret key values "
                "(rapid_api_secret_key / astrologer_studio_secret_key / private_astrologer_api_secret_key / "
                "rapid_api_key) and/or secret_key_names are empty, which would let the middleware pass every "
                "request through. Refusing to start an unauthenticated production API. "
                "Set ASTROLOGER_ALLOW_NO_AUTH=true to override for local testing."
            )
        application.add_middleware(
            SecretKeyCheckerMiddleware,
            secret_key_names=settings.secret_key_names,
            secret_keys=configured_secret_keys,
        )

    if settings.enable_tracing:
        application.add_middleware(EphemerisDebugMiddleware)

    _logger.warning(
        "CORS posture: allow_origins='*' with allow_credentials=True (open by design); allowed_cors_origins=%r and allowed_hosts (%d entries) from config are not enforced.",
        settings.allowed_cors_origins,
        len(settings.allowed_hosts),
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_routes(iter_route_contexts(application.routes))
    return application


# Production ASGI entrypoint and backwards-compatible global test surface.
app = create_app(default_mcp_server)
