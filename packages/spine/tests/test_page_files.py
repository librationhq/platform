"""The report page, its script and its style open while every worker thread waits for the database.

The page carries the 911 line and needs no database, but its files were read in the same 40 worker threads as every
plain `def` route: 40 requests on a silent database, and nobody could open it. The ways the cure can fail, one test
each: a file, a refusal or an error page still needs one of those threads; slow phones or long names hold the files' own
threads; those are lost for good and the host never hears of it; an answer differs from the one Starlette gives; a
visitor who leaves in the middle leaves the file open.

The database here is a SOCKET THAT ACCEPTS AND NEVER REPLIES, so the hang is held by construction. "It waits for a
shared thread" is read from the limiter's own line, so no test measures how long a thing took; one gives an answer that
must not come two seconds. No database is needed."""
import asyncio
import importlib
import json
import os
import pathlib
import socket
import tempfile
import threading
import tracemalloc
import unittest
from unittest import mock

import anyio.to_thread
from fastapi import FastAPI
from starlette.responses import FileResponse
from starlette.staticfiles import StaticFiles

api = importlib.import_module("packages.spine.api.app")

BOUND = 90              # a failure bound, under psycopg's 130 s; nothing here takes a second
SHELL = "<!doctype html><title>Fictional shell</title><p>Call 911</p>"
FILES = {"page.js": b"export const fictional = 'lamp out'\n" * 9000, "page.css": b".fictional { color: black }\n" * 40,
         "exact.js": b"a" * 65536, "empty.js": b""}
REPORT = json.dumps({"content_text": "A fictional lamp is out."}).encode()


def scope(path, method="GET", **headers):
    return {"type": "http", "asgi": {"version": "3.0", "spec_version": "2.3"}, "http_version": "1.1", "method": method, "scheme": "http",
            "path": path, "raw_path": path.encode(), "query_string": b"", "root_path": "", "client": ("127.0.0.1", 1),
            "server": ("example.edu", 80), "state": {}, "app": api.app,
            "headers": [(b"host", b"example.edu"), *((k.replace("_", "-").encode(), v.encode()) for k, v in headers.items())]}


async def ask(path, method="GET", body=b"", to=None, on_body=None, **headers):
    """The answer as it goes on the wire: status, headers, body."""
    sent, bodies = [], [{"type": "http.request", "body": body, "more_body": False}]

    async def receive():
        if not bodies:
            await asyncio.Event().wait()
        return bodies.pop()

    async def send(message):
        if on_body and message.get("body"):
            await on_body()
        sent.append(message)

    await (to or api.app)(scope(path, method, **headers), receive, send)
    return sent[0]["status"], sorted(sent[0]["headers"]), b"".join(m.get("body", b"") for m in sent[1:])


class PageFilesTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="spine-page-files-")
        self.addCleanup(folder.cleanup)
        self.dist = pathlib.Path(folder.name) / "dist"
        (self.dist / "assets").mkdir(parents=True)
        for name, content in FILES.items():
            (self.dist / "assets" / name).write_bytes(content)
        (self.dist / "index.html").write_text(SHELL, encoding="utf-8")
        (self.dist.parent / "outside.js").write_bytes(b"outside the build")
        (self.dist / "assets" / "link.js").symlink_to(self.dist.parent / "outside.js")
        saved = list(api.app.router.routes)
        self.addCleanup(api.app.router.routes.__setitem__, slice(None), saved)
        api.app.router.routes[:] = [r for r in saved if getattr(r, "name", None) not in ("console-assets", "console_spa")]
        api.mount_console(api.app, self.dist)

    async def while_every_thread_waits(self, asked):
        """`asked` in turn, each while 40 reports hold every shared thread. An answer that stands in line for one fails."""
        shared = anyio.to_thread.current_default_thread_limiter()
        listener, held = socket.create_server(("127.0.0.1", 0), backlog=128), []

        def accept():
            while True:
                try:
                    held.append(listener.accept()[0])
                except OSError:
                    return

        threading.Thread(target=accept, daemon=True).start()
        env = mock.patch.dict(os.environ, SPINE_TENANT_ID="00000000-0000-4000-8000-000000000001", SPINE_SESSION_SECRET="fictional",
                              SPINE_DATABASE_URL=f"postgresql://fictional:x@127.0.0.1:{listener.getsockname()[1]}/fictional")
        answers = {}
        with env:
            reports = [asyncio.ensure_future(ask("/api/reports", "POST", REPORT, content_type="application/json"))
                       for _ in range(int(shared.total_tokens))]
            try:
                async with asyncio.timeout(BOUND):
                    while len(held) < shared.total_tokens:
                        await asyncio.sleep(0.01)
                    self.assertEqual(shared.borrowed_tokens, shared.total_tokens)
                    for one in asked:
                        answer = asyncio.ensure_future(ask(one[1], one[0], accept="text/html"))
                        while not answer.done():
                            self.assertEqual(shared.statistics().tasks_waiting, 0, f"{one} waits for a thread that a report holds")
                            await asyncio.sleep(0.001)
                        answers[one] = answer.result()
            finally:
                listener.close()
                [conn.close() for conn in held]     # the database lets go
                await asyncio.gather(*reports, return_exceptions=True)
        return answers

    def test_the_page_its_files_and_its_refusals_open_while_every_worker_thread_waits(self):
        got = asyncio.run(self.while_every_thread_waits([
            ("GET", "/"), ("GET", "/emergency-help"), ("HEAD", "/"), ("GET", "/assets/page.css"), ("GET", "/assets/page.js"),
            ("HEAD", "/assets/page.js"), ("GET", "/assets/of-the-build-before.css"), ("GET", "/api/nope"), ("POST", "/nope")]))
        self.assertEqual({one: answer[0] for one, answer in got.items() if answer[0] != 200},
                         {("GET", "/assets/of-the-build-before.css"): 404, ("GET", "/api/nope"): 404, ("POST", "/nope"): 404})
        self.assertEqual(got["GET", "/"][2], SHELL.encode())
        for name in ("page.css", "page.js"):
            self.assertEqual(got["GET", f"/assets/{name}"][2], FILES[name])
        self.assertIn(b"911", got["POST", "/nope"][2])

    def test_the_error_page_with_the_911_line_opens_then_too_when_no_build_was_shipped(self):
        (self.dist / "index.html").unlink()
        status, _, body = asyncio.run(self.while_every_thread_waits([("GET", "/")]))["GET", "/"]
        self.assertEqual(status, 404)
        self.assertIn(b"911", body)

    def test_phones_that_take_nothing_hold_one_piece_each_and_keep_nobody_from_the_page(self):
        async def play():
            stuck, never = [], asyncio.Event()
            await ask("/assets/page.js")
            tracemalloc.start()
            self.addCleanup(tracemalloc.stop)

            async def take_nothing():
                stuck.append(1)
                await never.wait()

            phones = [asyncio.ensure_future(ask("/assets/page.js", on_body=take_nothing)) for _ in range(50)]
            try:
                async with asyncio.timeout(BOUND):
                    while len(stuck) < len(phones):
                        await asyncio.sleep(0.01)
                    self.assertLess(tracemalloc.get_traced_memory()[0] / len(phones), 2 * FileResponse.chunk_size, "more than the piece it waits with")
                    self.assertEqual((await ask("/healthz"))[0], 200, "slow phones cost the host its answer")
                    return await ask("/assets/page.js")
            finally:
                [phone.cancel() for phone in phones]
                await asyncio.gather(*phones, return_exceptions=True)
        self.assertEqual(asyncio.run(play())[2], FILES["page.js"])

    def test_the_host_learns_of_it_when_nobody_can_open_the_page_any_more(self):
        """Every look at the build hangs for good. The host replaces a process that gives no answer, and leaves alone one that says "up"."""
        let_go, real = threading.Event(), os.stat

        def hangs(path, *args, **kwargs):
            if str(path).startswith(str(self.dist)):
                let_go.wait(BOUND)
            return real(path, *args, **kwargs)

        async def play():
            self.assertEqual([(await ask(path))[0] for path in ("/", "/healthz")], [200, 200])
            with mock.patch.object(os, "stat", hangs):
                visitors = [asyncio.ensure_future(ask("/")) for _ in range(45)]
                try:
                    await asyncio.sleep(0.2)
                    probe = asyncio.ensure_future(ask("/healthz"))
                    answered = bool((await asyncio.wait({probe}, timeout=2))[0])
                    opened = sum(visitor.done() for visitor in visitors)
                finally:
                    let_go.set()
                    await asyncio.gather(*visitors, return_exceptions=True)
                return opened, answered, (await probe)[0]
        self.assertEqual(asyncio.run(play()), (0, False, 200), "(people who got the page, whether the host got an answer, its answer later)")

    def test_without_a_build_the_health_check_asks_for_no_thread_of_the_files(self):
        """It also tells the host that a new version has started."""
        api.app.router.routes[:] = [r for r in api.app.router.routes if getattr(r, "name", None) not in ("console-assets", "console_spa")]
        with mock.patch("packages.spine.api.page_files.in_own_thread") as asked:
            self.assertEqual(asyncio.run(ask("/healthz"))[::2], (200, b'{"status":"up"}'))
        asked.assert_not_called()

    def test_long_names_do_not_stand_between_a_person_and_the_page(self):
        """45 connections ask for a long invented name, more than there are threads, and no look at one ends before the
        person has the page and its style, and so sees the 911 line."""
        let_go, real = threading.Event(), StaticFiles.lookup_path

        def look(files, name):
            if len(name) > 255:
                let_go.wait(BOUND)
            return real(files, name)

        async def play():
            own = importlib.import_module("packages.spine.api.page_files")._threads()
            strangers = [asyncio.ensure_future(ask("/assets/" + "a/" * 7900)) for _ in range(45)]
            person = asyncio.gather(ask("/"), ask("/assets/page.css"))
            try:
                while not person.done():
                    self.assertEqual(own.statistics().tasks_waiting, 0, "the page stands behind the long names")
                    await asyncio.sleep(0.001)
            finally:
                let_go.set()
                names = await asyncio.gather(*strangers)
            return [answer[0] for answer in await person], {answer[0] for answer in names}
        with mock.patch.object(StaticFiles, "lookup_path", look):
            self.assertEqual(asyncio.run(play()), ([200, 200], {404}))

    def test_a_style_is_refused_without_a_shared_thread_when_the_build_has_lost_its_folder(self):
        for file in (self.dist / "assets").iterdir():
            file.unlink()
        (self.dist / "assets").rmdir()
        got = asyncio.run(self.while_every_thread_waits([("GET", "/"), ("GET", "/assets/page.css")]))
        self.assertEqual([answer[0] for answer in got.values()], [200, 404])

    def test_a_visitor_who_leaves_in_the_middle_leaves_no_file_open(self):
        async def play():
            await ask("/assets/page.js")
            before = len(os.listdir("/dev/fd"))
            for _ in range(20):
                began = asyncio.Event()

                async def leave():
                    began.set()
                    await asyncio.Event().wait()
                visitor = asyncio.ensure_future(ask("/assets/page.js", on_body=leave))
                await asyncio.wait_for(began.wait(), BOUND)
                visitor.cancel()
                await asyncio.gather(visitor, return_exceptions=True)
            return len(os.listdir("/dev/fd")) - before
        self.assertEqual(asyncio.run(play()), 0)

    def test_every_answer_is_the_one_starlette_gives(self):
        assets, index = StaticFiles(directory=self.dist / "assets"), FileResponse(self.dist / "index.html")
        # The build and its layer alone: the app's other layers may add a header of their own, such as `Vary`.
        ours = FastAPI()
        api.mount_console(ours, self.dist)
        ours.add_middleware(api.PageFiles)

        async def play():
            tag = dict((await ask("/assets/page.js"))[1])[b"etag"].decode()
            for path, stock, there in [("/", index, "/"), *((f"/assets/{name}", assets, f"/{name}") for name in FILES)]:
                for method in ("GET", "HEAD"):
                    for headers in ({}, {"if_none_match": tag}, {"if_none_match": f'"x", W/{tag}'}, {"if_none_match": "*"},
                                    {"if_modified_since": "Fri, 31 Dec 2100 00:00:00 GMT"}, {"range": "bytes=2-9"},
                                    {"range": "bytes=65530-70000"}, {"range": "bytes=9999999-"}, {"range": "lines=1-2"},
                                    {"range": "bytes=2-9", "if_range": tag}, {"range": "bytes=2-9", "if_range": '"x"'}):
                        with self.subTest(path=path, method=method, **headers):
                            self.assertEqual(await ask(path, method, to=ours, **headers), await ask(there, method, to=stock, **headers))
            for path in ("/assets/", "/assets/../index.html", "/assets/link.js", "/assets/gone.js", "/assets/page.js/x",
                         "/assets/page.js\0", "/assets/" + "a" * 5000):
                with self.subTest(path=path[:40]):
                    status, _, body = await ask(path)
                    self.assertEqual((status, json.loads(body)), (404, {"detail": "Not Found"}))
        asyncio.run(play())


if __name__ == "__main__":
    unittest.main()
