"""THE ATTACK ON THE TERMINAL'S CONTENTION REPORT (issue #704, pull request
#714), the cross-harness review by `judge-714-df32889` on head
df3288978d22fded5cc70e73dfd02f6fda99c3f1. Two OPEN witnesses; nothing here
blocks.

The change names a card the proof worker could not lock `contention` (a
row-lock timeout or a deadlock), so an operator can tell a busy card that the
next beat retries from a card whose proof cannot be sealed, and the unlocked
cards beside it still seal. On a real fictional database the review drove the
combined case: a second session holding the engine's own card lock on an
active card and on a pending card, a card with no events to prove, a ready
card, and due appeals on the busy card (one held by a seat's answer) and on
an unrelated card. The worker command named each busy card `contention`, the
proofless card `seal`, sealed the ready card, escalated every appeal it
could and named the one it could not; the next clean beat sealed each card
once and escalated the held appeal once. A deadlock produced by PostgreSQL
itself was named `contention` too. These two witnesses are what it did not
cover:

  * a busy card under a `statement_timeout` (no `lock_timeout`): the same wait
    on the card lock ends in `QueryCanceled`, outside the two classes the
    change names;
  * the page lane in the same beat: one escalated appeal whose card is held
    `FOR UPDATE` stops the pages of the unrelated appeals after it for that
    beat (`paging.sweep_pages` writes its pages without isolating one from
    the next). This was there before the change, which neither touches nor
    reaches it.

Each holds its state open with a lock held by the test's own transaction,
never by the machine's speed. Every campus, card, appeal and contact is
fictional; nothing here prints a person's data.
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.escalation import start_appeal_clock  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

AFTER_HOURS = lambda now: "after_hours"  # noqa: E731


class TheBusyCardBesideItsNeighbors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        tsa = tempfile.mkdtemp(prefix="libration-contention-attack-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, ignore_errors=True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        cls.sign = staticmethod(sign)
        cls.tsa = tsa
        with open(pathlib.Path(tsa) / "ca.crt", "rb") as f:
            cls.ca = f.read()

    @classmethod
    def tearDownClass(cls):
        db_util.stop_db()

    def _campus(self, tenant, slug):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                     "synthetic) VALUES (%s,%s,%s,true)",
                     (tenant, slug, f"{slug} (synthetic)"))
        conn.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        return conn

    @staticmethod
    def _card(conn, tenant, base):
        """One card at the terminal's gate (or past it, pending proof),
        carrying one staged event for the next beat to fold and anchor."""
        card = conn.execute(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect, "
            "overlay) VALUES (%s,%s,'verified_resolved','protect_complete',"
            "'none') RETURNING card_id::text", (tenant, base)).fetchone()[0]
        conn.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s,%s,'understand.pipeline_completed',%s)",
            (tenant, card, '{"degraded": false, "_actor": '
             '{"type": "ai_run", "ref": "understand.pipeline"}}'))
        return card

    @staticmethod
    def _due_appeal(conn, tenant, card, n, minutes):
        """A fictional contest on `card`, its clock started as the door
        starts it and then moved `minutes` earlier (the one direction the
        guard allows), so it is past the campus's clock."""
        with conn.transaction(), conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, card_id, opened_by, "
                "concerns, state) VALUES (%s,%s,%s,%s,'opened') "
                "RETURNING appeal_id::text",
                (tenant, card, f"member-{n}@example.edu",
                 json.dumps({"description": f"Fictional contest {n}."})))
            appeal = cur.fetchone()[0]
            start_appeal_clock(cur, tenant_id=tenant, appeal_id=appeal,
                               provenance=None)
            cur.execute("UPDATE spine.appeal_clocks SET started_at = "
                        "started_at - make_interval(mins => %s) WHERE "
                        "tenant_id = %s AND appeal_id = %s",
                        (minutes, tenant, appeal))
        return appeal

    @staticmethod
    def _count(conn, sql, *params):
        return conn.execute(sql, params).fetchone()[0]

    def _sealed(self, conn, tenant):
        return self._count(
            conn, "SELECT count(*) FROM spine.event_staging WHERE "
            "tenant_id = %s AND literal = 'card.proof_finalized'", tenant)

    def _paged(self, conn, tenant, appeal):
        return self._count(
            conn, "SELECT count(*) FROM spine.pages WHERE tenant_id = %s "
            "AND subject_kind = 'appeal_unanswered' "
            "AND subject_id::text = %s", tenant, appeal)

    @unittest.expectedFailure
    def test_OPEN_a_busy_card_under_a_STATEMENT_timeout_is_named_and_its_neighbor_can_seal(self):  # noqa: E501
        """OPEN. The worker names a busy card `contention` only for a
        row-lock timeout or a deadlock. When its connection is bounded by
        `statement_timeout` instead, the same wait on the engine's card lock
        ends in `QueryCanceled`: on an active card entering proof it escapes
        the organ, so the beat names no card and the unlocked neighbor's
        proof waits another beat (the shape of the round-one finding); on a
        pending card it is reported at layer `seal`, as a genuine sealing
        failure is. OPEN, not blocking: the supported worker sets neither
        timeout, and this change claims the lock timeout and the deadlock.
        EXPECTED_FAILURE: a statement_timeout is set on the proof worker's database connection (its DSN, a role or database setting, or the worker's own session), so a statement waiting on a card lock is canceled as QueryCanceled
        EXPECTED_FAILURE_PATH: packages/spine/worker.py
        """
        tenant = "00000000-0000-4000-8000-0000000071a4"
        conn = self._campus(tenant, "contention-attack-statement-timeout")
        conn.execute("SET ROLE spine_app")
        entering = self._card(conn, tenant, "active")
        pending = self._card(conn, tenant, "resolved_pending_proof")
        ready = self._card(conn, tenant, "resolved_pending_proof")
        dsn = psycopg.conninfo.make_conninfo(
            db_util.DSN, options="-c role=spine_app -c statement_timeout=2s")

        def beat():
            proc = subprocess.run(
                [sys.executable, "-m", "packages.spine.worker", "--once"],
                cwd=db_util.REPO, check=True, text=True, capture_output=True,
                timeout=60, env={"PATH": os.environ["PATH"],
                                 "SPINE_DATABASE_URL": dsn,
                                 "SPINE_TENANT_ID": tenant,
                                 "SPINE_LOCAL_TSA_DIR": self.tsa})
            line, = [s for s in proc.stderr.splitlines()
                     if s.startswith("beat: {")]
            return json.loads(line.removeprefix("beat: "))

        with conn.transaction():
            # the engine's own card lock (`route/apply.py::_real_state`),
            # held by a second session for the whole beat
            conn.execute("SELECT card_id FROM spine.cards WHERE tenant_id = %s "
                         "AND card_id = ANY(%s::uuid[]) FOR NO KEY UPDATE",
                         (tenant, [entering, pending]))
            first = beat()
            sealed_under_lock = self._sealed(conn, tenant)
        self.assertNotIn("terminal", first.get("errors", {}), first)
        self.assertEqual(
            {h["card_id"]: h["layer"] for h in first["terminal"]["held"]},
            {entering: "contention", pending: "contention"},
            "a card busy under a statement timeout reads as a proof failure")
        self.assertEqual((first["terminal"]["resolved"], sealed_under_lock),
                         (1, 1), "the unlocked neighbor did not seal")
        self.assertEqual(beat()["terminal"]["resolved"], 2)
        self.assertEqual(self._sealed(conn, tenant), 3)
        self.assertEqual({self._base(conn, tenant, c)
                          for c in (entering, pending, ready)}, {"resolved"})

    @unittest.expectedFailure
    def test_OPEN_one_busy_card_never_holds_back_the_page_of_an_UNRELATED_appeal(self):  # noqa: E501
        """OPEN. The combined beat after hours, the worker bounded by
        `lock_timeout` as this change's own witnesses bound it: a seat's act
        holds one card `FOR UPDATE`, and two appeals are past their clock,
        the older on that card and the younger on an unrelated card. The
        terminal names the busy card `contention` and the appeal clock
        escalates both. The page lane then writes the older appeal's page
        first; its row's reference to the held card waits on the lock and
        is refused, and `sweep_pages` stops there, so the unrelated
        appeal's on-call page is not written on this beat. The next beat
        writes both. OPEN, not blocking: it was there before this change
        (the page lane does not isolate one page from the next), which
        neither touches nor reaches it, and it needs a lock timeout the
        supported worker does not set; without one the lane waits instead.
        EXPECTED_FAILURE: the page lane writes each page on its own, so one page refused (here, a page on a card held past the worker's lock_timeout) never stops the pages after it on the same beat
        EXPECTED_FAILURE_PATH: packages/spine/paging.py
        """
        tenant = "00000000-0000-4000-8000-0000000071a5"
        owner = self._campus(tenant, "contention-attack-page-lane")
        owner.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                      "contact_ref) VALUES (%s, 'oncall-fictional')", (tenant,))
        busy = self._card(owner, tenant, "active")
        other = self._card(owner, tenant, "resolved_pending_proof")
        on_busy = self._due_appeal(owner, tenant, busy, 1, 400)
        unrelated = self._due_appeal(owner, tenant, other, 2, 300)
        app = psycopg.connect(psycopg.conninfo.make_conninfo(
            db_util.DSN, options="-c role=spine_app -c lock_timeout=200ms"),
            autocommit=True)
        self.addCleanup(app.close)
        app.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        seams = {"tenant_id": tenant, "sign": self.sign,
                 "trusted_ca_pem": self.ca, "window_at": AFTER_HOURS}
        seat = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(seat.close)
        seat.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        with seat.transaction():
            # a seat's act on the card: the card lock, once, FOR UPDATE,
            # first (`assign/store.py`, `workorder/store.py`, ...)
            seat.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                         "AND card_id = %s FOR UPDATE", (tenant, busy))
            first = worker.beat(app, **seams)
            paged_under_lock = (self._paged(owner, tenant, on_busy),
                                self._paged(owner, tenant, unrelated))
        held, = first["terminal"]["held"]
        self.assertEqual((held["card_id"], held["layer"]), (busy, "contention"))
        self.assertEqual(first["appeal_clock"], {"escalated": 2}, first)
        self.assertEqual(
            paged_under_lock[1], 1,
            "the unrelated appeal, escalated on this beat, was not paged: "
            f"the page lane stopped at {first['errors'].get('page')!r}")
        second = worker.beat(app, **seams)
        self.assertNotIn("page", second["errors"], second["errors"])
        self.assertEqual((self._paged(owner, tenant, on_busy),
                          self._paged(owner, tenant, unrelated)), (1, 1))

    @staticmethod
    def _base(conn, tenant, card):
        return conn.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                            "AND card_id = %s", (tenant, card)).fetchone()[0]


if __name__ == "__main__":
    unittest.main()
