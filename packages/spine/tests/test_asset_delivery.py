"""The built scripts and styles under /assets go out compressed; nothing else changes.

A first visit downloaded the whole script uncompressed. The web build now writes a gzip form beside each script and
style, and the server chooses. The ways the cure can fail, a test for each: the page needs something it did not need
before, so that one lost read or one bad form takes the script, and with it the 911 line, from everybody; the host does
not hear of it; a header that tells a browser to keep a file longer, or not to show the emergency page it holds; half a
script or an old one sent as the file; a personal answer compressed (BREACH).

No database: the real app, with a fictional build mounted by its own `mount_console`. That the web build writes the
forms as they are here is held by `web/src/GzipForms.test.tsx`."""
import asyncio
import contextlib
import functools
import gzip
import importlib
import io
import itertools
import os
import pathlib
import tempfile
import threading
import time
import unittest
from unittest import mock

from starlette import responses
from starlette.staticfiles import StaticFiles

from packages.spine.api import asset_delivery

api = importlib.import_module("packages.spine.api.app")

JS, CSS, PLAIN = "index-C96DlTg7.js", "index-mJit2PYn.css", "member.css"
FILES = {
    JS: "".join(f"export const fictional{n} = 'lamp out';\n" for n in range(6000)),
    CSS: ".fictional { color: black }\n" * 400,
    PLAIN: "/* no build hash in this name */ .safety { color: black }\n" * 40,
}
BUILD = (JS, CSS)  # what the build names, and names anew when the content is another
SHELL = "<!doctype html><title>Fictional shell</title><div id=root></div>"
GZIP = {"Accept-Encoding": "gzip, deflate, br"}
BUILT = time.time() - 30 * 86400
BOUND = 15  # only a failing run waits for it


@functools.cache
def packed(content: bytes) -> bytes:
    return gzip.compress(content, mtime=0)


class AssetDeliveryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="spine-asset-delivery-")
        self.addCleanup(tmp.cleanup)
        self.dist = pathlib.Path(tmp.name).resolve()
        self.assets = self.dist / "assets"
        self.assets.mkdir()
        for name, text in FILES.items():
            self.write(name, text)
            self.write(name + ".gz", text)
        (self.dist / "index.html").write_text(SHELL, encoding="utf-8")
        self.mount(self.dist)

    def write(self, name, text, date=BUILT):
        """As in an image that was built a month ago: a form has its file's date, to the second."""
        form, file = name.endswith(".gz"), self.assets / name
        file.write_bytes(packed(text.encode()) if form else text.encode())
        os.utime(file, (int(date), int(date)) if form else (date, date))

    def sized(self, name, size):
        """The form as a gzip of exactly so many bytes (its header may hold a name). Both have the date of one whole
        second, as in an image."""
        form = packed(FILES[name].encode())
        form = form[:3] + b"\x08" + form[4:10] + b"x" * (size - len(form) - 1) + b"\0" + form[10:]
        (self.assets / f"{name}.gz").write_bytes(form[:size])
        for file in (name, name + ".gz"):
            os.utime(self.assets / file, (int(BUILT), int(BUILT)))

    def mount(self, dist):
        saved = list(api.app.router.routes)
        self.addCleanup(api.app.router.routes.__setitem__, slice(None), saved)
        api.app.router.routes[:] = [
            r for r in saved if getattr(r, "name", None) not in ("console-assets", "console_spa")]
        api.mount_console(api.app, dist)
        api.app.middleware_stack = None  # a new stack: nothing kept from another test
        self.addCleanup(setattr, api.app, "middleware_stack", None)

    def wire(self, path, method="GET", headers=GZIP, to=api.app):
        """The answer as it goes on the wire: status, headers, body bytes (a test client would unpack them)."""
        return asyncio.run(self._wire(path, method, headers, to))

    async def _wire(self, path, method="GET", headers=GZIP, to=api.app):
        sent = []

        async def receive():
            await asyncio.Event().wait()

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
        for name in BUILD:
            with self.subTest(name):
                raw, opened = FILES[name].encode(), []
                with self.before(opening=opened.append):
                    status, headers, body = self.wire(f"/assets/{name}")
                self.assertEqual((status, headers.get("content-encoding")), (200, "gzip"))
                self.assertLess(len(body), len(raw) / 3)
                self.assertEqual(gzip.decompress(body), raw)
                self.assertEqual(opened, [f"{name}.gz"])  # what the build made, and nothing else is read
                self.assertNotIn("accept-ranges", headers)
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

    def test_every_item_about_gzip_says_yes_or_the_file_itself_goes_out(self):
        """RFC 9110, 12.4.2 and 12.5.3. A no counts wherever it stands, and a weight that is none is no yes."""
        def sent(*lines):  # names that differ by case are lines of their own
            return self.wire(f"/assets/{JS}", headers=dict(zip(("Accept-Encoding", "accept-encoding"), lines)))

        for lines in (
                # the eight of the review
                ("gzip, gzip;q=0",), ("gzip", "gzip;q=0"), ("gzip;q=0.5, gzip;q=0.000",), ("gzip;q=",),
                ("gzip;q=   ",), ("gzip;q=inf",), ("gzip;q=1_0",), ("gzip;q=+0.5",),
                # a no, however it is written and wherever it stands
                ("gzip;q=0", "gzip"), ("br", "gzip;q=0, gzip"), ("gzip\t;\tq=0",), ("gzip ; q=0",), ("GZIP;Q=0, gzip",),
                ("gzip;q=0.",), ("gzip;q=0.000",),
                # no weight, or something else beside it
                ("gzip;q=0.0001",), ("gzip;q=1.001",), ("gzip;q=1.0000",), ("gzip;q=2",), ("gzip;q=.5",),
                ("gzip;q=-0",), ("gzip;q=1e0",), ("gzip;q=nan",), ("gzip;q=\u00b2",), ("gzip;q = 1",), ("gzip;q=0 .5",),
                ("gzip;",), ("gzip;;q=1",), ("gzip;level=9",), ("gzip;q=1;q=0",),
                ("gzip;level=9;q=0",), ("gzip;q=1;level=9",),
                ("gzip q=0, gzip",), ('"gzip";q=0, gzip',), ("g zip",),
                # `*` and `x-gzip`, the old name, are not enough alone, and the no of `x-gzip` counts
                ("*",), ("*;q=1",), ("*, gzip;q=0",), ("x-gzip",), ("gzip, x-gzip;q=0",)):
            with self.subTest(lines):
                _, headers, body = sent(*lines)
                self.assertEqual((headers.get("content-encoding"), body), (None, FILES[JS].encode()))
        for lines in (("gzip",), ("br", "gzip"), ("gzip", "br;q=0"), ("GZip;Q=0.5",), ("br\t,\tgzip\t;\tq=0.001\t",),
                      ("gzip;q=1.",), ("gzip;q=1.000",), ("gzip;q=0.999, gzip",), (", ,gzip,",), ("gzip, *;q=0",),
                      ("identity;q=0, gzip",), ("br;q=x, gzip",), ("gzip, x-gzip, deflate",), ("x-gzip, gzip",)):
            with self.subTest(lines):
                self.assertEqual(sent(*lines)[1].get("content-encoding"), "gzip")

    def test_a_tag_stands_for_one_form_only(self):
        """RFC 9110, 8.8.3.3. `StaticFiles` makes the tag of date and size. So a form of its file's size had its file's
        tag: a 304 for what she does not have, and the rest of the file behind the first half of its gzip form."""
        path, raw = f"/assets/{CSS}", FILES[CSS].encode()
        for size, form in ((len(raw) - 1, "gzip"), (len(raw), None), (len(raw) + 1, None)):
            self.sized(CSS, size)
            for first, then in itertools.product((GZIP, {}), repeat=2):
                with self.subTest(size - len(raw), first=first, then=then):
                    (_, had, held), (_, now, whole) = (self.wire(path, headers=h) for h in (first, then))
                    self.assertEqual(had.get("content-encoding"), form if first else None)
                    self.assertEqual(gzip.decompress(held) if held != raw else held, raw)
                    self.assertEqual(had["etag"] == now["etag"], held == whole)
                    status, _, body = self.wire(path, headers={**then, "If-None-Match": had["etag"]})
                    self.assertEqual((status, body), (304, b"") if held == whole else (200, whole))
                    status, got, body = self.wire(path, headers={
                        **then, "Range": "bytes=10-29", "If-Range": had["etag"]})
                    self.assertEqual((status, body), (206, raw[10:30]) if held == raw else (200, raw))
                    self.assertNotIn("content-encoding", got)

    def test_a_date_does_not_say_which_form_she_has_a_part_of(self):
        """RFC 9110, 13.1.5 and 8.8.2.2: both have the same one. She gets the whole file, whichever she began with."""
        for first in (GZIP, {}):
            with self.subTest(first=first):
                date = self.wire(f"/assets/{JS}", headers=first)[1]["last-modified"]
                status, headers, body = self.wire(f"/assets/{JS}", headers={
                    **first, "Range": "bytes=10-29", "If-Range": date})
                self.assertEqual((status, body), (200, FILES[JS].encode()))
                self.assertNotIn("content-encoding", headers)

    def test_an_empty_form_is_never_sent(self):
        raw = FILES[CSS].encode()
        for size in (0, 19):  # no gzip is shorter than 20 bytes
            self.sized(CSS, size)
            for method, want in (("GET", raw), ("HEAD", b"")):
                with self.subTest(size, method=method):
                    status, headers, body = self.wire(f"/assets/{CSS}", method)
                    self.assertEqual((status, headers.get("content-encoding"), body), (200, None, want))
                    self.assertEqual(int(headers["content-length"]), len(raw))

    def test_a_form_that_changed_after_the_look_is_not_sent(self):
        """The two looks saw a good one. What goes out is that one, or the file."""
        raw = FILES[CSS].encode()
        for size in (0, len(raw)):
            with self.subTest(size):
                self.sized(CSS, len(raw) - 1)
                looked = []

                def changes(name):
                    looked.append(name)
                    if looked.count(f"{CSS}.gz") == 2:
                        self.sized(CSS, size)
                with self.before(look=changes):
                    status, headers, body = self.wire(f"/assets/{CSS}")
                self.assertEqual((status, headers.get("content-encoding"), body), (200, None, raw))

    def test_a_part_of_a_file_is_a_part_of_the_file_itself(self):
        status, headers, body = self.wire(f"/assets/{JS}", headers={**GZIP, "Range": "bytes=10-29"})
        self.assertEqual((status, body), (206, FILES[JS].encode()[10:30]))
        self.assertNotIn("content-encoding", headers)
        # a download goes on with bytes of the form it began with, or begins again
        for began, want in (({}, (206, FILES[JS].encode()[10:30])), (GZIP, (200, FILES[JS].encode()))):
            tag = self.wire(f"/assets/{JS}", headers=began)[1]["etag"]
            status, _, body = self.wire(f"/assets/{JS}", headers={**GZIP, "Range": "bytes=10-29", "If-Range": tag})
            self.assertEqual((status, body), want)

    def test_each_form_has_its_own_tag_and_answers_304_only_to_it(self):
        packed, plain = (self.wire(f"/assets/{CSS}", headers=h)[1]["etag"] for h in (GZIP, {}))
        for headers, tag, want in ((GZIP, packed, 304), (GZIP, f'"x", W/{packed}', 304), (GZIP, "*", 304),
                                   ({}, plain, 304), (GZIP, plain, 200), ({}, packed, 200)):
            with self.subTest(headers=headers, tag=tag):
                status, got, body = self.wire(f"/assets/{CSS}", headers={
                    **headers, "If-None-Match": tag, "If-Modified-Since": "Fri, 01 Jan 2100 00:00:00 GMT"})
                self.assertEqual(status, want)
                self.assertEqual(got["etag"], packed if headers else plain)
                self.assertEqual(got["vary"], "Accept-Encoding")
                if want == 304:
                    self.assertEqual(body, b"")
                    self.assertNotIn("content-length", got)
        dated = self.wire(f"/assets/{CSS}", headers={
            **GZIP, "If-Modified-Since": "Fri, 01 Jan 2100 00:00:00 GMT"})
        self.assertEqual((dated[0], dated[1]["etag"], dated[2]), (304, packed, b""))

    def test_head_says_what_get_would_send(self):
        for headers in (GZIP, {}):
            with self.subTest(headers=headers):
                _, get, _ = self.wire(f"/assets/{JS}", headers=headers)
                status, head, body = self.wire(f"/assets/{JS}", method="HEAD", headers=headers)
                self.assertEqual((status, head, body), (200, get, b""))

    def without_the_layer(self):
        api.app.middleware_stack = layer = api.app.build_middleware_stack()
        while not isinstance(layer, asset_delivery.AssetDelivery):
            layer = layer.app
        return layer.app

    def test_nothing_else_differs_from_the_answer_without_this_layer(self):
        """No rule on keeping above all. `no-cache` on the page forbids a browser with no network to show the
        emergency numbers it holds, and a year on a script keeps half a script for a year: both have happened here."""
        bare = self.without_the_layer()
        (self.assets / "deep").mkdir()
        others = ("deep/x.js", "a b.css", "index-C96DlTg7.js.map", "logo-C96DlTg7.png")
        for name in others:
            (self.assets / name).write_text("fictional " * 200)
        paths = ("/", "/emergency-help", "/console", *(f"/assets/{name}" for name in (
            *FILES, *others, JS + ".gz", f"./{JS}", f"x/../{JS}", "../index.html", "", "none.js", "-" * 98 + ".js")))
        for path, method, more in itertools.product(paths, ("GET", "HEAD", "POST"), (
                {}, {"Accept-Encoding": ""}, {"Range": "bytes=0-3"}, {"Range": "bytes=99999999-"},
                {"If-None-Match": "*"}, {"If-Modified-Since": "Fri, 01 Jan 2100 00:00:00 GMT"})):
            headers = {**GZIP, **more}
            with self.subTest(path=path, method=method, headers=headers):
                (status, ours, body), (want, theirs, plain) = (
                    self.wire(path, method, headers, to=app) for app in (api.app, bare))
                self.assertEqual(status, want)
                self.assertNotIn("cache-control", ours)
                free = set()
                if path in {f"/assets/{name}" for name in BUILD}:
                    free = {"vary"}
                    if ours.get("content-encoding") == "gzip" or ours.get("etag") != theirs.get("etag"):
                        free |= {"content-encoding", "content-length", "etag", "accept-ranges"}
                if "etag" not in free:
                    self.assertEqual(body, plain)
                self.assertEqual(*({k: v for k, v in h.items() if k not in free} for h in (ours, theirs)))

    def test_nothing_outside_the_assets_folder_is_compressed(self):
        for path in ("/", "/openapi.json", "/api/nope", "/healthz"):
            with self.subTest(path):
                self.assertNotIn("content-encoding", self.wire(path)[1])
        # the doors that hold a person's words or a link's token need a database: here one answer stands for all
        answer, asked = [{"type": "http.response.start", "status": 200, "headers": [(b"etag", b'"a"')]},
                         {"type": "http.response.body", "body": b"fictional words " * 100}], []

        async def door(scope, receive, send):
            asked.append(scope["path"])
            for message in answer:
                await send(message)

        for path, root in (*((p, "") for p in ("/ask", f"/n/{JS}", f"/r/{CSS}", f"/api/assets/{JS}", f"/assetsX/{JS}",
                                               f"/Assets/{JS}", f"//assets/{JS}", "/assets/" + "-" * 110 + ".js")),
                           (f"/assets/{JS}", "/assets")):  # behind a prefix of that name it is another path
            with self.subTest(path, root=root):
                sent = []
                asked.clear()

                async def send(message):
                    sent.append(message)
                asyncio.run(asset_delivery.AssetDelivery(door)(
                    {"type": "http", "method": "GET", "path": path, "root_path": root,
                     "headers": [(b"accept-encoding", b"gzip")]},
                    None, send))
                self.assertEqual((sent, asked), (answer, [path]))

    # What the page did not need before: a second file, and whatever chooses it. When that is lost, she gets the file.

    @contextlib.contextmanager
    def before(self, look=lambda name: None, opening=lambda name: None, reading=lambda name: None):
        """Each of them is called with the file's name in the worker thread, right before that step of a built file."""
        real_look, real_open, folder = StaticFiles.lookup_path, io.open, str(self.assets)

        def looks(files, path):
            look(path)
            return real_look(files, path)

        def opens(file, *args, **kwargs):
            if not str(file).startswith(folder):
                return real_open(file, *args, **kwargs)
            name = pathlib.Path(file).name
            opening(name)

            class Read(io.BufferedReader):
                def read(self, *args):
                    reading(name)
                    return super().read(*args)
            return Read(io.FileIO(file))

        with mock.patch.object(StaticFiles, "lookup_path", looks), mock.patch("builtins.open", opens):
            yield

    def test_she_gets_the_file_when_the_gzip_form_is_missing_or_half_copied_or_cannot_be_read(self):
        form = self.assets / f"{JS}.gz"

        def fails(error):
            def step(name):
                if name.endswith(".gz"):
                    raise error
            return step

        def gone(name):
            if name.endswith(".gz"):
                looked.append(name)
                if len(looked) == 2:  # it was there a moment ago
                    form.unlink()

        def half(date):
            form.write_bytes(form.read_bytes()[:900])
            os.utime(form, (date, date))

        for what, damage, steps in (
                ("the build made none", form.unlink, {}),
                ("a copy of it is under way", lambda: half(time.time()), {}),
                ("the look fails", None, {"look": fails(OSError(5, "Input/output error"))}),
                ("gone after the look", None, {"look": gone}),
                ("may not be opened", None, {"opening": fails(PermissionError(13, "Permission denied"))}),
                ("the first read fails", None, {"reading": fails(OSError(5, "Input/output error"))}),
                ("no memory", None, {"opening": fails(MemoryError())})):
            with self.subTest(what):
                self.write(form.name, FILES[JS])
                looked = []
                if damage:
                    damage()
                # and where a server compresses while she waits, it has no memory for that either
                with self.before(**steps), mock.patch("gzip.compress", side_effect=MemoryError):
                    status, headers, body = self.wire(f"/assets/{JS}")
                self.assertEqual((status, headers.get("content-encoding"), body), (200, None, FILES[JS].encode()))
                self.assertEqual(int(headers["content-length"]), len(body))

    async def while_reads_hang(self, step, lost, visitors, then):
        """`visitors` ask for the style. The first `lost` of these steps never return, every other one is as always."""
        api.app.middleware_stack = None  # as after a start: nobody has asked before
        let_go, hung, one = threading.Event(), [], threading.Lock()

        def hang(name):
            with one:
                mine = len(hung) < lost
                if mine:
                    hung.append(name)
            if mine:
                let_go.wait(4 * BOUND)

        with self.before(**{step: hang}):
            first = [asyncio.ensure_future(self._wire(f"/assets/{CSS}")) for _ in range(visitors)]
            try:
                with contextlib.suppress(TimeoutError):
                    async with asyncio.timeout(BOUND):  # one hangs, or as many as there are threads
                        while len(hung) < min(lost, visitors, 40):
                            await asyncio.sleep(0.01)
                self.assertTrue(hung)
                return await then(let_go)
            finally:
                let_go.set()
                await asyncio.gather(*first, return_exceptions=True)

    def test_one_read_that_never_returns_costs_one_person_and_not_everybody(self):
        """A browser paints nothing before the style has come or is refused: no form, and no 911 line."""
        async def everybody_after_her(let_go):
            try:
                async with asyncio.timeout(BOUND):
                    return [(await self._wire(f"/assets/{name}"))[0] for name in (JS, CSS)]
            except TimeoutError:
                return "they wait for ever"

        for step in ("look", "opening", "reading"):
            with self.subTest(step):
                self.assertEqual(asyncio.run(self.while_reads_hang(step, 1, 1, everybody_after_her)), [200, 200])

    def test_the_host_hears_of_it_when_no_read_returns(self):
        """Then nobody has the style. The host replaces a process that gives its health check no answer, not one that
        says "up", so the check may not be answered before a read has returned."""
        async def health(let_go):
            asked = asyncio.ensure_future(self._wire("/healthz"))
            answered, _ = await asyncio.wait([asked], timeout=2)
            let_go.set()
            return bool(answered), (await asked)[0]

        for step in ("opening", "reading"):
            with self.subTest(step):
                self.assertEqual(asyncio.run(self.while_reads_hang(step, 1000, 45, health)), (False, 200))

    # A file that changes under a running server.

    def test_a_corrected_file_under_the_same_name_is_sent_and_not_its_old_form(self):
        """Whatever date it has, and also to a browser that comes back with the tag of the old form. Where the name has
        no hash, a correction may even keep the size and the date (`cp -p`, a build with fixed times)."""
        for name, date in ((CSS, time.time()), (CSS, BUILT - 86400), (PLAIN, BUILT)):
            with self.subTest(name, date=date):
                self.write(name, FILES[name])
                tag = self.wire(f"/assets/{name}")[1]["etag"]
                new = FILES[name].replace("black", "white")
                self.write(name, new, date)
                for headers in (GZIP, {**GZIP, "If-None-Match": tag}):
                    status, got, body = self.wire(f"/assets/{name}", headers=headers)
                    if date == BUILT and len(headers) == 2:  # `StaticFiles` itself knows a file by size and date only
                        self.assertEqual(status, 304)
                        continue
                    body = gzip.decompress(body) if "content-encoding" in got else body
                    self.assertEqual((status, body), (200, new.encode()))

    def test_a_browser_that_met_a_copy_has_the_whole_script_after_it(self):
        """A copy that keeps the dates (`cp -p`, `tar -x`, `docker cp`) replaces the script and then its form, in every
        order with the four moments of her first visit. Then the copy is done and she comes back: her browser asks with
        the tag it has, and a 304 says that what it holds is the file. Half a script under the build's date is wrong at
        once: for a tenth of that age a browser does not even ask."""
        old, new = FILES[JS].replace("lamp out", "old text"), FILES[JS]
        now, copy, partial = time.time(), [], functools.partial

        def put(file, content, date):
            file.write_bytes(content)
            os.utime(file, (date, date))

        for name, whole, date in ((JS, new.encode(), BUILT), (f"{JS}.gz", packed(new.encode()), int(BUILT))):
            file = self.assets / name
            copy += [file.unlink, partial(put, file, whole[:len(whole) // 2], now), partial(put, file, whole, now),
                     partial(os.utime, file, (date, date))]
        wrong, runs = [], 0
        for moments in itertools.combinations_with_replacement(range(len(copy) + 1), 4):
            for name in (JS, f"{JS}.gz"):
                self.write(name, old, BUILT - 86400)
            done, steps = 0, list(moments)

            def until(step):
                nonlocal done
                for act in copy[done:step]:
                    act()
                done = max(done, step)

            real = responses.anyio.open_file

            async def opens(*args, **kwargs):
                until(steps.pop(0) if steps else done)
                return await real(*args, **kwargs)

            with (self.before(look=lambda name: until(steps.pop(0) if len(steps) > 1 else done)),
                  mock.patch.object(responses.anyio, "open_file", opens)):
                first, tag, date = self.visit()
            until(len(copy))
            second, _, built = self.visit(first, tag, date)
            runs += 1
            if second != new.encode() or date == built and first != new.encode():
                wrong.append(moments)
        self.assertEqual((runs, wrong), (495, []))

    def visit(self, kept=b"", tag=None, date=None):
        """What her browser holds afterwards, with its tag and its date."""
        try:
            status, headers, body = self.wire(
                f"/assets/{JS}", headers={**GZIP, "If-None-Match": tag} if tag else GZIP)
        except (OSError, RuntimeError):  # gone between two looks: the server's 500
            return b"", None, None
        if status == 304:
            return kept, tag, date
        if status != 200 or int(headers["content-length"]) != len(body):  # the connection breaks: she keeps nothing
            return b"", None, None
        with contextlib.suppress(EOFError):  # half a form
            body = gzip.decompress(body) if "content-encoding" in headers else body
        return body, headers["etag"], headers["last-modified"]

    def test_a_missing_build_changes_nothing(self):
        with tempfile.TemporaryDirectory(prefix="spine-no-build-") as empty:
            self.mount(pathlib.Path(empty))
            os.mkdir(pathlib.Path(empty) / "assets")
            self.assertEqual(self.wire(f"/assets/{JS}")[0], 404)
            self.assertEqual(self.wire("/healthz")[0], 200)


if __name__ == "__main__":
    unittest.main()
