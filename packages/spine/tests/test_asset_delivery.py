"""The built scripts and styles under /assets go out compressed; nothing else changes.

A first visit downloaded the whole script uncompressed. The ways the cure can fail, one test each: a header that
tells a browser to keep a file longer, or not to show the emergency page it holds; half a script sent as a whole one
while a copy is under way; a corrected file hidden behind the old form; a personal answer compressed (BREACH); a file
cut off by a leaving visitor and kept for everybody; memory that grows with the spelling of a path or with the number
of first visitors; a path whose cost grows faster than its length.

No database: the real app, with a fictional build mounted by its own `mount_console`."""
import asyncio
import contextlib
import gzip
import hashlib
import importlib
import itertools
import os
import pathlib
import tempfile
import threading
import time
import tracemalloc
import unittest
from unittest import mock

from starlette import responses

from packages.spine.api import asset_delivery

api = importlib.import_module("packages.spine.api.app")

JS, CSS, PLAIN = "index-C96DlTg7.js", "index-mJit2PYn.css", "member.css"
FILES = {
    JS: "".join(f"export const fictional{n} = 'lamp out';\n" for n in range(6000)),
    CSS: ".fictional { color: black }\n" * 400,
    PLAIN: "/* no build hash in this name */ .safety { color: black }\n" * 40,
    "large.js": "".join(hashlib.sha256(b"%d" % n).hexdigest() for n in range(6000)),  # 200 kB as gzip
}
SHELL = "<!doctype html><title>Fictional shell</title><div id=root></div>"
GZIP = {"Accept-Encoding": "gzip, deflate, br"}
BUILT = time.time() - 30 * 86400


class AssetDeliveryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="spine-asset-delivery-")
        self.addCleanup(tmp.cleanup)
        self.dist = pathlib.Path(tmp.name)
        (self.dist / "assets").mkdir()
        for name, text in FILES.items():
            (self.dist / "assets" / name).write_text(text, encoding="utf-8")
            self.date(self.dist / "assets" / name)
        (self.dist / "index.html").write_text(SHELL, encoding="utf-8")
        self.mount(self.dist)

    def date(self, file):
        """As in an image that was built a month ago."""
        os.utime(file, (BUILT, BUILT))

    def mount(self, dist):
        saved = list(api.app.router.routes)
        self.addCleanup(api.app.router.routes.__setitem__, slice(None), saved)
        api.app.router.routes[:] = [
            r for r in saved if getattr(r, "name", None) not in ("console-assets", "console_spa")]
        api.mount_console(api.app, dist)
        api.app.middleware_stack = None  # a new stack: nothing kept from another test
        self.addCleanup(setattr, api.app, "middleware_stack", None)

    def layer(self):
        api.app.middleware_stack = layer = api.app.middleware_stack or api.app.build_middleware_stack()
        while not isinstance(layer, asset_delivery.AssetDelivery):
            layer = layer.app
        return layer

    def wire(self, path, method="GET", headers=GZIP, to=api.app):
        """The answer as it goes on the wire: status, headers, body bytes (a test client would unpack them)."""
        return asyncio.run(self._wire(path, method, headers, to))

    async def _wire(self, path, method="GET", headers=GZIP, to=api.app, gone=False):
        self.sent = sent = []

        async def receive():
            if not gone:
                await asyncio.Event().wait()
            return {"type": "http.disconnect"}

        async def send(message):
            sent.append(message)

        await to({
            "type": "http", "asgi": {"version": "3.0", "spec_version": "2.3"}, "http_version": "1.1",
            "method": method, "scheme": "http", "path": path, "raw_path": path.encode(), "query_string": b"",
            "root_path": "", "client": ("127.0.0.1", 1), "server": ("example.edu", 80), "state": {}, "app": api.app,
            "headers": [(b"host", b"example.edu"),
                        *((k.lower().encode(), v.encode()) for k, v in headers.items())]}, receive, send)
        start = next((m for m in sent if m["type"] == "http.response.start"), {"status": None, "headers": []})
        return (start["status"], {k.decode().lower(): v.decode() for k, v in start["headers"]},
                b"".join(m.get("body", b"") for m in sent if m["type"] == "http.response.body"))

    def test_script_and_style_go_out_compressed_when_the_browser_can_read_it(self):
        for name in (JS, CSS, PLAIN):
            with self.subTest(name):
                raw = FILES[name].encode()
                status, headers, body = self.wire(f"/assets/{name}")
                self.assertEqual((status, headers.get("content-encoding")), (200, "gzip"))
                self.assertLess(len(body), len(raw) / 3)
                self.assertEqual(gzip.decompress(body), raw)
                self.assertEqual(int(headers["content-length"]), len(body))
                self.assertEqual(headers["vary"], "Accept-Encoding")
                _, plain, whole = self.wire(f"/assets/{name}", headers={})
                self.assertEqual((whole, plain["vary"]), (raw, "Accept-Encoding"))
                self.assertNotIn("content-encoding", plain)
                self.assertNotEqual(headers["etag"], plain["etag"])
                self.assertEqual(headers["content-type"], plain["content-type"])

    def test_a_browser_that_does_not_ask_for_gzip_gets_the_file_itself(self):
        for asked in ("identity", "br", "gzip;q=0", "deflate, gzip; Q=0.000", "gzip;q=x", "*", ""):
            with self.subTest(asked):
                _, headers, body = self.wire(f"/assets/{JS}", headers={"Accept-Encoding": asked})
                self.assertNotIn("content-encoding", headers)
                self.assertEqual(body, FILES[JS].encode())
        for asked in ("GZIP", "br;q=1.0, gzip;q=0.8", "x, gzip"):
            with self.subTest(asked):
                self.assertEqual(self.wire(f"/assets/{JS}", headers={"Accept-Encoding": asked})[1]
                                 .get("content-encoding"), "gzip")

    def test_a_part_of_a_file_is_a_part_of_the_file_itself(self):
        status, headers, body = self.wire(f"/assets/{JS}", headers={**GZIP, "Range": "bytes=10-29"})
        self.assertEqual((status, body), (206, FILES[JS].encode()[10:30]))
        self.assertNotIn("content-encoding", headers)
        # a download of the compressed form cannot be continued with bytes of the other form
        tag = self.wire(f"/assets/{JS}")[1]["etag"]
        status, _, body = self.wire(f"/assets/{JS}", headers={**GZIP, "Range": "bytes=10-29", "If-Range": tag})
        self.assertEqual((status, body), (200, FILES[JS].encode()))

    def test_each_form_has_its_own_tag_and_answers_304_only_to_it(self):
        packed, plain = (self.wire(f"/assets/{PLAIN}", headers=h)[1]["etag"] for h in (GZIP, {}))
        for headers, tag, want in ((GZIP, packed, 304), (GZIP, f'"x", W/{packed}', 304), (GZIP, "*", 304),
                                   ({}, plain, 304), (GZIP, plain, 200), ({}, packed, 200)):
            with self.subTest(headers=headers, tag=tag):
                status, got, body = self.wire(f"/assets/{PLAIN}", headers={
                    **headers, "If-None-Match": tag, "If-Modified-Since": "Fri, 01 Jan 2100 00:00:00 GMT"})
                self.assertEqual(status, want)
                self.assertEqual(got["etag"], packed if headers else plain)
                self.assertEqual(got["vary"], "Accept-Encoding")
                if want == 304:
                    self.assertEqual(body, b"")
                    self.assertNotIn("content-length", got)
        dated = self.wire(f"/assets/{PLAIN}", headers={
            **GZIP, "If-Modified-Since": "Fri, 01 Jan 2100 00:00:00 GMT"})
        self.assertEqual((dated[0], dated[1]["etag"], dated[2]), (304, packed, b""))

    def test_head_says_what_get_would_send(self):
        for headers in (GZIP, {}):
            with self.subTest(headers=headers):
                _, get, _ = self.wire(f"/assets/{JS}", headers=headers)
                status, head, body = self.wire(f"/assets/{JS}", method="HEAD", headers=headers)
                self.assertEqual((status, head, body), (200, get, b""))

    def test_nothing_else_differs_from_the_answer_without_this_layer(self):
        """No rule on keeping above all. `no-cache` on the page forbids a browser with no network to show the
        emergency numbers it holds, and a year on a script keeps half a script for a year: both have happened here."""
        inner, folder = self.layer().app, self.dist / "assets"
        (folder / "deep").mkdir()
        others = ("deep/x.js", "a b.css", "index-C96DlTg7.js.map", "logo-C96DlTg7.png")
        for name in others:
            (folder / name).write_text("fictional " * 200)
        paths = ("/", "/emergency-help", "/console", *(f"/assets/{name}" for name in (
            *FILES, *others, f"./{JS}", f"x/../{JS}", "../index.html", "", "none.js", "-" * 200 + ".js")))
        for path, method, more in itertools.product(paths, ("GET", "HEAD", "POST"), (
                {}, {"Accept-Encoding": ""}, {"Range": "bytes=0-3"}, {"Range": "bytes=99999999-"},
                {"If-None-Match": "*"}, {"If-Modified-Since": "Fri, 01 Jan 2100 00:00:00 GMT"})):
            headers = {**GZIP, **more}
            with self.subTest(path=path, method=method, headers=headers):
                (status, ours, body), (want, bare, plain) = (
                    self.wire(path, method, headers, to=app) for app in (api.app, inner))
                self.assertEqual(status, want)
                self.assertNotIn("cache-control", ours)
                free = {"vary"} if path in {f"/assets/{name}" for name in FILES} else set()
                if ours.get("content-encoding") or ours.get("etag", "").endswith('-gzip"'):
                    self.assertTrue(free, "a file that is not to be compressed")
                    free |= {"content-encoding", "content-length", "etag", "accept-ranges"}
                else:
                    self.assertEqual(body, plain)
                self.assertEqual(*({k: v for k, v in h.items() if k not in free} for h in (ours, bare)))

    # The moments of a copy into the folder of a running server that keeps the dates: `cp -p`, `tar -x`, `docker cp`.
    # Without this layer the answer names the length that was seen, so half a file breaks the connection; the gzip
    # form names its own length.
    def whole_and_dated(self):
        self.whole_not_yet_dated()
        self.date(self.dist / "assets" / JS)

    def whole_not_yet_dated(self):
        (self.dist / "assets" / JS).write_text(FILES[JS], encoding="utf-8")

    def half(self):
        (self.dist / "assets" / JS).write_text(FILES[JS][:70_000], encoding="utf-8")

    def gone(self):
        (self.dist / "assets" / JS).unlink(missing_ok=True)

    def nothing(self):
        pass

    @contextlib.contextmanager
    def at(self, look_to_open=nothing, open_to_read=nothing, read_to_made=nothing):
        """The file changes at these moments of one request, held by construction and not by the machine's speed."""
        real_open, real_fstat, real_pack, real_async = open, os.fstat, gzip.compress, responses.anyio.open_file
        opened = []

        def at_open(*args):
            look_to_open(self)
            return real_open(*args)

        def at_fstat(number):
            seen = real_fstat(number)
            if not opened:
                opened.append(number)
                open_to_read(self)
            return seen

        def at_pack(*args, **kwargs):
            read_to_made(self)
            return real_pack(*args, **kwargs)

        async def without_the_form(*args, **kwargs):
            look_to_open(self)
            file = await real_async(*args, **kwargs)
            open_to_read(self)
            return file

        with (mock.patch.object(asset_delivery, "open", at_open, create=True),
              mock.patch.object(asset_delivery.os, "fstat", at_fstat),
              mock.patch.object(asset_delivery.gzip, "compress", at_pack),
              mock.patch.object(responses.anyio, "open_file", without_the_form)):
            yield

    def test_a_file_that_changes_until_its_gzip_form_is_made_goes_out_as_it_always_did(self):
        case = type(self)
        for before, moment in ((case.half, {"read_to_made": case.whole_and_dated}),
                               (case.whole_and_dated, {"open_to_read": case.half})):
            with self.subTest(before=before.__name__, moment=moment):
                before(self)
                with self.at(**moment):
                    headers = self.wire(f"/assets/{JS}")[1]
                self.assertNotIn("content-encoding", headers)
                self.assertFalse(self.layer()._packed)

    def test_the_headers_of_an_answer_are_those_of_the_file_whose_bytes_it_holds(self):
        """`StaticFiles` saw the whole file, and another one stands there when it is opened."""
        case = type(self)
        self.whole_and_dated()
        with self.at(look_to_open=case.half):
            _, headers, body = self.wire(f"/assets/{JS}")
        self.assertEqual(gzip.decompress(body), FILES[JS][:70_000].encode())
        self.assertEqual((headers, body), self.wire(f"/assets/{JS}")[1:])

    def test_a_browser_that_met_a_copy_has_the_whole_script_after_it(self):
        """Every order of the moments of a copy in her first visit. Then the copy is done and she comes back: her
        browser asks with the tag it has, and a 304 says that what it holds is the file. Half a script under the
        build's date is wrong at once: for a tenth of that age a browser does not even ask."""
        case, whole, wrong, runs = type(self), FILES[JS].encode(), [], 0
        moments = (case.nothing, case.half, case.whole_not_yet_dated, case.gone, case.whole_and_dated)
        for before, *during in itertools.product(moments[1:], moments, moments, moments):
            before(self)
            self.layer()._packed.clear()
            with self.at(*during):
                first, tag, date = self.visit()
            self.whole_and_dated()
            second, _, built = self.visit(first, tag, date)
            runs += 1
            if second != whole or date == built and first != whole:
                wrong.append([moment.__name__ for moment in (before, *during)])
        self.assertEqual((runs, wrong), (500, []))

    def visit(self, kept=b"", tag=None, date=None):
        """What her browser holds afterwards, with its tag and its date."""
        asks = {**GZIP, "If-None-Match": tag} if tag else GZIP
        try:
            status, headers, body = self.wire(f"/assets/{JS}", headers=asks)
        except (OSError, RuntimeError):  # gone between two looks: the server's 500
            return b"", None, None
        if status == 304:
            return kept, tag, date
        if status != 200 or int(headers["content-length"]) != len(body):  # the connection breaks: she keeps nothing
            return b"", None, None
        body = gzip.decompress(body) if "content-encoding" in headers else body
        return body, headers["etag"], headers["last-modified"]

    def test_a_corrected_file_under_the_same_name_reaches_a_returning_browser(self):
        tag = self.wire(f"/assets/{PLAIN}")[1]["etag"]
        new = "/* corrected safety text */" * 50
        (self.dist / "assets" / PLAIN).write_text(new, encoding="utf-8")
        status, _, body = self.wire(f"/assets/{PLAIN}", headers={**GZIP, "If-None-Match": tag})
        self.assertEqual((status, gzip.decompress(body)), (200, new.encode()))

    def test_nothing_outside_the_assets_folder_is_compressed(self):
        for path in ("/", "/openapi.json", "/api/nope", "/healthz"):
            with self.subTest(path):
                self.assertNotIn("content-encoding", self.wire(path)[1])
        # the doors that hold a person's words or a link's token need a database: here one answer stands for all
        answer = [{"type": "http.response.start", "status": 200, "headers": [(b"etag", b'"a"')]},
                  {"type": "http.response.body", "body": b"fictional words " * 100}]

        async def door(scope, receive, send):
            for message in answer:
                await send(message)

        for path, root in (*((p, "") for p in ("/ask", "/n/index-C96DlTg7.js", "/r/member.css", "/api/assets/a.js",
                                               "/assetsX/a.js", "/Assets/a.js", "//assets/a.js")),
                           ("/assets/a.js", "/assets")):  # behind a prefix of that name it is another path
            with self.subTest(path, root=root):
                sent = []

                async def send(message):
                    sent.append(message)
                asyncio.run(asset_delivery.AssetDelivery(door)(
                    {"type": "http", "method": "GET", "path": path, "root_path": root,
                     "headers": [(b"accept-encoding", b"gzip")]},
                    None, send))
                self.assertEqual(sent, answer)

    def test_each_file_is_compressed_once_however_its_path_is_written(self):
        with mock.patch.object(asset_delivery.gzip, "compress", side_effect=gzip.compress) as compress:
            for _ in range(5):
                for path in (f"/assets/{JS}", f"/assets/./{JS}", f"/assets//{JS}", f"/assets/x/../{JS}"):
                    self.assertEqual(self.wire(path)[0], 200)

            async def together():
                return await asyncio.gather(*(self._wire(f"/assets/{CSS}") for _ in range(8)))
            self.assertEqual({r[2] for r in asyncio.run(together())}, {self.wire(f"/assets/{CSS}")[2]})
        self.assertEqual(compress.call_count, 2)

    def test_a_first_visitor_who_leaves_does_not_leave_half_a_file_for_the_next(self):
        asyncio.run(self._wire(f"/assets/{JS}", gone=True))
        status, _, body = self.wire(f"/assets/{JS}")
        self.assertEqual((status, gzip.decompress(body)), (200, FILES[JS].encode()))

    def test_a_file_that_cannot_be_read_for_its_gzip_form_is_answered_as_it_always_was(self):
        """It was there when `StaticFiles` looked, and gone a moment later (a deploy into a live folder)."""
        with mock.patch.object(asset_delivery, "open", create=True, side_effect=FileNotFoundError):
            for method, want in (("GET", FILES[JS].encode()), ("HEAD", b"")):
                status, headers, body = self.wire(f"/assets/{JS}", method)
                self.assertEqual((status, headers.get("content-encoding"), body), (200, None, want))
                self.assertEqual(int(headers["content-length"]), len(FILES[JS]))

    def test_a_file_replaced_with_the_same_size_and_time_is_new_in_both_forms(self):
        """`cp -p`, `rsync -t` and a build with fixed times keep the time; a corrected number keeps the size."""
        file = self.dist / "assets" / PLAIN
        before = file.stat()
        self.wire(f"/assets/{PLAIN}")
        new = FILES[PLAIN].replace("black", "white").encode()
        file.write_bytes(new)
        os.utime(file, ns=(before.st_atime_ns, before.st_mtime_ns))
        self.assertEqual(self.wire(f"/assets/{PLAIN}", headers={})[2], new)
        self.assertEqual(gzip.decompress(self.wire(f"/assets/{PLAIN}")[2]), new)

    def test_the_memory_holds_one_form_for_each_file(self):
        folder = self.dist / "assets"
        for n in range(4):  # replaced under the same name, as a new file each time
            (folder / "new").write_text(f".fictional {{ order: {n} }}")
            os.replace(folder / "new", folder / PLAIN)
            self.assertIn(b"order: %d" % n, gzip.decompress(self.wire(f"/assets/{PLAIN}")[2]))
        if (folder / PLAIN.upper()).exists():  # a file system that folds case: every spelling is this file
            for n in range(1, 16):
                name = "".join(c.upper() if n >> i & 1 else c for i, c in enumerate(PLAIN[:4])) + PLAIN[4:]
                self.assertEqual(self.wire(f"/assets/{name}")[1].get("content-encoding"), "gzip")
        self.assertEqual(len(self.layer()._packed), 1)

    def test_many_first_visitors_at_once_hold_the_file_in_memory_once(self):
        """After a start everybody is a first visitor. Forty who each read the whole file held it forty times."""
        whole, threads = len(FILES["large.js"]), set()

        def pack(*args, **kwargs):
            threads.add(threading.get_ident())
            return gzip_compress(*args, **kwargs)

        async def together():
            await self._wire(f"/assets/{CSS}")  # imports and the stack are not counted
            tracemalloc.start()
            try:
                before = tracemalloc.get_traced_memory()[0]
                answers = await asyncio.gather(
                    *(self._wire("/assets/large.js", "HEAD") for _ in range(40)))
                return {a[0] for a in answers}, tracemalloc.get_traced_memory()[1] - before
            finally:
                tracemalloc.stop()

        gzip_compress = gzip.compress
        with mock.patch.object(asset_delivery.gzip, "compress", side_effect=pack):
            status, peak = asyncio.run(together())
        self.assertEqual(status, {200})
        self.assertLess(peak, 6 * whole, "bytes held at the worst moment, for a file of %d" % whole)
        self.assertNotIn(threading.get_ident(), threads, "compressed on the event loop, while everybody waits")

    def test_a_strangers_long_path_costs_what_its_length_costs(self):
        """`/assets/-----…-----/../<file>` is that file. A pattern that starts again at every `-` and reads the
        rest each time costs the square of the length, on the one event loop: 15,000 dashes took 0.7 s.
        CPU of this process and not the clock, the least of three: four times the length may not cost eight."""
        def cpu(text, count):
            path, best = "/assets/" + text * (count // len(text)) + "/../" + JS, float("inf")
            for _ in range(3):
                began = time.process_time()
                self.assertEqual(self.wire(path)[0], 200)
                best = min(best, time.process_time() - began)
            return best

        for text in ("-", "-aaaaaaa", "-aaaaaaA.", "a.", ".js"):
            with self.subTest(text=text):
                self.assertLess(cpu(text, 16_000), 8 * cpu(text, 4_000) + 0.02)

    def test_a_reader_who_takes_nothing_holds_a_piece_and_not_the_file(self):
        _, _, body = self.wire("/assets/large.js")
        self.assertGreater(len(body), 180_000)
        self.assertEqual(gzip.decompress(body), FILES["large.js"].encode())
        self.assertLessEqual(max(len(m.get("body", b"")) for m in self.sent), 64 * 1024)

    def test_a_missing_build_changes_nothing(self):
        with tempfile.TemporaryDirectory(prefix="spine-no-build-") as empty:
            self.mount(pathlib.Path(empty))
            os.mkdir(pathlib.Path(empty) / "assets")
            self.assertEqual(self.wire(f"/assets/{JS}")[0], 404)
            self.assertEqual(self.wire("/healthz")[0], 200)


if __name__ == "__main__":
    unittest.main()
