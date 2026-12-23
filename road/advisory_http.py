"""Anonymous, bounded reads of the dependency watch's public sources."""
import os
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import (
    HTTPDefaultErrorHandler,
    HTTPErrorProcessor,
    HTTPRedirectHandler,
    HTTPSHandler,
    OpenerDirector,
    ProxyHandler,
    Request,
)


ALLOWED_HOSTS = frozenset({
    "pypi.org",
    "registry.npmjs.org",
    "api.github.com",
    "api.osv.dev",
})


class NoRedirectHandler(HTTPRedirectHandler):
    """Refuse all HTTP redirects fail-closed so public reads cannot be rerouted."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if fp is not None:
            fp.close()
        raise ValueError(f"public metadata redirect refused (HTTP {code})")

    def http_error_302(self, req, fp, code, msg, headers):
        if fp is not None:
            fp.close()
        raise ValueError(f"public metadata redirect refused (HTTP {code})")

    http_error_301 = http_error_303 = http_error_307 = http_error_308 = http_error_302


def public_routing():
    routes = {}
    for name in ("http_proxy", "https_proxy", "all_proxy", "no_proxy"):
        for key in (name.upper(), name):
            if key not in os.environ:
                continue
            value = os.environ[key]
            if name == "no_proxy":
                if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in value):
                    continue
            else:
                if not value or any(ch.isspace() or ord(ch) < 0x20 or ord(ch) == 0x7F for ch in value):
                    continue
                try:
                    route = urlsplit(value)
                    port = route.port
                except ValueError:
                    continue
                if (route.scheme not in ("http", "https") or not route.hostname or route.username is not None
                        or route.password is not None or "@" in route.netloc or route.query or "?" in value
                        or route.fragment or "#" in value or route.path not in ("", "/")
                        or (port is not None and not (1 <= port <= 65535))):
                    continue
            routes[key] = value
    return routes


def _validate_public_url(url):
    if not isinstance(url, str) or not url:
        raise ValueError("public metadata URL must be a non-empty string")
    if any(ch.isspace() or ord(ch) < 0x20 or ord(ch) == 0x7F for ch in url):
        raise ValueError("public metadata URL contains disallowed whitespace or control characters")
    if not url.startswith("https://"):
        raise ValueError("public metadata URL must use the lowercase https scheme")
    parsed = urlsplit(url)
    if parsed.scheme != "https":
        raise ValueError("public metadata URL must use the https scheme")
    if parsed.fragment or "#" in url:
        raise ValueError("public metadata URL must not contain a fragment")
    if parsed.username is not None or parsed.password is not None or "@" in parsed.netloc:
        raise ValueError("public metadata URL must not contain userinfo")
    host = parsed.hostname
    if not host or host.lower() not in ALLOWED_HOSTS:
        raise ValueError(f"public metadata host refused: {host!r}")
    port = parsed.port
    if port not in (None, 443):
        raise ValueError(f"public metadata port refused: {port}")


def _public_opener(proxies):
    opener = OpenerDirector()
    for handler in (
        ProxyHandler(proxies),
        HTTPSHandler(),
        NoRedirectHandler(),
        HTTPDefaultErrorHandler(),
        HTTPErrorProcessor(),
    ):
        opener.add_handler(handler)
    return opener


def read_public(request, limit):
    if isinstance(request, Request):
        if request.fragment is not None:
            raise ValueError("public metadata URL must not contain a fragment")
        if getattr(request, "_tunnel_host", None) is not None:
            raise ValueError("public metadata request must not be pre-proxied")
        url = request.full_url
        _validate_public_url(url)
        if request.host != urlsplit(url).netloc or request.type != "https":
            raise ValueError("public metadata request host must match URL authority")
    else:
        url = request
        _validate_public_url(url)
    routing = public_routing()
    https_proxy = (
        routing.get("https_proxy")
        or routing.get("HTTPS_PROXY")
        or routing.get("all_proxy")
        or routing.get("ALL_PROXY")
    )
    proxies = {"https": https_proxy} if https_proxy else {}
    opener = _public_opener(proxies)
    try:
        with opener.open(request, timeout=8) as response:
            status = getattr(response, "status", None)
            if status != 200:
                raise ValueError(f"public metadata unexpected HTTP status {status}")
            data = response.read(limit + 1)
    except HTTPError as exc:
        if exc.fp is not None:
            exc.fp.close()
        raise ValueError(f"public metadata HTTP error {exc.code}") from None
    if len(data) > limit:
        raise ValueError("public metadata exceeds observation limit")
    return data
