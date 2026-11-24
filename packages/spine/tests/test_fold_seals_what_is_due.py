"""THE FOLD SEALS ONLY WHAT IS DUE (issue #482, slice W).

`store/fold.py::fold_staging` seals staged rows with its own transaction's
moment as each event's `recorded_at` (0002). The governed handoff refuses, for
good, a sealed row whose staged moment is later than its event's `recorded_at`
(0127's `eh_predecessor_stage` and `eh_artifact_proof`; `triage/handoff.py`).
So a row dated after the fold's own start must not be sealed by that fold; it
waits for the next one.

FAILURE MODES NAMED FIRST (the slice's FAILURE-MODES list):
  D1  her emergency callback, rendered through her door in a transaction that
      began after the fold's transaction began and committed before the fold
      read the staged rows, is sealed by that fold with a `recorded_at`
      earlier than its staged moment, so 0127 classes it
      `source_incompatible` for good: the automatic handoff is lost and her
      episode is a manual page.
  D2  a row dated after a fold began (a loader's named moment) is sealed
      before its moment, or, once the fold waits, holds back rows that are
      due, or is never sealed after its moment passes.
  D3  a row staged and folded in ONE transaction (equal moments) is left
      unsealed.
  D4  the suite's ordinary path, a report then one beat, stops sealing her
      report in that beat.

D1 and D2 are red on main before the cure; D3 and D4 are green on main and
stay green (they kill a cure that is too strict). Every identity and campus is
fictional; each test gets its own isolated fictional campus
(`handoff_isolated_store_fixture`). Every wait is on a named event or on an
instant the test names (`pg_sleep_until` the fixture row's own moment),
never on a race."""
import importlib
import json
import threading
import unittest
from uuid import uuid4

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh

#: How long any one step may take before the test calls the fixture broken.
BOUND = 60
#: The fold's chain-head lock, its first read inside its transaction.
_HEAD_LOCK = "SELECT head_seq, head_hash FROM spine.chain_state"
ONCALL = "fictional-due-oncall"


class _HeldAfterItsHeadLock:
    """An injected seam: a cursor class for the FOLD's own connection only.
    After the fold locks its campus's chain head, its transaction (and so its
    `recorded_at`) has begun; the seam signals `paused` and waits on `go`
    before the fold reads the staged rows."""

    def __init__(self):
        self.paused, self.go = threading.Event(), threading.Event()
        seam = self

        class Cursor(psycopg.Cursor):
            def execute(self, query, params=None, **kw):
                out = super().execute(query, params, **kw)
                if isinstance(query, str) and query.startswith(_HEAD_LOCK):
                    # the fold's own start, read on another cursor of the
                    # same connection (the fold still owns this one's result)
                    seam.began = self.connection.execute(
                        "SELECT now()").fetchone()[0]
                    seam.paused.set()
                    if not seam.go.wait(BOUND):
                        raise AssertionError("fixture: the fold was never released")
                return out
        self.cursor = Cursor


class FoldSealsWhatIsDue(unittest.TestCase):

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

    def _fold(self):
        from packages.spine.store.fold import fold_staging
        return fold_staging(self.conn, tenant_id=db_util.TENANT)

    def _emergency_report(self):
        label = uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))
        r = self.client.post("/api/reports", json={
            "content_text": "There is a fire near the fictional library " + label})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIs(r.json()["emergency_redirect"], True,
                      "fixture: her report is not an emergency redirect")
        return r.json()

    def _plain_report(self):
        r = self.client.post("/api/reports", json={
            "content_text": "The fictional east stair light is out"})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _sealed(self, staging_ids):
        """{staging_id: seq} of the staged rows the chain holds, matched by
        content (the chain keeps no staging id: 0131); one row per id."""
        out = {}
        for sid in staging_ids:
            [(card, literal, payload)] = self._q(
                "SELECT card_id, literal, payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND staging_id = %s", db_util.TENANT, sid)
            body = {k: v for k, v in payload.items() if k != "_actor"}
            rows = self._q(
                "SELECT seq FROM spine.events WHERE tenant_id = %s "
                "AND card_id IS NOT DISTINCT FROM %s AND literal = %s "
                "AND payload = %s::jsonb", db_util.TENANT, card, literal,
                json.dumps(body))
            if rows:
                out[sid] = rows[0][0]
        return out

    # ── D1 ────────────────────────────────────────────────────────────────
    def test_D1_her_callback_rendered_inside_the_fold_s_window_queues_her_handoff(self):  # noqa: E501
        """The fold is held after its chain-head lock (its transaction has
        begun); her deflection is rendered through her door's own route, in
        that route's own transaction, which therefore began after the
        fold's, and commits; the fold then reads and seals; the worker's
        beats discover her episode. Her handoff must be queued for the
        automatic contact, never a manual page for a `source_incompatible`
        callback; the held fold must not seal a row dated after its own
        start, and the next fold seals it."""
        gh.cutc_ratify(self)           # the real route, then the real fold
        _path, fake = gh.cutc_fake(self)   # the governed handoff's own seam
        self._q("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                "VALUES (%s, %s)", db_util.TENANT, ONCALL)
        mine = self._emergency_report()
        report, card = mine["report_id"], mine["card_id"]

        from packages.spine.store.fold import fold_staging
        seam = _HeldAfterItsHeadLock()
        box = {}

        def fold():
            with psycopg.connect(db_util.DSN, autocommit=True,
                                 cursor_factory=seam.cursor) as f:
                f.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (db_util.TENANT,))
                box["out"] = fold_staging(f, tenant_id=db_util.TENANT)
        held = threading.Thread(target=fold, daemon=True)
        held.start()
        self.addCleanup(seam.go.set)
        self.assertTrue(seam.paused.wait(BOUND), "fixture: the fold never began")
        rendered = self.client.post(
            f"/api/reports/{report}/deflection-rendered",
            json={"render_token": mine["render_token"]})
        self.assertEqual(rendered.status_code, 200, rendered.text)
        self.assertEqual(rendered.json(), {"sealed": True, "already_sealed": False})
        seam.go.set()
        held.join(BOUND)
        self.assertFalse(held.is_alive(), "fixture: the held fold never ended")
        self.assertIn("out", box, "fixture: the held fold raised")
        box["began"] = seam.began

        stage = self._q(
            "SELECT staging_id, literal, created_at FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal IN "
            "('redirect.deflection_sealed', 'redirect.contact_attempted') "
            "ORDER BY staging_seq", db_util.TENANT, card)
        self.assertEqual([lit for _, lit, _ in stage],
                         ["redirect.deflection_sealed",
                          "redirect.contact_attempted"],
                         "fixture: her render staged other rows")
        self.assertTrue(all(at > box["began"] for _, _, at in stage),
                        "fixture: her render's rows are not dated after the "
                        f"held fold began ({box['began']}): {stage}")
        sealed_by_held_fold = self._sealed([sid for sid, _, _ in stage])

        # the worker's beats discover her episode (the first may still see
        # her callback unsealed; the second always sees it sealed)
        beats = [gh.cutc_beat(self, fake, "fictional-due-d1") for _ in range(2)]
        [(status,)] = self._q("SELECT spine.eh_predecessor(%s, %s)->>'status'",
                              db_util.TENANT, card)
        episode = gh.cutc_episode(self, card)
        pages = self._q("SELECT contact_ref FROM spine.pages WHERE tenant_id = %s "
                        "AND subject_kind = 'emergency_handoff'", db_util.TENANT)
        console = self.client.get(f"/api/console/cards/{card}/emergency-handoff")
        seen = (f"predecessor {status}; episode phase "
                f"{episode and episode['phase']} manual_reason "
                f"{episode and episode['manual_reason']}; handoff pages {pages}; "
                f"console {console.status_code} "
                f"{console.json().get('eligibility') if console.status_code == 200 else ''}; "
                f"held fold {box['out']} began {box['began']}; her rows "
                f"{[(lit, str(at)) for _, lit, at in stage]}; sealed by the held "
                f"fold {sealed_by_held_fold}; beats' errors "
                f"{[b['errors'] for b in beats]}")
        print("D1:", seen, flush=True)
        # PROPERTY: her callback, a valid ratified predecessor, reaches the
        # automatic handoff (0127: an eligible predecessor queues the
        # episode, and the seam then carries it on); a manual episode for it
        # would be the defect.
        self.assertEqual((status, episode and episode["manual_reason"],
                          episode and episode["origin_basis"]),
                         ("eligible", None, "callback_stage"),
                         "her confirmed callback was classed by the fold's "
                         "window, not by what she did: " + seen)
        self.assertNotEqual(episode["phase"], "manual_required", seen)
        self.assertEqual(pages, [], "a manual page was raised for her "
                         "automatic handoff: " + seen)
        # PROPERTY: a fold seals only rows dated at or before its own start
        self.assertEqual(sealed_by_held_fold, {},
                         "the held fold sealed rows dated after its own "
                         "start: " + seen)

    # ── D2 ────────────────────────────────────────────────────────────────
    def test_D2_a_row_dated_ahead_waits_and_nothing_else_does(self):
        """A fold is held after its chain-head lock, so its own start is
        fixed. FIXTURE (a loader's named moments, written by the owner as a
        data-only restore writes them), while it is held: one row dated two
        seconds past the held fold's start, then, staged AFTER it, one row
        dated before that start. Rows the product staged for her report
        before the fold began are due too. Released, the held fold seals
        every due row and leaves the row dated after its start, however long
        the steps between took (the fold compares with its own start, not
        with the clock). After that row's own moment, the first fold seals
        it, after the rest in the chain."""
        mine = self._plain_report()
        card = mine["card_id"]
        before = [sid for (sid,) in self._q(
            "SELECT staging_id FROM spine.event_staging WHERE tenant_id = %s "
            "AND folded = false", db_util.TENANT)]
        self.assertTrue(before, "fixture: nothing is staged before the fold")
        from packages.spine.store.fold import fold_staging
        seam = _HeldAfterItsHeadLock()
        box = {}

        def fold():
            with psycopg.connect(db_util.DSN, autocommit=True,
                                 cursor_factory=seam.cursor) as f:
                f.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (db_util.TENANT,))
                box["out"] = fold_staging(f, tenant_id=db_util.TENANT)
        held = threading.Thread(target=fold, daemon=True)
        held.start()
        self.addCleanup(seam.go.set)
        self.assertTrue(seam.paused.wait(BOUND), "fixture: the fold never began")
        began = seam.began
        payload = {"_actor": {"type": "system_job", "ref": "fixture.loader"}}
        [(ahead, ahead_at)] = self._q(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, 'report.stale_escalated', "
            "%s, %s::timestamptz + interval '2 seconds') "
            "RETURNING staging_id, created_at", db_util.TENANT, card,
            json.dumps({"kind": "fixture_dated_after_the_fold", **payload}),
            began)
        [(earlier,)] = self._q(   # staged after it, dated before the fold
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload, created_at) VALUES (%s, %s, 'report.stale_escalated', "
            "%s, %s::timestamptz - interval '1 millisecond') "
            "RETURNING staging_id", db_util.TENANT, card,
            json.dumps({"kind": "fixture_dated_before_the_fold", **payload}),
            began)
        seam.go.set()
        held.join(BOUND)
        self.assertFalse(held.is_alive(), "fixture: the held fold never ended")
        self.assertIn("out", box, "fixture: the held fold raised")
        first = box["out"]
        due = before + [earlier]
        [(ahead_folded,)] = self._q(
            "SELECT folded FROM spine.event_staging WHERE tenant_id = %s "
            "AND staging_id = %s", db_util.TENANT, ahead)
        sealed_first = self._sealed(due)
        print(f"D2: held fold began {began}; first fold {first}; the row "
              f"dated {ahead_at} folded {ahead_folded}; due rows sealed "
              f"{len(sealed_first)}/{len(due)}", flush=True)
        # PROPERTY: a row dated after the fold's own start is not sealed by it
        self.assertFalse(ahead_folded, "a row dated after the fold's start "
                         f"({began}) was sealed by it: {first}")
        # PROPERTY: nothing that is due waits behind it, a row staged after
        # it with an earlier moment included
        self.assertEqual(sorted(map(str, sealed_first)), sorted(map(str, due)),
                         f"rows that were due were held back: {first}")
        # the row's own moment, waited for as a named instant (no poll)
        self.conn.execute("SELECT pg_sleep_until(%s)", (ahead_at,))
        second = self._fold()
        sealed = self._sealed([ahead])
        print(f"D2: second fold {second}; the waiting row sealed at seq "
              f"{sealed}", flush=True)
        self.assertIn(ahead, sealed, "the row was not sealed by the first "
                      f"fold after its moment: {second}")
        # PROPERTY: the chain keeps the order of the moments across folds
        self.assertGreater(sealed[ahead], max(sealed_first.values()),
                           "the waiting row was sealed before rows dated "
                           "earlier than it")

    # ── D3 ────────────────────────────────────────────────────────────────
    def test_D3_a_row_staged_and_folded_in_one_transaction_seals(self):
        """Equal moments seal: the row's `created_at` (its transaction's
        `now()`) equals the fold's own start when the fold runs inside the
        same transaction (a savepoint)."""
        mine = self._plain_report()
        from packages.spine.store.fold import fold_staging
        with psycopg.connect(db_util.DSN) as one:
            one.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (db_util.TENANT,))
            [(sid, at)] = one.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'report.stale_escalated', "
                "%s) RETURNING staging_id, created_at",
                (db_util.TENANT, mine["card_id"], json.dumps({
                    "kind": "fixture_same_transaction",
                    "_actor": {"type": "system_job",
                               "ref": "fixture.same_transaction"}}))).fetchall()
            out = fold_staging(one, tenant_id=db_util.TENANT)
            [(started,)] = one.execute("SELECT now()").fetchall()
            one.commit()
        self.assertEqual(at, started, "fixture: the row and the fold do not "
                         "share one transaction")
        print(f"D3: fold in the staging transaction {out}", flush=True)
        # PROPERTY: a row dated exactly at the fold's start is due
        self.assertIn(sid, self._sealed([sid]),
                      f"a row dated at the fold's own start was left: {out}")

    # ── D4 ────────────────────────────────────────────────────────────────
    def test_D4_a_report_and_one_beat_seal_her_report_in_that_beat(self):
        """The suite's ordinary path: her report through her door, then one
        beat of the worker; her `report.received` is sealed in that beat."""
        mine = self._plain_report()
        [(sid,)] = self._q(
            "SELECT staging_id FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'report.received'",
            db_util.TENANT, mine["card_id"])
        out = gh.cutc_beat(self, None, "fictional-due-d4")
        print(f"D4: beat chain {out.get('chain')}", flush=True)
        # PROPERTY: a row committed before the beat's fold began is due
        self.assertIn(sid, self._sealed([sid]),
                      f"her report was not sealed by the beat: {out.get('chain')}")


if __name__ == "__main__":
    unittest.main()
