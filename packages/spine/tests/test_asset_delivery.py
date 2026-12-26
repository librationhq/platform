"""The built files under /assets go out compressed and with cache rules; nothing else does.

A first visit downloaded the whole script uncompressed, and a browser that held a built file asked for it again
though it can never change. The ways the cure can fail, one test each: a returning member's browser forbidden to
show the emergency numbers it holds, a corrected file or half a file frozen in a browser for a year, an error
kept, a personal answer compressed (BREACH), a file cut off by a leaving visitor and kept for everybody, memory
that grows with the spelling of a path or with the number of first visitors, a path whose cost grows faster than
its length.

No database: the real app, with a fictional build mounted by its own `mount_console`."""
import asyncio
import gzip
import hashlib
import importlib
import os
import pathlib
import tempfile
import threading
import time
import tracemalloc
import unittest
from email.utils import parsedate_to_datetime
from unittest import mock

from packages.spine.api import asset_delivery

api = importlib.import_module("packages.spine.api.app")

REPO = pathlib.Path(__file__).resolve().parents[3]
JS, CSS, PLAIN = "index-C96DlTg7.js", "index-mJit2PYn.css", "member.css"
FILES = {
    JS: "".join(f"export const fictional{n} = 'lamp out';\n" for n in range(6000)),
    CSS: ".fictional { color: black }\n" * 400,
    PLAIN: "/* no build hash in this name */ .safety { color: black }\n" * 40,
    "notice-guidance.css": ".a{}", "notice-20261225.css": ".a{}",
    "logo-C96DlTg7.png": "fictional picture",
    "chunk-c96dltg7.js": "// a build names 1 in 65 like this, with no capital",
    "large.js": "".join(hashlib.sha256(b"%d" % n).hexdigest() for n in range(6000)),  # 200 kB as gzip
}
SHELL = "<!doctype html><title>Fictional shell</title><div id=root></div>"
YEAR = "public, max-age=31536000, immutable"
GZIP = {"Accept-Encoding": "gzip, deflate, br"}
MONTH = 30 * 86400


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

    def date(self, file, age=MONTH):
        """As in an image that was built that long ago."""
        os.utime(file, (time.time() - age,) * 2)

    def mount(self, dist):
        saved = list(api.app.router.routes)
        self.addCleanup(api.app.router.routes.__setitem__, slice(None), saved)
        api.app.router.routes[:] = [
            r for r in saved if getattr(r, "name", None) not in ("console-assets", "console_spa")]
        api.mount_console(api.app, dist)
        api.app.middleware_stack = None  # a new stack: nothing kept from another test
        self.addCleanup(setattr, api.app, "middleware_stack", None)

    def wire(self, path, method="GET", headers=GZIP, **scope):
        """The answer as it goes on the wire: status, headers, body bytes (a test client would unpack them)."""
        return asyncio.run(self._wire(path, method, headers, scope))

    async def _wire(self, path, method, headers, extra, gone=False):
        self.sent = sent = []

        async def receive():
            if not gone:
                await asyncio.Event().wait()
            return {"type": "http.disconnect"}

        async def send(message):
            sent.append(message)

        await api.app({
            "type": "http", "asgi": {"version": "3.0", "spec_version": "2.3"}, "http_version": "1.1",
            "method": method, "scheme": "http", "path": path, "raw_path": path.encode(), "query_string": b"",
            "root_path": "", "client": ("127.0.0.1", 1), "server": ("example.edu", 80), "state": {},
            "headers": [(b"host", b"example.edu"),
                        *((k.lower().encode(), v.encode()) for k, v in headers.items())],
            **extra}, receive, send)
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
                self.assertEqual((got.get("cache-control"), got["vary"]), (None, "Accept-Encoding"))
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

    def test_only_a_name_with_a_build_hash_is_kept_for_a_year(self):
        """Every other name has no rule, as before. `no-cache` would be one: it forbids a browser with no network
        to use the file it holds, and the page it holds then stands without it."""
        for headers in (GZIP, {}, {"Range": "bytes=0-1"}):
            for name in FILES:
                with self.subTest(name=name, headers=headers):
                    got = self.wire(f"/assets/{name}", headers=headers)[1].get("cache-control")
                    self.assertEqual(got, YEAR if "C96DlTg7" in name or "mJit2PYn" in name else None)

    def test_a_file_that_may_still_be_being_written_is_not_kept_for_a_year(self):
        """A build or a copy into the folder of a running server: half a script would stay half for a year."""
        file, whole = self.dist / "assets" / JS, FILES[JS].encode()
        for headers in (GZIP, {}):
            with self.subTest(headers=headers):
                file.write_bytes(whole[:70_000])
                self.assertNotIn("cache-control", self.wire(f"/assets/{JS}", headers=headers)[1])
                file.write_bytes(whole)
                self.assertNotIn("cache-control", self.wire(f"/assets/{JS}", headers=headers)[1])
                self.date(file, 2 * 3600)
                self.assertEqual(self.wire(f"/assets/{JS}", headers=headers)[1]["cache-control"], YEAR)

    def test_a_file_that_is_written_again_between_the_look_and_the_read_is_not_kept_for_a_year(self):
        """`StaticFiles` saw the old, whole file. What is sent is what the thread read a moment later."""
        file, whole = self.dist / "assets" / JS, FILES[JS].encode()

        def at_open(*args):
            file.write_bytes(whole[:70_000])
            return open(*args)

        def at_compress(data, *args, **kwargs):
            file.write_bytes(whole[:70_000])
            return gzip_compress(data, *args, **kwargs)

        gzip_compress = gzip.compress
        for patch in (mock.patch.object(asset_delivery, "open", at_open, create=True),
                      mock.patch.object(asset_delivery.gzip, "compress", at_compress)):
            with self.subTest(patch.attribute), patch:
                file.write_bytes(whole)
                self.date(file)
                status, headers, _ = self.wire(f"/assets/{JS}")
                self.assertEqual((status, headers.get("cache-control")), (200, None))
                # nor by the browser's own guess, a tenth of the age the answer names
                age = time.time() - parsedate_to_datetime(headers["last-modified"]).timestamp()
                self.assertLess(age, 3600)

    def test_no_hand_named_file_of_this_repository_looks_like_a_build_hash(self):
        """`web/public/assets` is copied into the same folder with its names unchanged."""
        public = REPO / "web" / "public" / "assets"
        self.assertEqual([p.name for p in public.rglob("*") if asset_delivery.HASHED.search(p.name)], [],
                         "a browser would keep this file for a year, a correction included: rename it")

    def test_a_corrected_file_under_the_same_name_reaches_a_returning_browser(self):
        tag = self.wire(f"/assets/{PLAIN}")[1]["etag"]
        new = "/* corrected safety text */" * 50
        (self.dist / "assets" / PLAIN).write_text(new, encoding="utf-8")
        status, _, body = self.wire(f"/assets/{PLAIN}", headers={**GZIP, "If-None-Match": tag})
        self.assertEqual((status, gzip.decompress(body)), (200, new.encode()))

    def test_an_error_is_never_marked_to_be_kept(self):
        for method, path, headers, want in (
                ("GET", "/assets/index-AAAAAAAA.js", {}, 404), ("GET", "/assets/", {}, 404),
                ("GET", "/assets/../index.html", {}, 404), ("POST", f"/assets/{JS}", {}, 405),
                ("GET", f"/assets/{JS}", {"Range": "bytes=99999999-"}, 416)):
            with self.subTest(method=method, path=path):
                status, got, body = self.wire(path, method, {**GZIP, **headers})
                self.assertEqual(status, want)
                self.assertNotIn("immutable", got.get("cache-control", ""))
                self.assertNotIn("content-encoding", got)
                if want == 404:
                    self.assertEqual(body, b'{"detail":"Not Found"}')

    def test_no_rule_on_the_page_forbids_showing_it_when_nothing_answers(self):
        """The page holds 911 and Campus Safety and needs no script. With no rule a browser that has opened it shows
        it for a tenth of its age without asking: also with no network, with the server gone, or with one that takes
        the connection and says nothing. `no-cache` forbids that (RFC 9111, 4.2.4): no page, no number to call."""
        for path in ("/", "/emergency-help", "/console"):
            with self.subTest(path):
                status, headers, body = self.wire(path)
                self.assertEqual((status, headers.get("cache-control"), body), (200, None, SHELL.encode()))
                self.assertIn("last-modified", headers)  # the age that the browser goes by

    def test_nothing_outside_the_assets_folder_is_compressed(self):
        for path in ("/", "/openapi.json", "/api/nope", "/healthz"):
            with self.subTest(path):
                headers = self.wire(path)[1]
                self.assertNotIn("content-encoding", headers)
                self.assertNotIn("immutable", headers.get("cache-control", ""))
        # the doors that hold a person's words or a link's token need a database: here one answer stands for all
        answer = [{"type": "http.response.start", "status": 200, "headers": [(b"etag", b'"a"')]},
                  {"type": "http.response.body", "body": b"fictional words " * 100}]

        async def door(scope, receive, send):
            for message in answer:
                await send(message)

        for path in ("/ask", "/n/index-C96DlTg7.js", "/r/member.css", "/api/assets/a.js", "/assetsX/a.js",
                     "/Assets/a.js", "//assets/a.js"):
            with self.subTest(path):
                sent = []

                async def send(message):
                    sent.append(message)
                asyncio.run(asset_delivery.AssetDelivery(door)(
                    {"type": "http", "method": "GET", "path": path, "headers": [(b"accept-encoding", b"gzip")]},
                    None, send))
                self.assertEqual(sent, answer)
        # behind a path prefix the folder is found below the prefix, and a prefix named like it changes nothing
        _, headers, _ = self.wire(f"/campus/assets/{JS}", root_path="/campus")
        self.assertEqual(headers.get("content-encoding"), "gzip")
        _, headers, _ = self.wire("/assets/openapi.json", root_path="/assets")
        self.assertEqual((headers["content-type"], headers.get("cache-control")), ("application/json", None))

    def test_each_file_is_compressed_once_however_its_path_is_written(self):
        with mock.patch.object(asset_delivery.gzip, "compress", side_effect=gzip.compress) as compress:
            for _ in range(5):
                for path in (f"/assets/{JS}", f"/assets/./{JS}", f"/assets//{JS}", f"/assets/x/../{JS}"):
                    self.assertEqual(self.wire(path)[0], 200)

            async def together():
                return await asyncio.gather(*(self._wire(f"/assets/{CSS}", "GET", GZIP, {}) for _ in range(8)))
            self.assertEqual({r[2] for r in asyncio.run(together())}, {self.wire(f"/assets/{CSS}")[2]})
        self.assertEqual(compress.call_count, 2)

    def test_a_first_visitor_who_leaves_does_not_leave_half_a_file_for_the_next(self):
        asyncio.run(self._wire(f"/assets/{JS}", "GET", GZIP, {}, gone=True))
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
        layer = api.app.middleware_stack
        while not isinstance(layer, asset_delivery.AssetDelivery):
            layer = layer.app
        self.assertEqual(len(layer._packed), 1)

    def test_many_first_visitors_at_once_hold_the_file_in_memory_once(self):
        """After a start everybody is a first visitor. Forty who each read the whole file held it forty times."""
        whole, threads = len(FILES["large.js"]), set()

        def pack(*args, **kwargs):
            threads.add(threading.get_ident())
            return gzip_compress(*args, **kwargs)

        async def together():
            await self._wire(f"/assets/{CSS}", "GET", GZIP, {})  # imports and the stack are not counted
            tracemalloc.start()
            try:
                before = tracemalloc.get_traced_memory()[0]
                answers = await asyncio.gather(
                    *(self._wire("/assets/large.js", "HEAD", GZIP, {}) for _ in range(40)))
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
        def cpu(text, count, headers):
            path, best = "/assets/" + text * (count // len(text)) + "/../" + JS, float("inf")
            for _ in range(3):
                began = time.process_time()
                status, got, _ = self.wire(path, headers=headers)
                best = min(best, time.process_time() - began)
            return status, got.get("cache-control"), best

        for text in ("-", "-aaaaaaa", "-aaaaaaA.", "a.", ".js"):
            for headers, want in (({"Range": "bytes=0-0"}, 206), (GZIP, 200),
                                  ({"If-Modified-Since": "Fri, 01 Jan 2100 00:00:00 GMT"}, 304)):
                with self.subTest(text=text, status=want):
                    (_, _, short), (status, kept, long) = (cpu(text, n, headers) for n in (4_000, 16_000))
                    self.assertLess(long, 8 * short + 0.02)
                    # a spelling no page of ours uses is the same file, with no rule, as before
                    self.assertEqual((status, kept), (want, None))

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
