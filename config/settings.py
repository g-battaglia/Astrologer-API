"""
    This is part of Astrologer API (C) 2023 Giacomo Battaglia
"""

from pathlib import Path
from logging import getLogger
from os import getenv
from pydantic_settings import BaseSettings
from tomllib import load as load_toml


logger = getLogger(__name__)

# The service accepts a caller-provided configuration. Deployment-specific
# paths, settings and credentials are not part of the API source.
config_path = getenv('ASTROLOGER_RUNTIME_CONFIG')
if not config_path:
    raise RuntimeError('ASTROLOGER_RUNTIME_CONFIG is required')
with Path(config_path).open('rb') as config_file:
    config = load_toml(config_file)


class Settings(BaseSettings):
    # Environment variables
    rapid_api_secret_key: str = getenv("RAPID_API_SECRET_KEY", "")
    geonames_username: str = getenv("GEONAMES_USERNAME") or config.get('geonames_username', '')

    # Config file
    admin_email: str = config["admin_email"]
    allowed_hosts: list = config["allowed_hosts"]
    allowed_cors_origins: list = config["allowed_cors_origins"]
    app_name: str = config["app_name"]
    description: str = config["description"]
    debug: bool = config["debug"]
    docs_url: str | None = config["docs_url"]
    redoc_url: str | None = config["redoc_url"]
    version: str = config["version"]
    log_level: int = config["log_level"]


settings = Settings()
