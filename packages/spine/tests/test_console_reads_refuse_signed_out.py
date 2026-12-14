"""Issue #534: every gated console read refuses a signed-out caller over HTTP.

`test_console_route_guard.py` proves, from FastAPI's dependency tree, that
every console route except the four sign-in doors reaches `require_operator`.
It sends no request. Most reads also have a signed-out HTTP test of their
own, written by hand, but `GET /api/console/pages/manual-required` had none,
and a read added later has none until somebody writes it.

This module closes that gap by derivation. It takes every GET row the census
reads as gated (`console_routes()`, the floor file's own walk of the app's
served route table), fills each path parameter with a random UUID, and sends
it through the real application with no cookie. Each must answer the session
seam's 401 with its exact sentence, and nothing else in the body. What is
judged is the read's own answer: a redirect is never followed, so a read
that answers 307 is named with its 307, not with the last hop's. This
module opens no database and sets no environment variable: `require_operator`
refuses a missing cookie before any connection, so it runs with no worker.

The witness is a test-local plant, removed in `finally`. The census can read a
route as gated while HTTP serves it open: a route whose gate is a dependency
that reaches `require_operator`, swapped through `app.dependency_overrides`.
Swapped open, to a 401 in other words, to a 401 that is not JSON, to the
seam's words under 403, to a redirect onto a gated read, and to a failure
past the gate, the sweep must
name that route and only it, with the
status it answered. A second plant, truly gated, must be swept without its
name being typed anywhere, and a client that carries a cookie must have every
request named, since what this sweeps is a caller with none.
"""
import pathlib
import re
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import Depends, HTTPException  # noqa: E402
from fastapi.responses import HTMLResponse  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api.app import app  # noqa: E402
from packages.spine.api.session import (  # noqa: E402
    _unwitnessed, require_operator)
from packages.spine.tests.test_console_route_guard import (  # noqa: E402
    CONSOLE_PREFIXES, console_routes)

#: The seam's one refusal, as the wire carries it.
REFUSED = {"detail": _unwitnessed().detail}
#: The read #534's closing named as held by the census alone.
ANCHOR = "GET /api/console/pages/manual-required"
_PARAM = re.compile(r"\{[^}]+\}")


def gated_reads() -> list[str]:
    """Every `GET /path` row the census reads as gated, in walk order."""
    return [key for key, gated in console_routes()
            if gated and key.split(" ", 1)[0] == "GET"]


def _body(res) -> object:
    try:
        return res.json()
    except ValueError:
        return res.text[:200]


def sweep(client: TestClient) -> tuple[list[str], list[tuple]]:
    """`(the rows requested, (row, status, body) for each that answered
    anything but the seam's refusal, or was sent carrying a cookie)`.
    Each read's own answer, whatever the client's default: a redirect is
    never followed, since its last hop is another route's answer."""
    requested, wrong = [], []
    for key in gated_reads():
        path = _PARAM.sub(lambda _m: str(uuid.uuid4()), key.split(" ", 1)[1])
        res = client.get(path, follow_redirects=False)
        requested.append(key)
        if ("cookie" in res.request.headers or res.status_code != 401
                or _body(res) != REFUSED):
            wrong.append((key, res.status_code, _body(res)))
    return requested, wrong


def _plant(path: str, endpoint) -> None:
    """Register a GET ahead of every other route, so no catch-all shadows
    it, whatever the build ships."""
    app.add_api_route(path, endpoint, methods=["GET"])
    app.router.routes.insert(0, app.router.routes.pop())


class ConsoleReadsRefuseSignedOut(unittest.TestCase):
    maxDiff = None  # a failure names every route that answered

    def setUp(self):
        self.client = TestClient(app, raise_server_exceptions=False)

    def test_every_gated_read_answers_the_seams_401_and_nothing_else(self):
        reads = gated_reads()
        self.assertTrue(reads, "the census found no gated console read")
        self.assertIn(ANCHOR, reads,
                      "the manual-required page list is not in the sweep")
        requested, wrong = sweep(self.client)
        self.assertEqual(reads, requested,
                         "a gated console read was not requested")
        self.assertEqual([], wrong,
                         "a console read answered a caller with no session")

    def test_the_sweep_names_a_gated_route_whose_gate_is_swapped(self):
        prefix = sorted(CONSOLE_PREFIXES)[0]
        swapped = f"{prefix}/planted-swapped-read/{{planted_id}}"
        # A typed path parameter: it matches only a filled UUID.
        gated = f"{prefix}/planted-gated-read/{{planted_id:uuid}}"

        def _gate(operator=Depends(require_operator)):
            return operator

        def _swapped_read(planted_id: str, _seat=Depends(_gate)):
            if _seat == "html":  # past the gate, a 401 that is not JSON
                return HTMLResponse("<p>Planted College (fictional)</p>",
                                    status_code=401)
            return {"campus": "Planted College (fictional)", "id": planted_id}

        def _gated_read(planted_id: uuid.UUID,
                        _seat=Depends(require_operator)) -> dict:
            return {"campus": "Planted College (fictional)",
                    "id": str(planted_id)}

        def _raising(exc):
            def _swap():
                raise exc
            return _swap

        swaps = {  # what the swapped gate answers -> the status it must name
            "served open, with the campus's words": (200, lambda: None),
            "a 401 in other words": (401, _raising(HTTPException(
                401, detail="planted: not the seam's sentence"))),
            "a 401 that is not JSON, with the campus's words": (
                401, lambda: "html"),
            "the seam's words under 403": (403, _raising(HTTPException(
                403, detail=_unwitnessed().detail))),
            # Onto a gated read, whose own answer is the seam's 401.
            "a redirect with the campus's words": (307, _raising(
                HTTPException(307, detail={
                    "campus": "Planted College (fictional)"},
                    headers={"Location": ANCHOR.split(" ", 1)[1]}))),
            "a read past the gate that fails": (500, _raising(
                RuntimeError("planted: past the gate"))),
        }
        before = dict(app.dependency_overrides)
        _plant(swapped, _swapped_read)
        _plant(gated, _gated_read)
        try:
            self.assertIn(f"GET {swapped}", gated_reads(),
                          "the census does not read the swapped plant as "
                          "gated, so this witness proves nothing")
            for case, (status, swap) in swaps.items():
                with self.subTest(case=case):
                    app.dependency_overrides[_gate] = swap
                    requested, wrong = sweep(self.client)
                    self.assertIn(f"GET {gated}", requested,
                                  "a gated read added after this module "
                                  "was written was not swept")
                    self.assertEqual(
                        [(f"GET {swapped}", status)],
                        [(k, s) for k, s, _b in wrong],
                        "the sweep did not name exactly the route that "
                        "answered without the seam's refusal")
            app.dependency_overrides.pop(_gate)
            requested, wrong = sweep(TestClient(
                app, raise_server_exceptions=False, cookies={"planted": "1"}))
            self.assertEqual(requested, [k for k, _s, _b in wrong],
                             "a request that carried a cookie was not "
                             "named: the sweep's premise is unchecked")
            self.assertEqual([(401, REFUSED)] * len(wrong),
                             [(s, b) for _k, s, b in wrong],
                             "a row was named for more than its cookie")
        finally:
            app.dependency_overrides.clear()
            app.dependency_overrides.update(before)
            app.router.routes[:] = [r for r in app.router.routes
                                    if getattr(r, "path", None)
                                    not in (swapped, gated)]
        self.assertNotIn(f"GET {swapped}", gated_reads(),
                         "the plants were not removed")
        self.assertEqual(before, app.dependency_overrides,
                         "the swap outlived the witness")


if __name__ == "__main__":
    unittest.main()
