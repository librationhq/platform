# FD-1's D-04 — the overflow claim's share under a flood. RED-FIRST.
#
# Rulings 196 and 212, exchange/RULINGS_2026-09-30.md:452-454 and :498,
# put the queue's age bound in FD-1 and chose its rule: the claims of one
# tenant × channel take turns, and on one turn of every two the claim
# goes to the claimable overdue row that has waited most; on the other it
# takes the law's own order (`damper._CLAIM_SQL`, unchanged). Which turn
# comes next lives only in the claiming process's own module state; its
# limits are written beside it in `damper.py`.
#
# What these witnesses refuse: an ordinary report queued behind a flood
# of fresh emergency-worded reports was never claimed at all, because the
# law's order always serves the newest flood row first (0 of 12 windows,
# measured by the FD-1 planner and by door 4803).
#
# THE CLOCK. The planner drove these at a 2-second window, sleeping each
# window out, on a host where ~~one submission took a few milliseconds~~
# (corrected 2026-11-02: the parts of the planner's records I read give
# no per-submission time; `damper.py`'s lock note measured a queued
# submission at about 7 ms). On
# the host these were written on (2026-11-02, load average near 80) one
# admitted submission took ~~90-550 ms~~ 124-549 ms (corrected 2026-11-02:
# the 90 ms was a queued one), so twenty did not fit in a 2-second
# window and nothing queued at all (measured; maker 6765's FINAL.md).
# So the test ADVANCES the clock instead of sleeping it: the admission
# window and the age bound are both WINDOW (600 s, the bound's own value;
# the bound equal to the window, as the planner scaled them), and each
# window passes when the parent moves every landed report and every queued
# row of the tenant one WINDOW into the past — under the channel's own
# advisory key, so no claim is in flight while it does. Real time spent
# inside one window is far below WINDOW, so a window's claims are exactly
# the cap's twenty whatever the host's speed. The cap stays 20. The
# parent patches with `mock.patch`; every child sets the same two values
# in its own memory before it claims. Every witness starts from an empty
# queue, an empty window (`DamperTest.setUp`'s clean) and an empty turn
# (door 4803's A2).
#
# THE CHILDREN are real OS processes (`subprocess.Popen` of this
# interpreter), each with its own connection and its own turn. They
# inherit SPINE_TEST_WORKER and PYTHONPATH, connect by `db_util.DSN`, and
# never start a database. Fictional data only.
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import ExitStack
from datetime import timedelta
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper, worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_damper  # noqa: E402

T = db_util.TENANT
WINDOW = 600     # the admission window AND the age bound, seconds
WINDOWS = 12
FILL = 20        # the cap: one window's worth, admitted
FLOOD = 40       # emergency-worded rows per window: twice the cap
K = 3            # child processes
STALL = 300      # seconds a window may take before the drive is stalled
N_TEXT = "The east door of the fictional Loop Hall will not latch."
G_TEXT = "There is smoke and a fire in the fictional east stairwell."
# The window the emergency-worded report G of W3 lands in at the base
# e5bf9b0f2 (measured there by maker 6765 on 2026-11-02; the FD-1
# planner and door 4803 measured the same window).
G_WINDOW_AT_BASE = 5
# N's window: the 40 rows older than N leave at 20 a window, so N is
# claimed in window 3, inside the first K + 1 claims of that window (the
# bound written beside the turn in `damper.py`).
N_WINDOW_BOUND = 3

CHILD = ("import sys; from packages.spine.tests.test_claim_share "
         "import _child; _child(sys.argv[1])")


def _clear_turn():
    turn = getattr(damper, "_CLAIM_TURN", None)
    if turn is not None:
        turn.clear()


def _fire(w, i):
    return f"Fire in the fictional north wing of Cedar Hall, room {w}-{i}."


def _child(spec_text):
    """One claiming process (apparatus, never a test). Prints one JSON
    line: its pid, how many rows it claimed, and its interpreter."""
    spec = json.loads(spec_text)
    damper.ADMISSION["window_seconds"] = spec["window"]
    setattr(damper, "CLAIM_AGE_BOUND_SECONDS", spec["window"])
    run = pathlib.Path(spec["dir"])
    deadline = time.monotonic() + spec["timeout"]
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
    claims = 0
    if spec["mode"] == "beat":
        # the standing worker, for real: every claim is `drain_tick`'s
        # `drain_overflow(limit=1)` under the channel's try-lock
        while (not (run / "stop").exists()
               and time.monotonic() < deadline):
            claims += worker.drain_tick(conn, tenant_id=T)["drained"]
            time.sleep(0.02)
    else:
        # the door's own drain: this child only submits. The spy calls
        # the real `_drain_locked` and counts what it returns; it changes
        # nothing it passes on.
        real = damper._drain_locked

        def spy(*args, **kwargs):
            nonlocal claims
            out = real(*args, **kwargs)
            claims += len(out)
            return out

        damper._drain_locked = spy
        idx, done = spec["index"], 0
        while (not (run / "stop").exists()
               and time.monotonic() < deadline):
            if not (run / f"go-{done + 1}").exists():
                time.sleep(0.01)
                continue
            done += 1
            for i in range(idx, FLOOD, K):
                damper.submit_report(
                    conn, tenant_id=T, source_channel="member_web",
                    reporter_ref=f"flood-{idx}@example.edu",
                    verification_tier="unverified",
                    content_text=_fire(done, i),
                    provenance={"source": "member_web", "chain": "direct"})
            (run / f"ack-{done}-{idx}").touch()
    conn.close()
    print(json.dumps({"pid": os.getpid(), "claims": claims,
                      "python": sys.version.split()[0]}), flush=True)


class ClaimShareTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        test_damper.DamperTest.setUp(self)
        _clear_turn()

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _submit(self, text, channel="member_web", ref="member-a@example.edu"):
        return damper.submit_report(
            self.conn, tenant_id=T, source_channel=channel,
            reporter_ref=ref, verification_tier="unverified",
            content_text=text,
            provenance={"source": channel, "chain": "direct"})

    def _landed(self, text):
        return bool(self._q("SELECT 1 FROM spine.reports WHERE tenant_id = %s"
                            " AND content_text = %s", T, text))

    def _older_claimable(self, at, channel="member_web"):
        return self._q(
            "SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s "
            "AND source_channel = %s AND enqueued_at < %s "
            "AND (not_before IS NULL OR not_before <= now())",
            T, channel, at)[0][0]

    def _scaled(self, stack):
        stack.enter_context(mock.patch.dict(
            damper.ADMISSION, {"window_seconds": WINDOW}))
        stack.enter_context(mock.patch.object(
            damper, "CLAIM_AGE_BOUND_SECONDS", WINDOW, create=True))

    def _advance(self):
        """One window passes, under `member_web`'s own advisory key: every
        landed report and queued row of the tenant moves WINDOW into the
        past, so the last window's landings leave the admission count and
        every row queued before now is overdue."""
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                            (f"{T}:member_web",))
                cur.execute(
                    "UPDATE spine.reports SET received_at = received_at - "
                    "make_interval(secs => %s) WHERE tenant_id = %s",
                    (WINDOW, T))
                cur.execute(
                    "UPDATE spine.intake_overflow SET enqueued_at = "
                    "enqueued_at - make_interval(secs => %s), not_before = "
                    "not_before - make_interval(secs => %s) "
                    "WHERE tenant_id = %s", (WINDOW, WINDOW, T))

    def _flood(self, mode):
        """The several-process drive shared by W1 (`beat`) and W2
        (`door`). Returns (N's window or None, claimable rows older than N
        when N was first seen landed, the children's JSON lines)."""
        run = pathlib.Path(tempfile.mkdtemp(prefix="claim-share-"))
        self.addCleanup(shutil.rmtree, run, True)
        spec = {"mode": mode, "dir": str(run), "window": WINDOW,
                "timeout": STALL * WINDOWS}
        procs = [subprocess.Popen(
            [sys.executable, "-B", "-c", CHILD,
             json.dumps({**spec, "index": i})],
            cwd=db_util.REPO, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True) for i in range(K)]
        first = older = None
        try:
            with ExitStack() as stack:
                self._scaled(stack)
                if mode == "beat":
                    # the parent's own opportunistic drain set to nothing,
                    # in the parent only: every claim is a worker's
                    stack.enter_context(
                        mock.patch.object(damper, "_DRAIN_BATCH", 0))
                for i in range(FILL):
                    self._submit(f"A fictional fill report, number {i}.")
                for i in range(FLOOD):
                    self._submit(_fire(0, i))
                self.assertEqual(
                    self._q("SELECT DISTINCT priority FROM "
                            "spine.intake_overflow WHERE tenant_id = %s", T),
                    [("tripwire_lexicon",)],
                    "the construction needs a queued emergency-worded flood")
                out = self._submit(N_TEXT)
                self.assertEqual(out["disposition"], "overflowed")
                n_at = self._q("SELECT enqueued_at FROM spine.intake_overflow "
                               "WHERE tenant_id = %s AND overflow_id = %s",
                               T, out["overflow_id"])[0][0]

                def watch(done, w):
                    # polls faster than one claim: rows older than N can
                    # only leave, so this reads them at N's landing or
                    # within a claim of it. `_advance` has moved every row,
                    # N's included, w windows back; N's own enqueued_at is
                    # now n_at - w * WINDOW, and that is the line between
                    # the rows queued before it and after it.
                    end = time.monotonic() + STALL
                    while True:
                        if self._landed(N_TEXT):
                            return self._older_claimable(
                                n_at - timedelta(seconds=WINDOW * w))
                        if done():
                            return None
                        self.assertLess(time.monotonic(), end,
                                        f"the drive stalled ({mode})")
                        time.sleep(0.05)

                def window_used():
                    return damper.headroom(
                        self.conn, tenant_id=T,
                        source_channel="member_web") <= 0

                for w in range(1, WINDOWS + 1):
                    self._advance()
                    if mode == "beat":
                        older = watch(window_used, w)
                    else:
                        (run / f"go-{w}").touch()
                        older = watch(lambda: all(
                            (run / f"ack-{w}-{i}").exists()
                            for i in range(K)), w)
                    if older is not None:
                        first = w
                        break
                    if mode == "beat":
                        for i in range(FLOOD):
                            self._submit(_fire(w, i))
        finally:
            (run / "stop").touch()
            lines = []
            for p in procs:
                try:
                    so, se = p.communicate(timeout=120)
                except subprocess.TimeoutExpired:
                    p.kill()
                    so, se = p.communicate()
                self.assertEqual(p.returncode, 0, f"a child failed:\n{se}")
                lines.append(json.loads(so.strip().splitlines()[-1]))
        print(f"\nclaim-share {mode}: N window={first} older_left={older} "
              f"children={lines}", file=sys.stderr)
        return first, older, lines

    def _assert_share(self, first, older, lines):
        self.assertIsNotNone(
            first, f"0 of {WINDOWS} windows: the ordinary report N stayed "
            "queued behind the flood the whole time — the law's order alone "
            f"starves it (children: {lines})")
        self.assertEqual(
            older, 0, "when N landed, claimable rows queued before it were "
            "still waiting: the overdue turn must take the row that has "
            "waited most")
        self.assertLessEqual(
            first, N_WINDOW_BOUND,
            f"N landed in window {first}, past the bound the turns give")
        claimers = {c["pid"] for c in lines if c["claims"] > 0}
        self.assertGreaterEqual(
            len(claimers), 2, f"fewer than two processes claimed: {lines}")

    def test_W1_several_workers_claim_the_overdue_report_in_turn(self):
        """W1 — several intake workers (the beat path).

        Failure mode: under a flood of fresh emergency-worded reports, the
        claim takes the law's order every time, so an ordinary report
        queued behind the flood is never claimed.
        Construction: K = 3 child processes each loop the real
        `worker.drain_tick` (every claim is `drain_overflow(limit=1)` under
        the channel's try-lock), each holding its own turn. The parent
        submits every report through the real `submit_report` with its
        own opportunistic drain patched to nothing (`_DRAIN_BATCH` = 0, in
        the parent only), so every claim is a worker's: 20 fill, 40
        emergency-worded, then N; then each window passes (`_advance`),
        the workers use its twenty, and 40 more arrive; up to 12 windows,
        stopping when N lands.
        Reads: `spine.reports.content_text` (N landed), the queue's
        `enqueued_at` (rows older than N), each child's claim count.
        Sabotage: the overdue arm removed (σ1), or a turn local to one
        `_drain_locked` call (σ2) — N is never claimed; one lane's head
        dropped (σ8) — rows older than N are left when it lands.
        First assertion expected to fail at the base: N lands within 12
        windows (it never does)."""
        self._assert_share(*self._flood("beat"))

    def test_W2_several_arrival_processes_claim_the_overdue_report_in_turn(self):
        """W2 — several arrival processes (the door's own drain).

        Failure mode: as W1, on the arrival path's opportunistic drain.
        Construction: no worker runs. K = 3 child processes each submit
        their share of every window's 40 emergency-worded reports through
        the real `submit_report`, whose own drain (`_DRAIN_BATCH` = 3,
        unpatched) makes every claim. To count claims per process without
        changing the code under test, each child wraps `_drain_locked` in
        a spy that calls the real function and counts what it returns.
        The parent submits the fill, the first 40 and N, as in W1.
        Reads: as W1.
        Sabotage: σ1 — N is never claimed. σ2 need not redden here: the
        door's drain claims up to three rows a call, so a turn local to
        one call still turns within it; W1 is σ2's witness.
        First assertion expected to fail at the base: N lands within 12
        windows (it never does)."""
        self._assert_share(*self._flood("door"))

    def test_W3_the_emergency_worded_report_keeps_todays_timing(self):
        """W3 — the turns do not delay an emergency-worded report past
        today's window.

        Failure mode: a rule that always serves an overdue row ahead of
        the law's order, with no turns, makes a genuine emergency report
        wait for every overdue ordinary row queued before it.
        Construction (the planner's W4b): one process. 20 fill; 40
        normal-worded reports before window 1 and after each window; each
        window passes (`_advance`) and one `drain_tick` claims its twenty;
        after window 4's tick, the emergency-worded report G; up to 12
        windows, stopping when G lands.
        Reads: `spine.reports.content_text` (G landed).
        Sabotage: the overdue arm always first, with no turns (σ3) — G
        lands in window 9.
        At the base: GREEN by construction (G lands in window 5 there,
        measured; this asserts against that window)."""
        first = None
        with ExitStack() as stack:
            self._scaled(stack)
            for i in range(FILL):
                self._submit(f"A fictional fill report, number {i}.")
            for i in range(FLOOD):
                self._submit(f"The fictional sink in room 0-{i} drips a little.")
            self.assertEqual(
                self._q("SELECT DISTINCT priority FROM spine.intake_overflow "
                        "WHERE tenant_id = %s", T), [("normal",)],
                "the construction needs a queued normal-worded flood")
            g = None
            for w in range(1, WINDOWS + 1):
                self._advance()
                worker.drain_tick(self.conn, tenant_id=T)
                if g is not None and self._landed(G_TEXT):
                    first = w
                    break
                if w == 4:
                    g = self._submit(G_TEXT)
                    self.assertEqual(g["disposition"], "overflowed")
                for i in range(FLOOD):
                    self._submit(
                        f"The fictional sink in room {w}-{i} drips a little.")
        print(f"\nclaim-share W3: G window={first}", file=sys.stderr)
        self.assertIsNotNone(first, f"G was not claimed in {WINDOWS} windows")
        self.assertLessEqual(
            first, G_WINDOW_AT_BASE,
            f"the emergency-worded report landed in window {first}; at the "
            f"base it lands in window {G_WINDOW_AT_BASE}")

    def test_W4_the_overdue_claim_is_index_served_at_flood_scale(self):
        """W4 — the overdue statement is index-served at flood scale.

        Failure mode: the overdue claim scans or sorts the tenant's queue
        on every claim, on the arrival path, inside the channel's lock.
        Construction (the planner's E-14): 2,000 `member_sms` rows aged two
        hours, one overdue `member_web` row, ANALYZE; EXPLAIN the module's
        own overdue statement on `member_web`, as
        `test_drain_claim_is_indexed_at_flood_scale` EXPLAINs `_CLAIM_SQL`.
        Reads: the plan text.
        Sabotage: the simple ORDER BY form over the age index — a Sort node
        or the age index's scan of every other channel's rows.
        First assertion expected to fail at the base: the statement
        exists (it does not)."""
        sql = getattr(damper, "_CLAIM_OVERDUE_SQL", None)
        self.assertIsNotNone(sql, "there is no overdue claim statement")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "enqueued_at) SELECT %s, '{\"source_channel\": "
                "\"member_sms\"}', now() - interval '2 hours' "
                "FROM generate_series(1, 2000)", (T,))
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                "enqueued_at) VALUES (%s, '{\"source_channel\": "
                "\"member_web\"}', now() - interval '2 hours')", (T,))
            cur.execute("ANALYZE spine.intake_overflow")
            cur.execute("EXPLAIN " + sql, {
                "tenant": T, "channel": "member_web",
                "bound": damper.CLAIM_AGE_BOUND_SECONDS})
            plan = "\n".join(r[0] for r in cur.fetchall())
        self.assertNotIn("Seq Scan on intake_overflow", plan,
                         f"the overdue claim reads the whole queue:\n{plan}")
        self.assertNotRegex(plan, r"(?m)^\s*(->\s+)?Sort\s+\(",
                            f"the overdue claim sorts the queue:\n{plan}")
        self.assertNotRegex(plan, r"(?m)^\s*(->\s+)?Incremental\s+Sort\s+\(",
                            f"the overdue claim sorts the queue:\n{plan}")
        self.assertRegex(plan, r"using intake_overflow_claim_by_channel\b",
                         f"the claim index is not used:\n{plan}")
        self.assertNotRegex(plan, r"using intake_overflow_age\b",
                            "the age index reads every other channel's "
                            f"overdue rows:\n{plan}")

    def test_W5_the_turn_is_kept_per_tenant_and_channel(self):
        """W5 — the turn is per tenant × channel.

        Failure mode: one turn for the whole process. When claims
        interleave channel by channel and the first channel always has an
        overdue row, that channel takes every overdue turn and the second
        channel's claims all fall on the law's order.
        Construction: one process, real constants; `member_web` holds six
        overdue ordinary rows; `campus_email` holds one overdue ordinary
        row N_E and six fresh emergency-worded rows. Five rounds of
        `drain_overflow(limit=1)` on `member_web`, then on `campus_email`.
        Reads: `spine.reports.content_text` (N_E landed), the round.
        Sabotage: one process-wide turn (σ4) — N_E is never claimed.
        First assertion expected to fail at the base: N_E is claimed
        within the five rounds (it never is)."""
        n_e = "The fictional bike rack outside Pine House is bent."
        for ch in ("member_web", "campus_email"):
            for i in range(FILL):
                self._submit(f"A fictional {ch} fill report, number {i}.",
                             channel=ch)
        for i in range(6):
            self._submit(f"An old fictional web report about bench {i}.")
        self._submit(n_e, channel="campus_email")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.intake_overflow SET enqueued_at = "
                        "enqueued_at - interval '1 hour' WHERE tenant_id = %s",
                        (T,))
        for i in range(6):
            self._submit(_fire(9, i), channel="campus_email")
        landed_at = None
        for r in range(1, 6):
            damper.drain_overflow(self.conn, tenant_id=T,
                                  source_channel="member_web", limit=1)
            damper.drain_overflow(self.conn, tenant_id=T,
                                  source_channel="campus_email", limit=1)
            if self._landed(n_e):
                landed_at = r
                break
        self.assertIsNotNone(landed_at, "the overdue campus_email report was "
                             "never claimed while member_web's claims took "
                             "every overdue turn")
        self.assertLessEqual(landed_at, 2, "campus_email's overdue row waited "
                             "past its channel's second claim")

    def test_W6_a_deferred_row_is_not_claimed_early(self):
        """W6 — a burst-deferred row is not claimed before its time.

        Failure mode: the overdue statement ignores `not_before`, so a row
        the burst throttle deferred is claimed early once it is old.
        Construction: one process, real constants. Three queued rows: D, a
        normal row aged one hour whose `not_before` is an hour ahead, and
        two fresh emergency-worded rows. One claim; then D's `not_before`
        is moved into the past; one claim more.
        Reads: the overdue statement's presence, each claim's report text.
        Sabotage: the `not_before` predicate dropped from the overdue
        statement (σ6) — the first claim takes D.
        First assertion expected to fail at the base: the overdue
        statement exists (it does not; at the base the second claim would
        also take an emergency-worded row, not D)."""
        d_text = "The fictional window in Birch Hall is stuck shut."
        for i in range(FILL):
            self._submit(f"A fictional fill report, number {i}.")
        self._submit(d_text)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.intake_overflow SET enqueued_at = "
                        "now() - interval '1 hour', not_before = now() + "
                        "interval '1 hour' WHERE tenant_id = %s", (T,))
        self._submit(_fire(8, 1))
        self._submit(_fire(8, 2))
        self.assertIsNotNone(getattr(damper, "_CLAIM_OVERDUE_SQL", None),
                             "there is no overdue claim statement")

        def claim():
            got = damper.drain_overflow(self.conn, tenant_id=T,
                                        source_channel="member_web", limit=1)
            return self._q("SELECT content_text FROM spine.reports WHERE "
                           "tenant_id = %s AND report_id = %s", T,
                           got[0]["report_id"])[0][0]

        self.assertNotEqual(claim(), d_text,
                            "a deferred row was claimed before its not_before")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.intake_overflow SET not_before = "
                        "now() - interval '1 second' WHERE tenant_id = %s",
                        (T,))
        self.assertEqual(claim(), d_text,
                         "once claimable, the overdue row takes its turn")


if __name__ == "__main__":
    unittest.main()
