"""THE SIGNED-OUT SWEEP OF THE CONSOLE'S READS: the attack, round one (#534).

The sweep (`test_console_reads_refuse_signed_out.py`) promises that every
gated console read, swept with no cookie, must "answer 401 with a body equal
to the seam's sentence, and nothing else", and that a read the census calls
gated while HTTP serves it some other way is named with the status it
answered. Its client is Starlette's `TestClient`, which follows redirects
unless told not to, so what the sweep compares is the LAST hop's answer.

A read whose gate is bypassed so that it answers a signed-out caller with a
redirect (here a 307 carrying the campus's words in its body) to another
gated read is therefore read as the seam's refusal: the 307 and its body
are never looked at. The sweep is green while that read hands a stranger
the campus's words. The plant below is the sweep's own witness shape (a
route whose gate reaches `require_operator`, so the census reads it as
gated, with that gate swapped through `app.dependency_overrides`), and the
sweep's own test is run against it, so this fails until the sweep names it.

Opens no database. Every campus word here is fictional; the plant and the
swap are removed in `finally`.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import Depends, HTTPException  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api.app import app  # noqa: E402
from packages.spine.api.session import require_operator  # noqa: E402
from packages.spine.tests import (  # noqa: E402
    test_console_reads_refuse_signed_out as sweep_module)

#: The plant's served path, under the console's own prefix.
PLANT = "/api/console/review534-redirected-read"
#: The words a signed-out caller must never be handed (fictional).
CAMPUS_WORDS = {"campus": "Planted College (fictional)", "pending_pages": 2}
#: The sweep's own main test: the one this plant must turn red.
SWEEP_TEST = "test_every_gated_read_answers_the_seams_401_and_nothing_else"


class TheSweepReadsTheRouteNotTheLastHop(unittest.TestCase):
    maxDiff = None

    def test_a_read_that_redirects_a_signed_out_caller_is_named(self):
        # The redirect's target is a real gated read: the sweep's own anchor.
        target = sweep_module.ANCHOR.split(" ", 1)[1]

        def _gate(operator=Depends(require_operator)):
            return operator

        def _read(_seat=Depends(_gate)) -> dict:
            return dict(CAMPUS_WORDS)

        def _redirecting_gate():
            raise HTTPException(status_code=307, detail=dict(CAMPUS_WORDS),
                                headers={"Location": target})

        before = dict(app.dependency_overrides)
        app.add_api_route(PLANT, _read, methods=["GET"])
        app.router.routes.insert(0, app.router.routes.pop())
        app.dependency_overrides[_gate] = _redirecting_gate
        try:
            self.assertIn(f"GET {PLANT}", sweep_module.gated_reads(),
                          "the census does not read the plant as gated, so "
                          "the sweep would not reach it")
            # What the read itself answers a caller holding no cookie.
            own = TestClient(app, raise_server_exceptions=False).get(
                PLANT, follow_redirects=False)
            self.assertEqual((307, {"detail": CAMPUS_WORDS}, target),
                             (own.status_code, own.json(),
                              own.headers.get("location")),
                             "the plant does not hand a signed-out caller "
                             "the campus's words in a redirect")
            # The sweep's own test, run against that read.
            result = unittest.TestResult()
            sweep_module.ConsoleReadsRefuseSignedOut(SWEEP_TEST).run(result)
            said = "\n".join(text for _case, text
                             in result.failures + result.errors)
            self.assertTrue(
                f"GET {PLANT}" in said and "307" in said,
                "the sweep stayed green (or did not name the read with its "
                "status) while a gated console read answered a caller with "
                "no session 307, the campus's words in its body: it compares "
                "the redirect's last hop, the seam's 401 of the read it "
                "points at, never the read's own answer. What the sweep's "
                f"test reported: {said or 'OK'}")
        finally:
            app.dependency_overrides.clear()
            app.dependency_overrides.update(before)
            app.router.routes[:] = [r for r in app.router.routes
                                    if getattr(r, "path", None) != PLANT]
        self.assertNotIn(f"GET {PLANT}", sweep_module.gated_reads(),
                         "the plant outlived this test")
        self.assertEqual(before, app.dependency_overrides,
                         "the swap outlived this test")


if __name__ == "__main__":
    unittest.main()
