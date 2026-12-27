"""The console build's files, read by worker threads of their own.

Starlette reads a file in the same 40 worker threads that run every plain `def` route. While requests held
all of them, waiting for a database that did not reply, nobody could open the report page, and it carries the
911 line. Here the files wait only for each other. What is sent stays Starlette's: `StaticFiles` finds the
file and `FileResponse` answers with it."""
import stat
from contextlib import asynccontextmanager

import anyio
from anyio.lowlevel import RunVar
from starlette.datastructures import Headers
from starlette.responses import FileResponse
from starlette.staticfiles import NotModifiedResponse, StaticFiles

_THREADS: RunVar[anyio.CapacityLimiter] = RunVar("_page_file_threads")


def _threads() -> anyio.CapacityLimiter:
    """One limiter for each event loop, like anyio's own and as large, so that no crowd or stranger makes the line in
    front of it longer than the line for a shared thread was. A thread is held for one look or one read, never while a
    slow phone takes what was read."""
    limiter = _THREADS.get(None)
    if limiter is None:
        limiter = anyio.CapacityLimiter(40)
        _THREADS.set(limiter)
    return limiter


async def in_own_thread(work, *args):
    return await anyio.to_thread.run_sync(work, *args, limiter=_threads())


class PageFile(FileResponse):
    """Always with `stat_result`: without it Starlette looks for the file in a shared thread."""

    @asynccontextmanager
    async def _open_file(self):  # Starlette's own, but for the limiter; `test_page_files` is red if it is renamed
        # and the small buffer: Python's own would hold 128 KB more for every phone that is slow to take its piece
        file = await anyio.open_file(self.path, "rb", buffering=4096, limiter=_threads())
        try:
            yield file
        finally:
            with anyio.CancelScope(shield=True):
                await file.aclose()


def _look(files, path):
    """`StaticFiles`' own look-up: the file's place and state, no state when there is no such file."""
    place, seen = files.lookup_path(path)
    return place, seen if seen and stat.S_ISREG(seen.st_mode) else None


class PageFiles:
    """Answers for `/assets`, in front of the mount."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        answer, files, path = self.app, None, scope.get("path", "")
        # The build lies flat, so a name with one more `/` is not in it. The mount says so, as before this layer: the
        # threads of the page look for nothing dearer than a file.
        if (scope["type"] == "http" and scope["method"] in ("GET", "HEAD") and not scope.get("root_path")
                and (path == "/healthz" or path.startswith("/assets/") and "/" not in path[8:])):
            files = next((r.app for r in scope["app"].routes if getattr(r, "name", None) == "console-assets"), None)
        if files and path == "/healthz":
            # When every thread of the files is lost for good, nobody can open the page. The host replaces the process
            # if it gets no answer, as when every shared thread is lost, and never if it hears "up".
            await in_own_thread(int)
        elif isinstance(files, StaticFiles):
            try:
                place, seen = await in_own_thread(_look, files, files.get_path({**scope, "root_path": "/assets"}))
            except (OSError, ValueError):
                pass  # the mount says how
            else:
                if seen is None:
                    # A browser paints nothing until a style has come or is refused, so the style of an older build may
                    # not wait either: `console_spa` refuses the bare prefix with the same flat 404, and needs no thread.
                    scope = {**scope, "path": "/assets"}
                else:
                    answer = PageFile(place, stat_result=seen)
                    if files.is_not_modified(answer.headers, Headers(scope=scope)):
                        answer = NotModifiedResponse(answer.headers)
        await answer(scope, receive, send)
