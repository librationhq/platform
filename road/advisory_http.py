"""Anonymous, bounded reads of the dependency watch's public sources."""
from urllib.parse import urlsplit
from urllib.request import ProxyHandler, build_opener
import os


def public_routing():
    routes = {}
    for name in ("http_proxy", "https_proxy", "all_proxy", "no_proxy"):
        for key in (name, name.upper()):
            if key not in os.environ:
                continue
            value = os.environ[key]
            if name != "no_proxy":
                route = urlsplit(value)
                if (route.scheme not in ("http", "https") or not route.hostname or route.username is not None
                        or route.password is not None or route.query or route.fragment or route.path not in ("", "/")):
                    continue
            routes[key] = value
    return routes


def read_public(request, limit):
    routes = {key.lower(): value for key, value in public_routing().items()}
    proxies = {scheme: routes.get(scheme + "_proxy", routes.get("all_proxy")) for scheme in ("http", "https")}
    opener = build_opener(ProxyHandler({key: value for key, value in proxies.items() if value}))
    with opener.open(request, timeout=8) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError("public metadata exceeds observation limit")
    return data
