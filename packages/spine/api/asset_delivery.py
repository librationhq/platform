"""The built scripts and styles under /assets, as gzip for a browser that asks for it.

`StaticFiles` answers as before, and this layer puts the gzip form in the place of the file. It names no rule on how
long a browser may keep anything: that stays as it was.
Nothing outside /assets is touched: an API answer, `/n/`, `/r/` and `/ask` hold personal words or tokens, and
compressing those next to text a stranger chooses tells the stranger about them (BREACH). So this is not
Starlette's `GZipMiddleware`, which compresses every answer."""
import gzip
import os
import re

import anyio
from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import FileResponse

#: One flat, short name. Every other request, another spelling of the same path included, goes past this layer:
#: it fills no memory, and what a stranger can write costs what it cost before.
_FLAT = re.compile(r"/assets/[A-Za-z0-9_.-]{1,100}\.(?:js|css)")
_NOT_ON_304 = ("accept-ranges", "content-length", "content-type", "last-modified")
_PIECE = 64 * 1024


def _accepts_gzip(headers: Headers) -> bool:
    for item in ",".join(headers.getlist("accept-encoding")).split(","):
        coding, _, weight = item.replace(" ", "").lower().partition(";q=")
        if coding == "gzip":
            try:
                return float(weight or 1) > 0
            except ValueError:
                return False
    return False


def _version(seen: os.stat_result) -> tuple:
    """Not the tag's date and size alone: a copy can put both back (`cp -p`, `tar -x`), never the time of change."""
    return seen.st_ino, seen.st_size, seen.st_mtime_ns, seen.st_ctime_ns


class AssetDelivery:
    def __init__(self, app):
        self.app = app
        self._packed: dict[str, tuple[tuple, bytes]] = {}  # file: (its version, its gzip form)
        self._one = anyio.CapacityLimiter(1)

    async def __call__(self, scope, receive, send):
        if (scope["type"] != "http" or scope["method"] not in ("GET", "HEAD") or scope.get("root_path")
                or not _FLAT.fullmatch(scope.get("path", ""))):
            await self.app(scope, receive, send)
            return

        async def as_before(message):  # and a cache on the way is told that there are two forms
            if message["type"] == "http.response.start" and message["status"] in (200, 206, 304):
                message = {**message, "headers": [*message["headers"], (b"vary", b"Accept-Encoding")]}
            await send(message)

        asked = Headers(scope=scope)
        if "range" in asked or not _accepts_gzip(asked):  # a part of a file is always a part of the file itself
            await self.app(scope, receive, as_before)
            return

        # The tag in `If-None-Match` is ours, so it is compared here and not by `StaticFiles`.
        tags = asked.get("if-none-match")
        skip = (b"if-none-match", b"if-modified-since") if tags else ()
        status, raw, file = await self._found(
            {**scope, "headers": [(k, v) for k, v in scope["headers"] if k.lower() not in skip]}, receive)
        headers = MutableHeaders(raw=raw)
        seen = headers.get("etag", "")
        tag = seen[:-1] + '-gzip"'
        held = [t.strip().removeprefix("W/") for t in (tags or "").split(",")]
        if status == 200 and (held == ["*"] or tag in held):
            status = 304
        body = b""
        if status == 200 and file:  # one visitor makes the form, in a thread; the others wait and hold nothing
            body = await anyio.to_thread.run_sync(self._form, file, seen, limiter=self._one)
        if status != 304 and not body:  # an error, or a file that is being written or has just gone
            await self.app(scope, receive, as_before)
            return

        headers["etag"], headers["vary"] = tag, "Accept-Encoding"
        if status == 304:
            for name in _NOT_ON_304:
                del headers[name]
        else:
            del headers["accept-ranges"]
            headers["content-encoding"], headers["content-length"] = "gzip", str(len(body))
        await send({"type": "http.response.start", "status": status, "headers": headers.raw})
        if scope["method"] == "HEAD":
            body = b""
        # In pieces, as `FileResponse` does: a reader who takes nothing holds one piece, not the file.
        for at in range(0, len(body), _PIECE):
            await send({"type": "http.response.body", "body": body[at:at + _PIECE], "more_body": True})
        await send({"type": "http.response.body", "body": b""})

    async def _found(self, scope, receive):
        """What `StaticFiles` answers, with the file's place on the disk instead of its bytes (ASGI `pathsend`)."""
        start, file = {}, None

        async def keep(message):
            nonlocal file
            if message["type"] == "http.response.start":
                start.update(message)
            file = message.get("path", file)

        extensions = {**(scope.get("extensions") or {}), "http.response.pathsend": {}}
        await self.app({**scope, "method": "GET", "extensions": extensions}, receive, keep)
        return start.get("status"), start.get("headers", []), file

    def _form(self, file: str, tag: str) -> bytes:
        """The gzip form of the file that `StaticFiles` saw, made once for each version of it. Nothing when the file
        is another one by now, or changes until the form is made: the form names its own length, so a browser could
        not tell half a script from the whole. `_one` lets one thread in at a time."""
        try:
            with open(file, "rb") as opened:
                seen = os.fstat(opened.fileno())
                if FileResponse(file, stat_result=seen).headers["etag"] != tag:
                    return b""
                name = file.lower()  # where a file system folds case, every spelling is this one file
                version, form = self._packed.get(name, (None, b""))
                if version != _version(seen):
                    form = gzip.compress(opened.read(), 6, mtime=0)
                    if _version(os.fstat(opened.fileno())) != _version(seen):
                        return b""
                    self._packed[name] = _version(seen), form
                return form
        except OSError:
            return b""
