"""Zero-DB attack witness for PR #3886 (`be979a01`) against `main`'s Ask pins and Ruling 201 detectors.

Reproduces without Docker/PostgreSQL two blocking defects introduced when `ask_door._d("N-6")`
wraps the caution sentence in `<span id=ask-caution>...</span>` and `ask_door._form` adds
`aria-describedby=ask-caution`:

1. `test_ask_door_fictional_first.FictionalFirst._assert_pinned` fails on 22 of 72 pinned
   `FICTIONAL` rows (`16 FORM`, `3 EMPTY`, `3 LONG`), each shifting by +57 body bytes and
   updated `Content-Length`.
2. Both Ruling 201 draft-register detectors (`test_ask_door_fictional_first._drafts_in` and
   `test_ruling_201_unseated_words_refused_outside_fictional._assert_no_ask_drafts`) match
   `ASK_DRAFTS["N-6"]` as a contiguous substring of `html.unescape(body)` and are blinded to
   rendered `ask_door._d("N-6")` once `<span id=ask-caution>` splits the sentence.

Baseline control: passes cleanly on `4e8e9985` and `52d103b2`; fails deterministically on
`be979a01` and `52d103b2 + be979a01`. Every campus, word, and route is fictional.
"""
import os
import unittest
from contextlib import nullcontext
from unittest.mock import patch

from fastapi.testclient import TestClient

from packages.spine import record_requests, ride_back
from packages.spine.api import app, ask_door, receipt_door
from packages.spine.tests import test_ask_door_fictional_first as ff
from packages.spine.tests import (
    test_ruling_201_unseated_words_refused_outside_fictional as r201,
)


class AskCautionFictionalFirstAttack3886(unittest.TestCase):
    maxDiff = None

    def setUp(self):
        self.enterContext(patch.dict(os.environ, {"SPINE_TENANT_ID": ff.T2}))
        self.enterContext(patch.object(ask_door, "_conn", return_value=nullcontext()))
        self.enterContext(patch.object(ask_door, "_read_snapshot", return_value=nullcontext()))
        self.enterContext(patch.object(record_requests, "fictional", return_value=True))
        self.enterContext(patch.object(record_requests, "her_state", return_value=None))
        self.client = TestClient(app.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

    def _send(self, method: str, path: str, body: bytes | None):
        self.client.cookies.clear()
        headers = {} if body is None else {"content-type": "application/x-www-form-urlencoded"}
        return self.client.request(
            method, path, content=body, headers=headers, follow_redirects=False
        )

    def test_1_fictional_first_72_pinned_rows_match_main_digests(self):
        """All 72 `FICTIONAL` rows in `test_ask_door_fictional_first.py` must match `MAIN`."""
        answers = {
            key: ff._answer(self._send(method, path, body))
            for key, method, path, body in ff._rows(hit=False)
        }
        ff.FictionalFirst._assert_pinned(self, ff.FICTIONAL, answers)

    def test_2_fictional_first_drafts_in_detects_rendered_N6_on_ask_pages(self):
        """`FictionalFirst._drafts_in` must still recognize rendered `ASK_DRAFTS["N-6"]`."""
        cases = (
            ("GET /ask (200)", "GET", "/ask", None, 200),
            ("POST /ask empty (422)", "POST", "/ask", b"", 422),
            ("POST /ask oversized (422)", "POST", "/ask", ff._oversized(), 422),
        )
        for label, method, path, body, expected_status in cases:
            with self.subTest(case=label):
                response = self._send(method, path, body)
                self.assertEqual(response.status_code, expected_status)
                found = ff.FictionalFirst._drafts_in(self, response.content)
                self.assertIn(
                    "ASK_DRAFTS[N-6]",
                    found,
                    f"{label}: _drafts_in missed rendered ASK_DRAFTS[N-6] (found={found})",
                )

    def test_3_ruling_201_assert_no_ask_drafts_catches_leaked_rendered_N6(self):
        """`Ruling201RealCampusRefusalLivePgWitness._assert_no_ask_drafts` must reject leaked `_d("N-6")`."""
        rendered_n6_without_mark = ask_door._d("N-6").replace(
            f" <small>{receipt_door.NOT_SEATED}</small>", ""
        )
        simulated_leak_page = ride_back._html(
            ask_door.NOT_HERE_TITLE,
            f"<p>{ride_back.SAFETY}</p>",
            rendered_n6_without_mark,
        )
        with self.assertRaises(
            AssertionError,
            msg="_assert_no_ask_drafts silently accepted leaked rendered ask_door._d('N-6')",
        ):
            r201.Ruling201RealCampusRefusalLivePgWitness._assert_no_ask_drafts(
                self, simulated_leak_page
            )


if __name__ == "__main__":
    unittest.main()
