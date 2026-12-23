"""Application configuration loader (env, optional .env file, safe defaults)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from object_scraper.common.errors import ConfigurationError

DEFAULT_PROFILE_NAME = "ObjectScraper Automation"
DEFAULT_PROFILE_ENV = r"%LOCALAPPDATA%\ObjectScraper\BrowserProfile"


def _parse_bool(value: str | None, default: bool) -> bool:
    if value is None or value.strip() == "":
        return default
    lowered = value.strip().lower()
    if lowered in {"1", "true", "yes", "on"}:
        return True
    if lowered in {"0", "false", "no", "off"}:
        return False
    raise ConfigurationError(f"Invalid boolean config value: {value!r}")


def _parse_int(value: str | None, default: int, *, min_value: int = 0) -> int:
    if value is None or value.strip() == "":
        return default
    try:
        parsed = int(value.strip())
    except ValueError as exc:
        raise ConfigurationError(f"Invalid integer config value: {value!r}") from exc
    if parsed < min_value:
        raise ConfigurationError(f"Config integer {parsed} must be >= {min_value}")
    return parsed


def _parse_float(value: str | None, default: float, *, min_value: float = 0.0) -> float:
    if value is None or value.strip() == "":
        return default
    try:
        parsed = float(value.strip())
    except ValueError as exc:
        raise ConfigurationError(f"Invalid float config value: {value!r}") from exc
    if parsed < min_value:
        raise ConfigurationError(f"Config float {parsed} must be >= {min_value}")
    return parsed


def _read_dotenv(dotenv_path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not dotenv_path.is_file():
        return values
    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        cleaned_val = val.strip().strip('"').strip("'")
        values[key.strip()] = cleaned_val
    return values


def _expand_profile_path(raw: str) -> Path:
    expanded = os.path.expandvars(raw.strip())
    if "%LOCALAPPDATA%" in expanded:
        fallback = Path.home() / "AppData" / "Local" / "ObjectScraper" / "BrowserProfile"
        return fallback
    return Path(expanded).expanduser()


def resolve_repo_root(start: Path | None = None) -> Path:
    """Resolve repository root containing pyproject.toml (fallback: cwd)."""
    candidate = (start or Path(__file__).resolve()).resolve()
    for parent in (candidate, *candidate.parents):
        if (parent / "pyproject.toml").is_file():
            return parent
    return Path.cwd().resolve()


@dataclass(frozen=True, slots=True)
class AppSettings:
    """Validated runtime settings for Object Scraper Dashboard."""

    repo_root: Path
    api_host: str
    api_port: int
    cors_origins: tuple[str, ...]
    db_path: Path
    export_dir: Path
    images_dir: Path
    log_dir: Path
    log_level: str
    browser_profile_name: str
    browser_profile_dir: Path
    chrome_executable_path: Path | None
    scraper_headless: bool
    scraper_nav_timeout_ms: int
    scraper_max_concurrency: int
    scraper_domain_delay_seconds: float
    scraper_max_retries: int
    scraper_respect_robots_txt: bool
    scraper_allow_localhost_for_tests: bool
    scraper_download_images: bool
    scraper_max_image_bytes: int
    raw_html_max_bytes: int
    google_credentials_path: Path | None
    google_sheets_default_spreadsheet_id: str
    google_sheets_default_worksheet: str

    def ensure_runtime_dirs(self) -> None:
        """Create local runtime directories for DB, exports, images, and logs."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.export_dir.mkdir(parents=True, exist_ok=True)
        self.images_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)


def load_settings(
    *,
    repo_root: Path | None = None,
    env_override: dict[str, str] | None = None,
) -> AppSettings:
    """Load and validate settings from optional .env file and process environment."""
    root = resolve_repo_root(repo_root) if repo_root else resolve_repo_root()
    dotenv_values = _read_dotenv(root / ".env")
    merged: dict[str, str] = {**dotenv_values, **os.environ}
    if env_override:
        merged.update(env_override)

    def _rel(key: str, default: str) -> Path:
        raw = merged.get(key) or default
        path = Path(os.path.expandvars(raw)).expanduser()
        return path if path.is_absolute() else (root / path)

    chrome_override_raw = (merged.get("CHROME_EXECUTABLE_PATH") or "").strip()
    chrome_override = Path(chrome_override_raw).expanduser() if chrome_override_raw else None

    creds_raw = (merged.get("GOOGLE_CREDENTIALS_PATH") or "").strip()
    creds_path = Path(os.path.expandvars(creds_raw)).expanduser() if creds_raw else None

    profile_raw = merged.get("SCRAPER_BROWSER_PROFILE_DIR") or DEFAULT_PROFILE_ENV
    profile_dir = _expand_profile_path(profile_raw)

    log_level = (merged.get("OBJECT_SCRAPER_LOG_LEVEL") or "INFO").strip().upper()
    if log_level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
        log_level = "INFO"

    cors_raw = merged.get("CORS_ORIGINS") or "http://127.0.0.1:8000,http://localhost:8000"
    cors_origins = tuple(o.strip() for o in cors_raw.split(",") if o.strip())

    return AppSettings(
        repo_root=root,
        api_host=(merged.get("API_HOST") or "127.0.0.1").strip(),
        api_port=_parse_int(merged.get("API_PORT"), 8000, min_value=1),
        cors_origins=cors_origins,
        db_path=_rel("OBJECT_SCRAPER_DB_PATH", "data/object_scraper.db"),
        export_dir=_rel("OBJECT_SCRAPER_EXPORT_DIR", "data/exports"),
        images_dir=_rel("OBJECT_SCRAPER_IMAGES_DIR", "data/images"),
        log_dir=_rel("OBJECT_SCRAPER_LOG_DIR", "logs"),
        log_level=log_level,
        browser_profile_name=(
            merged.get("SCRAPER_BROWSER_PROFILE_NAME") or DEFAULT_PROFILE_NAME
        ).strip(),
        browser_profile_dir=profile_dir,
        chrome_executable_path=chrome_override,
        # MVP V0.1 requires a visible Chrome window by default unless explicitly overridden.
        scraper_headless=_parse_bool(merged.get("SCRAPER_HEADLESS"), False),
        scraper_nav_timeout_ms=_parse_int(
            merged.get("SCRAPER_NAV_TIMEOUT_MS"), 30000, min_value=1000
        ),
        scraper_max_concurrency=_parse_int(merged.get("SCRAPER_MAX_CONCURRENCY"), 1, min_value=1),
        scraper_domain_delay_seconds=_parse_float(
            merged.get("SCRAPER_DOMAIN_DELAY_SECONDS"), 1.0, min_value=0.0
        ),
        scraper_max_retries=_parse_int(merged.get("SCRAPER_MAX_RETRIES"), 2, min_value=0),
        scraper_respect_robots_txt=_parse_bool(merged.get("SCRAPER_RESPECT_ROBOTS_TXT"), True),
        scraper_allow_localhost_for_tests=_parse_bool(
            merged.get("SCRAPER_ALLOW_LOCALHOST_FOR_TESTS"), False
        ),
        scraper_download_images=_parse_bool(merged.get("SCRAPER_DOWNLOAD_IMAGES"), False),
        scraper_max_image_bytes=_parse_int(
            merged.get("SCRAPER_MAX_IMAGE_BYTES"), 10 * 1024 * 1024, min_value=1024
        ),
        raw_html_max_bytes=_parse_int(
            merged.get("SCRAPER_RAW_HTML_MAX_BYTES"), 512 * 1024, min_value=4096
        ),
        google_credentials_path=creds_path,
        google_sheets_default_spreadsheet_id=(
            merged.get("GOOGLE_SHEETS_DEFAULT_SPREADSHEET_ID") or ""
        ).strip(),
        google_sheets_default_worksheet=(
            merged.get("GOOGLE_SHEETS_DEFAULT_WORKSHEET") or "Products"
        ).strip(),
    )
