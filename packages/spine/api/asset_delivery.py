"""The built files under /assets, compressed and with cache rules.

`StaticFiles` answers as before; this layer adds `Cache-Control` and, for scripts and styles, a gzip form.
Nothing outside /assets is touched: an API answer, `/n/`, `/r/` and `/ask` hold personal words or tokens, and
compressing those next to text a stranger chooses tells the stranger about them (BREACH). So this is not
Starlette's `GZipMiddleware`, which compresses every answer."""
import gzip
import re

from starlette.datastructures import Headers, MutableHeaders

#: A name the build made: eight characters of its hash, one of them a capital. A hand-made name
#: (`member.css`, `notice-guidance.css`) must not match: its words can be corrected under the same name, and a
#: browser would go on showing the old ones for a year. A hash with no capital (1 in 65) is only asked for again.
HASHED = re.compile(r"-(?=[a-z0-9_-]*[A-Z])[A-Za-z0-9_-]{8}\.[a-z0-9]+\Z")
#: One flat name, so that `/assets/./x.js` or `/assets//x.js` cannot fill the memory with copies of one file.
_PACKABLE = re.compile(r"/assets/[A-Za-z0-9_.-]+\.(?:js|css)")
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
        self._packed: dict[str, tuple[str, bytes]] = {}  # path: (the file's tag, its gzip form)

    async def __call__(self, scope, receive, send):
        path = scope.get("path", "") if scope["type"] == "http" else ""
        root = (scope.get("root_path") or "").rstrip("/")
        if root and path.startswith(f"{root}/"):
            path = path[len(root):]
        if not path.startswith("/assets/") or scope["method"] not in ("GET", "HEAD"):
            await self.app(scope, receive, send)
            return

        asked, packable = Headers(scope=scope), _PACKABLE.fullmatch(path)

        def rules(raw) -> MutableHeaders:
            headers = MutableHeaders(raw=list(raw))
            headers["cache-control"] = (
                "public, max-age=31536000, immutable" if HASHED.search(path) else "no-cache")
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

        # HEAD costs one look at the file and says which version it is; the file is read only when that
        # version has no gzip form yet. The tag in `If-None-Match` is ours, so it is compared here.
        tags = asked.get("if-none-match")
        skip = (b"if-none-match", b"if-modified-since") if tags else ()
        plain = {**scope, "headers": [(k, v) for k, v in scope["headers"] if k.lower() not in skip]}
        status, raw, _ = await self._answer({**plain, "method": "HEAD"}, receive)
        if status == 200 and self._tag(path) != Headers(raw=raw)["etag"]:
            status, raw, whole = await self._answer({**plain, "method": "GET"}, receive)
            file = Headers(raw=raw)
            if status == 200 and len(whole) != int(file["content-length"]):
                status = None  # this visitor left and cut the read short: half a file is never kept
            elif status == 200 and self._tag(path) != file["etag"]:  # nobody else was quicker
                self._packed[path] = (file["etag"], gzip.compress(whole, 6, mtime=0))
        if status not in (200, 304):
            await self.app(scope, receive, send)  # an error, answered as it always was
            return

        headers = rules(raw)
        headers["etag"] = tag = headers["etag"][:-1] + '-gzip"'
        kept = [t.strip().removeprefix("W/") for t in (tags or "").split(",")]
        if kept == ["*"] or tag in kept:
            status = 304
        body = b""
        if status == 304:
            for name in _NOT_ON_304:
                del headers[name]
        else:
            body = self._packed[path][1]
            del headers["accept-ranges"]
            headers["content-encoding"], headers["content-length"] = "gzip", str(len(body))
        await send({"type": "http.response.start", "status": status, "headers": headers.raw})
        if scope["method"] == "HEAD":
            body = b""
        # In pieces, as `FileResponse` does: a reader who takes nothing holds one piece, not the file.
        for at in range(0, len(body), _PIECE):
            await send({"type": "http.response.body", "body": body[at:at + _PIECE], "more_body": True})
        await send({"type": "http.response.body", "body": b""})

    def _tag(self, path):
        return self._packed[path][0] if path in self._packed else None

    async def _answer(self, scope, receive):
        start, body = {}, []

        async def keep(message):
            if message["type"] == "http.response.start":
                start.update(message)
            else:
                body.append(message.get("body", b""))

        await self.app(scope, receive, keep)
        return start.get("status"), start.get("headers", []), b"".join(body)
