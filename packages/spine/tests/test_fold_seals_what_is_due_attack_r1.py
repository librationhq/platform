"""THE ATTACK ON THE FOLD THAT SEALS ONLY WHAT IS DUE (issue #482, slice W;
pull request #893), round one, by a reviewer who built none of it.

`store/fold.py::fold_staging` now seals a staged row only when its moment is
at or before the fold transaction's own start. The witness here drives the
product's own entries (her report and her render through her door, the
console's ratification route, her contest with her receipt, the seats' routes
in a signed-in fictional seat's session, the worker's beat with the governed
handoff's own fake seam). A state is held by an injected wait on a named
event, by a moment the fixture names, or by a lock, never by the machine's
speed; where a fixture writes a moment a clock that ran ahead would have
given, it says so and writes it as the owner, as the change's own D2 does.

  A1  the campus's handoff authority, ratified through the console's route in
      a transaction that began after a held fold's: the held fold must not
      seal it, so its proof is `sealed` (not `refused` for good) and her
      callback still goes on the automatic path. Passing witness of a
      property the change cures and leaves unwitnessed (0127's
      `eh_artifact_proof`, the twin of D1).

Every identity, campus, seat and endpoint is fictional (`example.edu`,
`555-01xx`, the fictional campus registry's seats).
"""
import importlib
import threading
import unittest

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh

#: How long any one step may take before the test stops waiting on it.
BOUND = 60
#: The fold's chain-head lock, its first read inside its transaction.
_HEAD_LOCK = "SELECT head_seq, head_hash FROM spine.chain_state"
ONCALL = "fictional-due-attack-oncall"


class _HeldAfterItsHeadLock:
    """An injected seam: a cursor class for the FOLD's own connection only.
    After the fold locks its campus's chain head its transaction (and so its
    `recorded_at`) has begun; the seam signals `paused` and waits on `go`
    before the fold reads the staged rows."""

    def __init__(self):
        self.paused, self.go = threading.Event(), threading.Event()
        seam = self

        class Cursor(psycopg.Cursor):
            def execute(self, query, params=None, **kw):
                out = super().execute(query, params, **kw)
                if isinstance(query, str) and query.startswith(_HEAD_LOCK):
                    seam.began = self.connection.execute(
                        "SELECT now()").fetchone()[0]
                    seam.paused.set()
                    if not seam.go.wait(BOUND):
                        raise AssertionError(
                            f"the held fold was not released within {BOUND} s:"
                            " a step run while it was held did not return")
                return out
        self.cursor = Cursor


class DueAttack(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def _q(self, sql, *params):
        cur = self.conn.execute(sql, params or None)
        return cur.fetchall() if cur.description else None

    def _held_fold(self, during):
        """The real fold on its own connection, held after its chain-head
        lock while `during()` runs; returns (fold's report, its start)."""
        from packages.spine.store.fold import fold_staging
        seam, box = _HeldAfterItsHeadLock(), {}

        def fold():
            try:
                with psycopg.connect(db_util.DSN, autocommit=True,
                                     cursor_factory=seam.cursor) as f:
                    f.execute("SELECT set_config('app.tenant_id', %s, false)",
                              (db_util.TENANT,))
                    box["out"] = fold_staging(f, tenant_id=db_util.TENANT)
            except Exception as exc:   # said below, by what it raised
                box["error"] = repr(exc)
        held = threading.Thread(target=fold, daemon=True)
        held.start()
        self.addCleanup(seam.go.set)
        self.assertTrue(seam.paused.wait(BOUND),
                        f"the fold did not reach its chain-head lock within "
                        f"{BOUND} s: {box}")
        try:
            during()
        finally:
            seam.go.set()
        held.join(BOUND)
        self.assertFalse(held.is_alive(), "the held fold did not end within "
                         f"{BOUND} s of its release")
        self.assertIn("out", box, f"the held fold raised: {box.get('error')}")
        return box["out"], seam.began

    def _proof(self, artifact_id):
        [(proof,)] = self._q(
            "SELECT spine.eh_artifact_proof(x) FROM "
            "spine.emergency_handoff_artifacts x WHERE x.tenant_id = %s "
            "AND x.artifact_id = %s", db_util.TENANT, artifact_id)
        return proof

    def _her_reach(self, card):
        """What has reached her or a human for her card: the episode, its
        attempts, the handoff pages, and the console's read of her card."""
        episode = gh.cutc_episode(self, card)
        attempts = gh.cutc_attempts(self, card)
        pages = self._q("SELECT contact_ref FROM spine.pages WHERE tenant_id = %s "
                        "AND subject_kind = 'emergency_handoff'", db_util.TENANT)
        console = self.client.get(f"/api/console/cards/{card}/emergency-handoff")
        seen = (console.json().get("eligibility")
                if console.status_code == 200 else console.status_code)
        return episode, attempts, pages, seen

    # ── A1 ────────────────────────────────────────────────────────────────
    def test_A1_the_campus_authority_ratified_inside_the_fold_s_window_keeps_her_callback_automatic(self):  # noqa: E501
        """The campus's handoff authority is ratified through the console's
        own route while a fold is held after its chain-head lock, so the
        ratification's transaction began after the fold's and commits before
        the fold reads. Then her emergency report and her render through her
        door, and two beats of the worker with the governed handoff's own
        fake seam. PROPERTY: an authority ratified while a fold runs is
        sealed by a fold that began after it, so 0127's `eh_artifact_proof`
        reads `sealed`, never `refused` for good, and her confirmed callback
        goes on the automatic path with no manual page. (On the fold that
        sealed rows dated after its own start, the held fold seals the
        ratification with a `recorded_at` earlier than its staged moment, the
        proof is refused for good, and every callback on the campus waits in
        `waiting_proof` with no automatic contact until a human ratifies
        again.)"""
        _path, fake = gh.cutc_fake(self)
        self._q("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)", db_util.TENANT, ONCALL)
        # the campus's chain head exists, as on every campus after its first
        # beat (a campus's FIRST fold inserts the head, whose foreign key
        # holds the campus row, and the ratification's lock on that row
        # waits out its own 250 ms: measured, a 503 with nothing written)
        gh.handoff_fold(self)
        box = {}

        def ratify():
            box["artifact"] = gh.cutc_ratify(self, fold=False)
        held_out, began = self._held_fold(ratify)
        artifact = box["artifact"]["artifact_id"]
        [(staged_at,)] = self._q(
            "SELECT created_at FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'emergency_handoff.artifact_ratified' "
            "AND payload->>'artifact_id' = %s", db_util.TENANT, artifact)
        self.assertGreater(staged_at, began, "the console's ratification was "
                           "not dated after the held fold began, so it was not "
                           "inside the fold's window")
        proof_after_held = self._proof(artifact)
        _report, card = gh.handoff_web(self)
        beats = [gh.cutc_beat(self, fake, "fictional-due-attack-a1")
                 for _ in range(2)]
        proof = self._proof(artifact)
        episode, attempts, pages, seen = self._her_reach(card)
        said = (f"held fold {held_out} began {began}; ratification staged "
                f"{staged_at}; proof after the held fold {proof_after_held}, "
                f"after the beats {proof}; episode "
                f"{episode and (episode['phase'], episode['manual_reason'])}; "
                f"attempts {len(attempts)}; pages {pages}; console {seen}; "
                f"beats' errors {[b['errors'] for b in beats]}")
        print("A1:", said, flush=True)
        self.assertEqual(proof, "sealed", "the campus's authority was sealed "
                         "by a fold that began before it was ratified: " + said)
        self.assertEqual((episode and episode["manual_reason"], pages), (None, []),
                         "her callback went manual: " + said)
        self.assertNotEqual(episode and episode["phase"], "waiting_proof",
                            "her callback waits on a refused authority: " + said)
        self.assertTrue(attempts, "no automatic contact was made: " + said)


if __name__ == "__main__":
    unittest.main()
