"""The built scripts and styles under /assets, as gzip for a browser that asks for it.

The web build writes `<name>.gz` beside each of them (`web/vite.config.ts`), and this layer only says which of the
two files `StaticFiles` sends. It reads, compresses and keeps nothing itself, and no visitor waits here for another.
A gzip form that is missing, has another date than its file or cannot be read costs nobody the file: it goes out as
before.
It names no rule on how long a browser may keep anything: that stays as it was.
Nothing outside /assets is touched: an API answer, `/n/`, `/r/` and `/ask` hold personal words or tokens, and
compressing those next to text a stranger chooses tells the stranger about them (BREACH). So this is not
Starlette's `GZipMiddleware`, which compresses every answer."""
import re

from starlette.datastructures import Headers, MutableHeaders

#: One flat, short name with the build's hash in it: the build gives another content another name, so its form is never an
#: old one. Every other request, another spelling of the same path included, goes past this layer.
_BUILT = re.compile(r"/assets/[A-Za-z0-9_.-]{1,100}-[A-Za-z0-9_-]{8}\.(?:js|css)")


def _accepts_gzip(headers: Headers) -> bool:
    for item in ",".join(headers.getlist("accept-encoding")).split(","):
        coding, _, weight = item.replace(" ", "").lower().partition(";q=")
        if coding == "gzip":
            try:
                return float(weight or 1) > 0
            except ValueError:
                return False
    return False


class AssetDelivery:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if (scope["type"] != "http" or scope["method"] not in ("GET", "HEAD") or scope.get("root_path")
                or not _BUILT.fullmatch(scope.get("path", ""))):
            await self.app(scope, receive, send)
            return

        async def as_before(message):  # and a cache on the way is told that there are two forms
            if message["type"] == "http.response.start" and message["status"] in (200, 206, 304):
                message = {**message, "headers": [*message["headers"], (b"vary", b"Accept-Encoding")]}
            await send(message)

        asked = Headers(scope=scope)
        if "range" not in asked and _accepts_gzip(asked):  # a part of a file is always a part of the file itself
            form = {**scope, "path": scope["path"] + ".gz"}
            # The build gives a form its file's date when the form is whole. Another date: the file was changed by
            # hand, or a copy into the folder is under way.
            date = await self._date(scope, receive)
            if date and date == await self._date(form, receive) and await self._sent(form, receive, send):
                return
        await self.app(scope, receive, as_before)

    async def _date(self, scope, receive):
        """`Last-Modified` as `StaticFiles` names it, without opening the file. None: it would not send this one."""
        date = None

        async def keep(message):
            nonlocal date
            if message["type"] == "http.response.start" and message["status"] == 200:
                date = Headers(raw=message["headers"]).get("last-modified")

        try:
            await self.app({**scope, "method": "HEAD", "headers": []}, receive, keep)
        except Exception:  # noqa: BLE001 — whatever it is, the file is asked for next, as without this layer
            return None
        return date

    async def _sent(self, form, receive, send) -> bool:
        """`StaticFiles` answers with the gzip form: its own tag, length and 304. The headers wait for the first bytes,
        so a form that cannot be opened or read costs nobody the file: False, and nothing has gone out."""
        start, out = None, False

        async def as_gzip(message):
            nonlocal start, out
            if message["type"] == "http.response.start":
                if message["status"] in (200, 304):  # not when it has gone since the look
                    headers = MutableHeaders(raw=[*message["headers"], (b"vary", b"Accept-Encoding")])
                    if message["status"] == 200:
                        headers["content-encoding"] = "gzip"
                        del headers["accept-ranges"]
                    start = {**message, "headers": headers.raw}
            elif start:
                if not out:
                    out = True
                    await send(start)
                await send(message)

        try:
            await self.app(form, receive, as_gzip)
        except Exception:  # noqa: BLE001 — before the first byte the file goes out instead
            if out:
                raise
        return out
