"""The built scripts and styles under /assets, as gzip for a browser that asks for it.

The web build writes `<name>.gz` beside each of them (`web/vite.config.ts`), and this layer only says which of the
two files `StaticFiles` sends. It reads, compresses and keeps nothing itself, and no visitor waits here for another.
A gzip form that is missing, is not smaller than its file, has another date or cannot be read costs nobody the file: it
goes out as before.
It names no rule on how long a browser may keep anything: that stays as it was.
Nothing outside /assets is touched: an API answer, `/n/`, `/r/` and `/ask` hold personal words or tokens, and
compressing those next to text a stranger chooses tells the stranger about them (BREACH). So this is not
Starlette's `GZipMiddleware`, which compresses every answer."""
import re

from starlette.datastructures import Headers, MutableHeaders

#: One flat, short name with the build's hash in it: the build gives another content another name, so its form is never an
#: old one. Every other request, another spelling of the same path included, goes past this layer.
_BUILT = re.compile(r"/assets/[A-Za-z0-9_.-]{1,100}-[A-Za-z0-9_-]{8}\.(?:js|css)")

#: An item that says yes to gzip: without a weight, or with one above 0 (RFC 9110, 12.4.2 and 12.5.3).
_YES = re.compile(r"(?:x-)?gzip(?:[ \t]*;[ \t]*q=(?:1(?:\.0{0,3})?|0\.(?=[0-9]*[1-9])[0-9]{1,3}))?")


def _accepts_gzip(headers: Headers) -> bool:
    """`gzip` is named, and every item with that word in it, in every header of that name, is a plain yes. In doubt the
    file itself goes out, which is always right. So it does for `*` alone and for `x-gzip`, the old name, alone."""
    items = ",".join(headers.getlist("accept-encoding")).lower().split(",")
    about = [item.strip(" \t") for item in items if "gzip" in item]
    return any(item.startswith("gzip") for item in about) and all(map(_YES.fullmatch, about))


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
            # hand, or a copy into the folder is under way. And `StaticFiles` makes a tag of date and size, so only a
            # smaller form is sure to have a tag of its own (RFC 9110, 8.8.3.3). No gzip is shorter than 20 bytes.
            file = await self._look(scope, receive)
            gz = file and await self._look(form, receive)
            if gz and gz[0] == file[0] and 20 <= gz[1] < file[1] and await self._sent(form, gz[2], receive, send):
                return
        elif not asked.get("if-range", '"').startswith('"'):
            # Both forms have one date: it does not say of which she holds a part (13.1.5). She gets the whole file.
            scope = {**scope, "headers": [h for h in scope["headers"] if h[0] != b"range"]}
        await self.app(scope, receive, as_before)

    async def _look(self, scope, receive):
        """Date, size and tag as `StaticFiles` has them, without opening the file. None: it would not send this one."""
        look = None

        async def keep(message):
            nonlocal look
            if message["type"] == "http.response.start" and message["status"] == 200:
                headers = Headers(raw=message["headers"])
                look = headers["last-modified"], int(headers["content-length"]), headers["etag"]

        try:
            await self.app({**scope, "method": "HEAD", "headers": []}, receive, keep)
        except Exception:  # noqa: BLE001 — whatever it is, the file is asked for next, as without this layer
            return None
        return look

    async def _sent(self, form, tag, receive, send) -> bool:
        """`StaticFiles` answers with the gzip form: its own tag, length and 304. The headers wait for the first bytes,
        so a form that cannot be opened or read costs nobody the file: False, and nothing has gone out."""
        start, out = None, False

        async def as_gzip(message):
            nonlocal start, out
            if message["type"] == "http.response.start":
                headers = MutableHeaders(raw=[*message["headers"], (b"vary", b"Accept-Encoding")])
                if message["status"] in (200, 304) and headers.get("etag") == tag:  # still the one we looked at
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
