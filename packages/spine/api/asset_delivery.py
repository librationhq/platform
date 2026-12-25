"""The built files under /assets, compressed and with cache rules.

`StaticFiles` answers as before; this layer adds `Cache-Control` and, for scripts and styles, a gzip form.
Nothing outside /assets is touched: an API answer, `/n/`, `/r/` and `/ask` hold personal words or tokens, and
compressing those next to text a stranger chooses tells the stranger about them (BREACH). So this is not
Starlette's `GZipMiddleware`, which compresses every answer."""
import gzip
import os
import re

import anyio
from starlette.datastructures import Headers, MutableHeaders

#: One flat, short name. Any other spelling of a path (`/assets/./x.js`, `/assets/-----/../x.js`) is served as the
#: file it is and asked for again each time: it fills no memory, and no other pattern reads what a stranger wrote.
_FLAT = re.compile(r"/assets/[A-Za-z0-9_.-]{1,100}+")
#: A name the build made: eight characters of its hash, one of them a capital. A hand-made name
#: (`member.css`, `notice-guidance.css`) must not match: its words can be corrected under the same name, and a
#: browser would go on showing the old ones for a year. A hash with no capital (1 in 65) is only asked for again.
#: Each part has a fixed length or cannot give back what it took, so the cost is that of the name's length.
HASHED = re.compile(r"-(?=[a-z0-9_-]{0,7}+[A-Z])[A-Za-z0-9_-]{8}\.[a-z0-9]++\Z")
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


class AssetDelivery:
    def __init__(self, app):
        self.app = app
        self._packed: dict[str, tuple[tuple, bytes]] = {}  # file: (its version, its gzip form)
        self._one = anyio.CapacityLimiter(1)

    async def __call__(self, scope, receive, send):
        path = scope.get("path", "") if scope["type"] == "http" else ""
        root = (scope.get("root_path") or "").rstrip("/")
        if root and path.startswith(f"{root}/"):
            path = path[len(root):]
        if not path.startswith("/assets/") or scope["method"] not in ("GET", "HEAD"):
            await self.app(scope, receive, send)
            return

        asked, flat = Headers(scope=scope), _FLAT.fullmatch(path)
        packable = flat and path.endswith((".js", ".css"))

        def rules(raw) -> MutableHeaders:
            headers = MutableHeaders(raw=list(raw))
            headers["cache-control"] = (
                "public, max-age=31536000, immutable" if flat and HASHED.search(path) else "no-cache")
            if packable:
                headers["vary"] = "Accept-Encoding"
            return headers

        async def with_rules(message):
            if message["type"] == "http.response.start" and message["status"] in (200, 206, 304):
                message = {**message, "headers": rules(message["headers"]).raw}
            await send(message)

        # A part of a file is always a part of the file itself.
        if not packable or "range" in asked or not _accepts_gzip(asked):
            await self.app(scope, receive, with_rules)
            return

        # The tag in `If-None-Match` is ours, so it is compared here and not by `StaticFiles`.
        tags = asked.get("if-none-match")
        skip = (b"if-none-match", b"if-modified-since") if tags else ()
        status, raw, file = await self._found(
            {**scope, "headers": [(k, v) for k, v in scope["headers"] if k.lower() not in skip]}, receive)
        headers = rules(raw)
        tag = headers.get("etag", "")[:-1] + '-gzip"'
        held = [t.strip().removeprefix("W/") for t in (tags or "").split(",")]
        if status == 200 and (held == ["*"] or tag in held):
            status = 304
        body = b""
        if status == 200 and file:  # one visitor makes the form, in a thread; the others wait and hold nothing
            body = await anyio.to_thread.run_sync(self._form, file, limiter=self._one)
        if status != 304 and not body:  # an error, or a file that has just gone: answered as it always was
            await self.app(scope, receive, with_rules)
            return

        headers["etag"] = tag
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

    def _form(self, file: str) -> bytes:
        """The file's gzip form, made once for each version of it. `_one` lets one thread in at a time."""
        try:
            with open(file, "rb") as opened:
                seen = os.fstat(opened.fileno())
                # Not the tag's time and size alone: a copy can keep both, and never the time of the change.
                version = (seen.st_size, seen.st_mtime_ns, seen.st_ctime_ns)
                name = file.lower()  # where a file system folds case, every spelling is this one file
                if self._packed.get(name, (None,))[0] != version:
                    self._packed[name] = version, gzip.compress(opened.read(), 6, mtime=0)
                return self._packed[name][1]
        except OSError:
            return b""
