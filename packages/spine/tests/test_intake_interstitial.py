"""G-22 arc step 1, piece 2 — the §5.1a(iii) INTERSTITIAL.

Under an OPEN provider breaker, the intake surface elevates the standing 911
line to a PROMINENT interstitial. This witnesses the API contract the surface
reads: `GET /api/intake/safety-posture` and the `POST /api/reports` response
both carry the elevation signal, TRUE when the durable breaker (piece 1) is
open — and, per the piece-1 door's rule, TRUE whenever the breaker cannot be
read at all. **Fail TOWARD open:** uncertainty must never hide the crisis line
from a person who needs it. It is independent of `emergency_redirect` (that is
THIS report's own phrasing tripping §5.8; this is the whole pipeline being
degraded, so EVERY reporter sees the line elevated even if the tripwire missed
their words).

The elevated interstitial's RENDER lives in `web/` (outside the Python gate;
its render proof is piece 4's harness — `test_member_surface_floor` guards the
standing line meanwhile). This proves the SIGNAL that render reads.
"""
import os
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    HEALTH_PROVIDER, DbProviderHealth)
from packages.spine.understand.pipeline import BREAKER  # noqa: E402


class Interstitial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = db_util.TENANT
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def setUp(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            with c.cursor() as cur:
                cur.execute("DELETE FROM spine.provider_health")

    def _open_the_breaker(self):
        h = DbProviderHealth(
            lambda: psycopg.connect(db_util.DSN, autocommit=True))
        for _ in range(BREAKER["min_samples"]):
            h.record(False)
        self.assertTrue(h.is_open, "the breaker did not open under the outage")

    def test_a_closed_breaker_does_NOT_elevate(self):
        r = self.client.get("/api/intake/safety-posture")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertFalse(r.json()["elevate_safety_line"],
                         "the 911 line was elevated with no outage — a "
                         "permanent interstitial is one nobody reads")

    def test_an_open_breaker_ELEVATES_the_safety_line(self):
        self._open_the_breaker()
        r = self.client.get("/api/intake/safety-posture")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.json()["elevate_safety_line"],
                        "an open breaker did not elevate the 911 line — a "
                        "person in crisis would not see the interstitial")
        # a fresh submit carries the same elevation: the breaker may open
        # AFTER the form loaded, so the submit response re-states it.
        r = self.client.post("/api/reports", json={
            "content_text": "the north-stair elevator is stuck on 3 again"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertTrue(r.json()["safety_line_elevated"],
                        "the submit response dropped the elevation")

    def test_EVERY_production_breaker_construction_uses_THE_ONE_KEY(self):
        """The piece-2 door's P1, closed as a LAW rather than a fix.

        The reader and every future writer (the pipeline's caller, piece
        3/4) must agree on the breaker's provider key, or the signal reads
        a breaker nobody writes and NEVER elevates — the door proved it
        live: an outage recorded under a model-name key left
        `elevate_safety_line` False while the breaker was genuinely open.
        A silently dead life-safety signal is the worst shape of broken.

        So the key is ONE shared symbol (`HEALTH_PROVIDER`), and this scan
        — asked of the AST, per the repo's law that code-behavior laws
        never read prose — refuses every PLAIN production
        `DbProviderHealth(...)` construction whose `provider` is anything
        but that Name: keyword, positional, and attribute-call shapes
        (absent = the default = the same symbol). **HONEST REACH (the
        piece-3 door's F3):** it targets ACCIDENTAL drift — the class that
        actually bit — and is blind to deliberate indirection (an aliased
        import, `getattr`, `functools.partial`, a subclass with its own
        default, post-construction `.provider` mutation, a `**{...}`
        splat); those shapes require new machinery a diff reviewer sees,
        and each enumerated caller's own live witness (the fires-test
        pattern) is what proves the loop end to end."""
        import ast as _ast
        repo = pathlib.Path(__file__).resolve().parents[3]
        offenders = []
        subjects = 0
        for f in sorted((repo / "packages" / "spine").rglob("*.py")):
            rel = str(f.relative_to(repo))
            if "/tests/" in rel:
                continue
            tree = _ast.parse(f.read_text())
            for node in _ast.walk(tree):
                if not isinstance(node, _ast.Call):
                    continue
                name = (node.func.id if isinstance(node.func, _ast.Name)
                        else node.func.attr
                        if isinstance(node.func, _ast.Attribute) else None)
                if name != "DbProviderHealth":
                    continue
                subjects += 1
                bad = [kw for kw in node.keywords if kw.arg == "provider"
                       and not (isinstance(kw.value, _ast.Name)
                                and kw.value.id == "HEALTH_PROVIDER")]
                if len(node.args) > 1:      # provider passed positionally
                    a = node.args[1]
                    if not (isinstance(a, _ast.Name)
                            and a.id == "HEALTH_PROVIDER"):
                        bad.append(a)
                if bad:
                    offenders.append((rel, node.lineno))
        self.assertGreater(subjects, 0,
                           "the scan found no production DbProviderHealth "
                           "construction at all — it is measuring nothing")
        self.assertEqual(
            [], offenders,
            f"{offenders} construct the breaker under a key that is not "
            "HEALTH_PROVIDER — the reader and writer drift apart and the "
            "§5.1a(iii) signal dies silently. Use the ONE shared symbol.")

    def test_an_UNREADABLE_breaker_ELEVATES_fail_toward_open(self):
        # the piece-1 door's rule: ANY error reading the breaker → elevate.
        class _Boom:
            def __init__(self, *a, **k):
                pass

            @property
            def is_open(self):
                raise RuntimeError("provider_health unreadable")

        with mock.patch("packages.spine.api.app.DbProviderHealth", _Boom):
            r = self.client.get("/api/intake/safety-posture")
            self.assertEqual(r.status_code, 200, r.text)
            self.assertTrue(
                r.json()["elevate_safety_line"],
                "an unreadable breaker did not fail toward open — our "
                "uncertainty hid the crisis line from the person who needs it")


if __name__ == "__main__":
    unittest.main()
