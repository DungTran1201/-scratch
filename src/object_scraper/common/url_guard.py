"""URL validation, canonicalization, and SSRF guard for scraping inputs and redirects."""

from __future__ import annotations

import ipaddress
import socket
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from object_scraper.common.errors import UrlValidationError

_ALLOWED_SCHEMES = frozenset({"http", "https"})
_BLOCKED_HOSTNAMES = frozenset(
    {
        "localhost",
        "localhost.localdomain",
        "metadata.google.internal",
        "metadata.goog",
    }
)
_TRACKING_PARAM_PREFIXES = ("utm_",)
_TRACKING_PARAM_EXACT = frozenset(
    {"fbclid", "gclid", "mc_cid", "mc_eid", "ref_src", "_ga", "igshid"}
)


def _is_unsafe_ip(ip_obj: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    """Return True if an IP belongs to loopback, private, link-local, or reserved space."""
    if isinstance(ip_obj, ipaddress.IPv6Address) and ip_obj.ipv4_mapped is not None:
        ip_obj = ip_obj.ipv4_mapped
    return bool(
        ip_obj.is_private
        or ip_obj.is_loopback
        or ip_obj.is_link_local
        or ip_obj.is_multicast
        or ip_obj.is_reserved
        or ip_obj.is_unspecified
    )


def _check_host_ssrf(host: str, *, allow_localhost: bool, resolve_dns: bool) -> None:
    lowered = host.strip("[]").lower().rstrip(".")
    if not lowered:
        raise UrlValidationError("URL is missing a hostname.")

    is_localhost_name = lowered in {"localhost", "localhost.localdomain"}
    if lowered in _BLOCKED_HOSTNAMES and not (allow_localhost and is_localhost_name):
        raise UrlValidationError(f"Blocked internal/metadata hostname: {host}")

    # Literal IP check
    try:
        literal_ip = ipaddress.ip_address(lowered)
    except ValueError:
        literal_ip = None

    if literal_ip is not None:
        if allow_localhost and literal_ip.is_loopback:
            return
        if _is_unsafe_ip(literal_ip):
            raise UrlValidationError(f"Blocked private/internal IP address: {host}")
        return

    if allow_localhost and is_localhost_name:
        return

    if not resolve_dns:
        return

    try:
        infos = socket.getaddrinfo(lowered, None, proto=socket.IPPROTO_TCP)
    except socket.gaierror:
        # Leave resolution failures to the browser navigation step (reported cleanly as DNS error).
        return

    for info in infos:
        addr_raw = info[4][0]
        try:
            resolved_ip = ipaddress.ip_address(addr_raw)
        except ValueError:
            continue
        if _is_unsafe_ip(resolved_ip) and not (allow_localhost and resolved_ip.is_loopback):
            raise UrlValidationError(f"Hostname '{host}' resolves to blocked IP: {addr_raw}")


def validate_scrape_url(
    raw_url: str,
    *,
    allow_localhost: bool = False,
    resolve_dns: bool = False,
    max_length: int = 2048,
) -> str:
    """Validate an HTTP/HTTPS URL and guard against SSRF attacks.

    Returns the trimmed URL when valid; raises UrlValidationError otherwise.
    """
    if not isinstance(raw_url, str):
        raise UrlValidationError("URL must be a string.")
    url = raw_url.strip()
    if not url:
        raise UrlValidationError("URL cannot be empty.")
    if len(url) > max_length:
        raise UrlValidationError(f"URL exceeds maximum allowed length ({max_length}).")
    if any(ch in url for ch in ("\r", "\n", "\t", "\x00")):
        raise UrlValidationError("URL contains invalid control characters.")

    parts = urlsplit(url)
    scheme = parts.scheme.lower()
    if scheme not in _ALLOWED_SCHEMES:
        raise UrlValidationError(
            f"Unsupported URL scheme '{parts.scheme}'. Only HTTP/HTTPS allowed."
        )
    if not parts.netloc or not parts.hostname:
        raise UrlValidationError("URL must include a valid host.")
    if parts.username or parts.password:
        raise UrlValidationError("Embedded credentials in URL are not allowed.")

    _check_host_ssrf(parts.hostname, allow_localhost=allow_localhost, resolve_dns=resolve_dns)
    return urlunsplit((scheme, parts.netloc, parts.path or "/", parts.query, parts.fragment))


def canonicalize_url(url: str) -> str:
    """Normalize a validated URL by stripping fragments and known tracking query parameters."""
    parts = urlsplit(url.strip())
    scheme = parts.scheme.lower()
    netloc = parts.netloc.lower()
    if (scheme == "http" and netloc.endswith(":80")) or (
        scheme == "https" and netloc.endswith(":443")
    ):
        netloc = netloc.rsplit(":", 1)[0]
    path = parts.path.rstrip("/") or "/"
    filtered_params = [
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=False)
        if k.lower() not in _TRACKING_PARAM_EXACT
        and not k.lower().startswith(_TRACKING_PARAM_PREFIXES)
    ]
    filtered_params.sort()
    query = urlencode(filtered_params)
    return urlunsplit((scheme, netloc, path, query, ""))
