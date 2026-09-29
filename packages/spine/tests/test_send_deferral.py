"""G-23 D3b — THE WIRE MUST OBEY THE CLOCK.

`plan_channels` can be perfect and quiet hours still be theatre: if the
send worker picks up a row whose `deferred_until` has not passed, the
notice goes out at 2:14 AM anyway and the whole feature is a comment. This
is the property that makes the rest of D3 real, so it is witnessed against
the REAL producer — `run_send` and `_drive_queued`, not a stub.

Also witnessed here, because both are claims the D3a commit made in prose:

  * a HELD delivery stays `queued`, so `mark_ambiguous` — which sweeps
    only `sending` — can never count it unreached. Canon requires exactly
    that ("the unreached timer runs from actual dispatch, so a held
    routine notice is never falsely counted unreached"), and D3a asserted
    it "holds by construction" without ever running it.
  * the deferral clock cannot be pushed back by a resume loop. 0075's
    guard refuses it in SQL; this proves the WORKER does not try, because
    a worker that re-defers on every pass turns a hold into an indefinite
    one and canon calls that "a drop with a dashboard entry".
"""
import json
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.send import (  # noqa: E402
    release_deferred, resume_send)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "deferral-graph/v1"
# `release_deferred` sweeps the whole TENANT, so two fixtures sharing a
# number made one test's send indistinguishable from another's leftover.
# 555-01xx register, one per fixture.
SUFFIXES = ("held", "live", "sweep", "push", "rel", "future", "freeze")
PHONE = {s: f"+155501{50 + i}" for i, s in enumerate(SUFFIXES)}
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)


class Adapter:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class Deferral(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            # 0083: the gravest switch refuses an ANONYMOUS flip, and
            # the freeze legs below are thrown by bare SQL — so the
            # fixture names itself, once, for the whole session.
            cur.execute("SELECT set_config('app.freeze_actor','test-"
                        "fixture',false), set_config('app.freeze_reason',"
                        "'fixture: the freeze legs under witness',false)")
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (G-23 D3)',"
                "'2026-08-07','the deferral campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"d3"}'))
            for sfx in SUFFIXES:
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, f"space-d3-{sfx}",
                     f"Deferral Hall {sfx}"))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _dispatching_notice(self, sfx, deferred_until):
        """Walk the real producers to an approved notice, then stage one
        queued delivery carrying `deferred_until`."""
        space = f"space-d3-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            ref = f"d3-{sfx}-00"
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s)", (T1, ref, space, NOW - timedelta(days=30),
                           NOW - timedelta(hours=1), NOW))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,%s,'sms',%s,'sis.contacts',%s,%s)",
                (T1, ref, PHONE[sfx], NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Deferral Hall")
        notice = drafted["notice_id"]
        # **THE ROWS ARE MINTED INSIDE `run_send`**, so a clock cannot be
        # set on them beforehand. The honest fixture is the one the crash
        # paths already use: put the notice in `dispatching` and insert the
        # queued delivery directly (exactly as db/apply_harness.py does),
        # then drive it with `resume_send` — a REAL producer of the same
        # `_drive_queued` loop `run_send` uses, not a stub of it.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = COALESCE(expiry, now() + interval '7 days') "
                "WHERE tenant_id = %s AND notice_id = %s", (T1, notice))
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "deferred_until) VALUES (%s,%s,%s,'sms',%s,"
                "'queued',%s)", (T1, notice, ref, PHONE[sfx],
                                 deferred_until))
        return notice

    def test_A_HELD_ROW_IS_RELEASED_and_is_NOT_STRANDED_FOREVER(self):
        """**THE TRAP THE FIRST CURE BUILT.** Making the wire obey the
        clock is only half a law. `_activate` moves a notice to
        `notice_active` as soon as its DUE rows are driven, and
        `resume_send` refuses anything that is not `dispatching` — so the
        held row had NOTHING that would ever pick it up again. A hold
        nothing can lift is not a hold; canon calls it "a drop with a
        dashboard entry". This witness found it by resuming twice, and
        `release_deferred` is the answer.
        """
        notice = self._dispatching_notice(
            "rel", datetime.now(timezone.utc) + timedelta(hours=6))
        adapter = Adapter()
        # The real sequence, not a shortcut: the resume drives nothing
        # (the row is not due) and activates the notice anyway, shutting
        # the door behind the held row. Then the clock passes — expressed
        # as a lawful BRING-FORWARD, the only direction 0075 permits.
        resume_send(self.conn, tenant_id=T1, notice_id=notice,
                    adapter=Adapter())
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET "
                        "deferred_until = now() - interval '1 minute' "
                        "WHERE notice_id = %s", (notice,))
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "notice_id = %s", (notice,))
            self.assertEqual(cur.fetchone()[0], "notice_active",
                             "the fixture did not shut the resume door — "
                             "this test would prove nothing")
        with self.assertRaises(ValueError):
            resume_send(self.conn, tenant_id=T1, notice_id=notice,
                        adapter=Adapter())
        out = release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self.assertIn(PHONE["rel"], adapter.sent,
                      "a due row on an ACTIVE notice was never released — "
                      "the hold became permanent")
        self.assertTrue(any(r["notice_id"] == notice for r in out))

    def test_the_WIRE_NEVER_PUSHES_A_DEFERRAL_BACK(self):
        """0075 refuses a lengthened deferral in SQL. This proves the
        WORKER does not attempt one: a resume loop that re-defers on every
        pass turns a hold into an indefinite one, and it would raise
        against the guard rather than fail quietly — so a passing resume
        IS the proof that no push-back was tried."""
        when = datetime.now(timezone.utc) + timedelta(hours=6)
        notice = self._dispatching_notice("push", when)
        adapter = Adapter()
        for _ in range(3):
            release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        with self.conn.cursor() as cur:
            cur.execute("SELECT deferred_until FROM "
                        "spine.delivery_projections WHERE notice_id = %s",
                        (notice,))
            after = cur.fetchone()[0]
        self.assertEqual(after, when,
                         "the resume loop moved the deferral clock")
        self.assertNotIn(PHONE["push"], adapter.sent,
                         "a held row was sent on resume")

    def test_A_FREEZE_THROWN_WHILE_A_ROW_IS_HELD_BITES_ON_RELEASE(self):
        """**THE KILL SWITCH MUST OUTLIVE THE HOLD.** A routine notice is
        held overnight; at 3 AM a named human throws the send freeze
        because something is wrong. Morning comes, the clock elapses, and
        `release_deferred` picks the row up — the freeze has to bite THERE,
        or the hold has quietly created a window in which the emergency
        stop does not apply.

        It does bite, and not because I wired it: `_move`'s `queued →
        sending` UPDATE carries the freeze legs (the D1 door's F2), so
        every path to the wire inherits them, including one written
        afterwards. This witness pins that inheritance rather than
        assuming it — the same mistake I made about this function's
        concurrency, where I named a double-send hazard and then found
        `_move`'s compare-and-swap had made it impossible all along.
        """
        notice = self._dispatching_notice(
            "freeze", datetime.now(timezone.utc) - timedelta(minutes=1))
        # the throw ASKS FIRST (`AND NOT frozen`, `DO NOTHING`), because
        # 0083 refuses by name a write that puts the switch where it
        # already is — and a fixture seating a world is not an act.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenant_send_freeze SET frozen = true, "
                        "reason = 'probe: thrown while a notice was held' "
                        "WHERE tenant_id = %s AND NOT frozen", (T1,))
            if cur.rowcount == 0:
                cur.execute(
                    "INSERT INTO spine.tenant_send_freeze (tenant_id, "
                    "frozen, reason) VALUES (%s, true, 'probe: thrown "
                    "while a notice was held') ON CONFLICT (tenant_id) "
                    "DO NOTHING", (T1,))
        adapter = Adapter()
        try:
            try:
                release_deferred(self.conn, tenant_id=T1, adapter=adapter)
            except Exception:
                # A refusal is a lawful outcome here; a SEND is not.
                pass
            self.assertNotIn(
                PHONE["freeze"], adapter.sent,
                "a freeze thrown while the notice was held did not bite "
                "when the hold lifted — the hold opened a window where the "
                "emergency stop did not apply")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.tenant_send_freeze SET frozen = "
                            "false WHERE tenant_id = %s AND frozen", (T1,))

    def test_the_NOTICE_CARRIES_ITS_URGENCY_CLASS_from_the_draft(self):
        """Canon: "each notice carries an urgency class." Until 0075 none
        did -- U4 produced one and it died with the call. The class is
        written at DRAFT time because it is a fact about the notice, not
        something to re-derive at send time, where the audience is already
        sealed and nobody is looking."""
        # Its OWN membership: relying on one a later-running test creates
        # made this pass or fail on alphabetical ordering, which is not a
        # property of the code under test.
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,'d3-urg-00','space-d3-held',"
                "'residence',%s,'sis.housing',%s,%s)",
                (T1, NOW - timedelta(days=30), NOW - timedelta(hours=1),
                 NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card,
            entities=["space-d3-held"], owner_ref="ops-lead", now=NOW,
            urgency="urgent", safety_adjacent=True)
        with self.conn.cursor() as cur:
            cur.execute("SELECT urgency, safety_adjacent FROM spine.notices "
                        "WHERE notice_id = %s", (drafted["notice_id"],))
            self.assertEqual(cur.fetchone(), ("urgent", True),
                             "the notice did not carry the class it was "
                             "drafted with")

    def test_an_UNRATIFIED_urgency_word_is_REFUSED_at_the_draft(self):
        """A caller passing 'high' or 'p1' must meet the ratified
        vocabulary, not a constraint violation halfway through a draft --
        and never a silently-stored word the cascade would then treat as
        unclassified."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        with self.assertRaises(ValueError) as caught:
            assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                             entities=["space-d3-held"],
                             owner_ref="ops-lead", now=NOW, urgency="p1")
        self.assertIn("ratified", str(caught.exception).lower())

    def test_TRIPWIRE_the_ambiguity_sweep_never_reaches_a_HELD_row(self):
        """**THIS IS A TRIPWIRE, NOT A DISCOVERY, AND THE DIFFERENCE IS
        WORTH STATING.** `mark_ambiguous` filters `state = 'sending'` and a
        held row is `queued`, so it is out of the sweep today whatever this
        test does — it cannot fail against the current code. What it guards
        is the plausible future edit: someone widens the sweep to `queued`
        to chase "stuck" rows, and every held routine notice is instantly
        recorded as an unknown outcome for a person who was never messaged
        at all. Canon requires the opposite ("the unreached timer runs from
        actual dispatch"). D3a claimed this held "by construction" and
        never ran it; running it is how the construction stays true."""
        from packages.spine.notify.send import mark_ambiguous
        notice = self._dispatching_notice(
            "sweep", datetime.now(timezone.utc) + timedelta(hours=6))
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET updated_at = "
                        "now() - interval '30 days' WHERE notice_id = %s",
                        (notice,))
        mark_ambiguous(self.conn, tenant_id=T1, older_than_seconds=1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.delivery_projections "
                        "WHERE notice_id = %s", (notice,))
            self.assertEqual(
                cur.fetchone()[0], "queued",
                "a HELD delivery was swept into an ambiguous outcome — the "
                "person was never messaged, and the record would claim we "
                "do not know whether they were")


# ═════════════════════════════════════════════════════════════════════════
# G-A10-a — SEND-CRASH RECOVERY: ITS WITNESSES, COMMITTED RED (maker 4702,
# 2026-09-30; plan v3 of investigator 4684, doored by 4688 — PR-129, PR-134,
# PR-136, PR-137). Appended after every line above; `Deferral` is
# byte-identical.
#
# A send of protective guidance that a worker's crash interrupted must be
# recovered exactly once and never twice. These witnesses are written from
# the plan BEFORE the build, by a maker who builds none of it; a second maker
# builds the recovery until they pass, so they are the interface that
# builder meets. Each docstring names the failure mode, the construction,
# the surface its assertions read, its sabotage (the builder and the doors
# apply it; nothing exists yet to sabotage) and the FIRST assertion that
# fails before the build.
#
# THE RED DISCIPLINE. Before the build nothing ERRORS — at import, in
# `setUpClass` or in a test. No name that exists only after the build is
# imported: the read is reached by its route's status code, the beat's new
# keys by `.get(…, {})` at every level, the one new constant by `getattr`
# after the first assertion. Every construction step above a first red is
# asserted too, and holds before the build.
#
# THE APPARATUS. Kill points and pauses ride the races module's watch
# (`CutCWatch`: a hook before each statement and at each BEGIN and COMMIT —
# a pause or a death, never a change to the SQL); a worker that dies is a
# `python -c` child that `subprocess` reaps under a timeout. Every thread is
# a daemon; its bounded join is registered BEFORE the release that frees it,
# so the release runs first. A pause is released on a condition read — the
# hook's own event, a peer's backend in `pg_stat_activity`, a beat that
# returned — and always in cleanup; never on a clock. Ageing is by SQL, ten
# minutes into the past, on a lease (`spine.outbox` carries no trigger) and
# on a row's `updated_at`; a notice's expiry is written into the past only
# once its item is on the rail (S6's after its strand formed, Q's while its
# item waits `pending`). No clock is overridden and no trigger disabled. W1
# keeps the plan's one real wait.
# ═════════════════════════════════════════════════════════════════════════
import shutil  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402
import threading  # noqa: E402
from types import SimpleNamespace  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.intake.damper import headroom  # noqa: E402
from packages.spine.notify.dispatch import EpochStale  # noqa: E402
from packages.spine.notify.send import mark_ambiguous  # noqa: E402
# MODULES, never classes, so no TestCase is collected twice (plan v3 §5).
from packages.spine.tests import test_governed_handoff_races as races  # noqa: E402,E501
from packages.spine.tests import test_living_loop as loop  # noqa: E402

#: The three residents a Loop Hall notice reaches on a fake wire, in the
#: order `_drive_queued` drives them (`ORDER BY recipient_ref`). The fourth
#: said STOP before the story began and is withheld at the mint.
REACHED = (loop.OKAFOR, loop.TAM, loop.WREN)
#: A sent Loop Hall notice's four sms rows.
SENT = {loop.OKAFOR: "gateway_accepted", loop.TAM: "gateway_accepted",
        loop.WREN: "gateway_accepted", loop.NADIA: "endpoint_suppressed"}
#: PR-137 A3: the claimant's refusal sentence, covering both cases.
MINTS_NOTHING = ("returned to re-validation, or held by another process at "
                 "this moment; this dispatch mints nothing")
#: The read's two lists, field for field (plan v3, THE INTERFACE).
RAIL_REFUSED = {"outbox_id", "notice_id", "card_id", "notice_state",
                "rail_state", "attempt_count", "expired"}
RAIL_UNKNOWN = {"notice_id", "card_id", "notice_state", "channel", "count",
                "since"}
#: The SQL text the hooks key on (plan v3, THE INTERFACE; the build keeps
#: every one). The first four are incumbent (`dispatch.py`, `send.py`).
# ponytail: keyed on statement text. A build that rewrites a keyed statement
# leaves its hook silent and the witness FAILS at its first assertion, never
# passes; a named seam in the product is the upgrade if the texts ever churn.
FENCE = "SET state = 'executed'"
NOTICE_MOVE = "UPDATE spine.notices SET state = 'dispatching'"
CLAIM = "UPDATE spine.outbox SET state = 'claimed'"
ROW_MOVE = "UPDATE spine.delivery_projections SET state = %(to)s"
GRACE = "make_interval(secs => %(grace)s)"        # statements 0 and 2
ONE_ITEM = "o.outbox_id = %(o)s"                  # statements 1 and 2

#: What a quiet campus holds none of (plan v3 §5, "Preconditions"): each
#: witness reads it first, so its counts are exact and its first red is real.
_ITEM_OF = ("FROM spine.outbox o JOIN spine.notices n "
            "ON n.tenant_id = o.tenant_id "
            "AND n.notice_id::text = o.payload_ref->>'notice_id' "
            "WHERE o.tenant_id = %(t)s "
            "AND o.side_effect_type = 'notice.dispatch' ")
QUIET = {
    "a claimed item": (
        "SELECT count(*) FROM spine.outbox WHERE tenant_id = %(t)s "
        "AND side_effect_type = 'notice.dispatch' AND state = 'claimed'"),
    "an executed item whose notice is approved with no row": (
        "SELECT count(*) " + _ITEM_OF + "AND o.state = 'executed' "
        "AND n.state = 'approved' AND NOT EXISTS (SELECT 1 FROM "
        "spine.delivery_projections d WHERE d.tenant_id = n.tenant_id "
        "AND d.notice_id = n.notice_id)"),
    "a pending item whose notice is approved": (
        "SELECT count(*) " + _ITEM_OF + "AND o.state = 'pending' "
        "AND n.state = 'approved'"),
    "a sending row": (
        "SELECT count(*) FROM spine.delivery_projections "
        "WHERE tenant_id = %(t)s AND state = 'sending'"),
    "a dispatching notice": (
        "SELECT count(*) FROM spine.notices WHERE tenant_id = %(t)s "
        "AND state = 'dispatching'"),
}


class DurableWire:
    """The SMS seam's fake that outlives its own process: each call appends
    `client_ref` (the delivery id) to a file, flushed and fsynced BEFORE it
    answers, so the parent reads exactly which sends reached the wire —
    including the one whose answer a dying child never recorded. With
    `die_after=n` the n-th call in the process dies (`os._exit(29)`) after
    its line is durable and before it answers: the bytes left, the record
    did not (plan v3 §1.1, B7). No provider, no credential, no network."""

    wire = "fake"

    def __init__(self, path, die_after=None):
        self.path, self.die_after, self.calls = path, die_after, 0

    def send(self, *, endpoint, body, client_ref):
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(client_ref + "\n")
            f.flush()
            os.fsync(f.fileno())
        self.calls += 1
        if self.die_after is not None and self.calls >= self.die_after:
            os._exit(29)
        return f"SM-{client_ref[:8]}"


SENDCRASH_CHILD = ("import sys; from packages.spine.tests.test_send_deferral "
                   "import sendcrash_child_main; "
                   "sys.exit(sendcrash_child_main(sys.argv[1]))")


def sendcrash_child_main(spec):
    """The CHILD of the crash witnesses: apparatus, never a test. One real
    `worker.beat` as claimant `fictional-child`, with a `DurableWire`, that
    dies at its mode's point:

      * `die_after_call` — on `worker._connect`; the n-th wire call dies
        (exit 29) after its bytes left and before its answer is recorded;
      * `die_before_fence` — the watch dies (exit 41) before the statement
        carrying `SET state = 'executed'` is sent: the item stays `claimed`;
      * `die_before_dispatch_commit` — the watch dies (exit 31, the races
        module's own) before the COMMIT of the transaction that moved the
        notice to `dispatching`: the item `executed`, the notice `approved`,
        no row minted.

    A child that does not die returns 0, which its witness refuses."""
    args = json.loads(spec)
    mode, dsn, tenant = args["mode"], args["dsn"], args["tenant"]
    if mode == "die_after_call":
        conn = worker._connect(dsn, tenant)
        wire = DurableWire(args["path"], die_after=args["n"])
    elif mode == "die_before_fence":
        def fence(text):
            if FENCE in text:
                os._exit(41)
        conn = races.cutc_watch(dsn, tenant, before_statement=fence)
        wire = DurableWire(args["path"])
    elif mode == "die_before_dispatch_commit":
        conn = races.cutc_watch(dsn, tenant, at_commit=lambda seen: (
            "exit" if any("SET state = 'dispatching'" in s for s in seen)
            else None))
        wire = DurableWire(args["path"])
    else:
        raise ValueError(f"no send-crash child mode {mode!r}")
    worker.beat(conn, tenant_id=tenant, adapter=wire,
                claimant="fictional-child")
    return 0


class SendCrashRecovery(unittest.TestCase):
    """G-A10-a: a send a worker's crash interrupted is recovered once and
    never twice (plan v3 §1; its §5 is this class, witness by witness).

    BORROWED WHOLE, never re-typed and never inherited (journey 4's
    pattern): the living loop's campus — its `setUpClass` builds this class
    its own database with `start_db()` — its seams, its reads and its
    skeptic; and the races module's bounded wait.

    **THE ORDER IS PART OF THE WITNESS, SO IT IS NAMED.** The class shares
    one campus, and before the build three witnesses leave what nothing can
    yet end: W1 and I-2 a `dispatching` notice with a `sending` row, I-1 a
    dead claimant's `claimed` item. Each witness's cleanup ends what it can
    through incumbent doors (`_end_own`); a `claimed` item has no incumbent
    exit — the reaper IS its exit — so I-1 is NAMED to sort LAST (the loader
    sorts by name, lower case after upper), as `test_living_loop.py`'s U11i
    is named to sort after D-7. Every witness then meets a quiet campus, and
    every red is its own.
    """
    # ponytail: the order rides the loader's alphabetical sort; a campus per
    # witness (a `start_db()` per test) if that ever stops holding.

    setUpClass = loop.LivingLoop.__dict__["setUpClass"]
    tearDownClass = loop.LivingLoop.__dict__["tearDownClass"]
    setUp = loop.LivingLoop.setUp
    _close_the_circuit = loop.LivingLoop._close_the_circuit
    _understanding = loop.LivingLoop._understanding
    _beat = loop.LivingLoop._beat
    _report = loop.LivingLoop._report
    _notice_of = loop.LivingLoop._notice_of
    _rows = loop.LivingLoop._rows
    _sign_in = loop.LivingLoop._sign_in
    _authority = loop.LivingLoop._authority
    _one_authority = loop.LivingLoop._one_authority
    _skeptic = loop.LivingLoop._skeptic
    _until = races.GovernedHandoffCutCConcurrency._until

    # ── the frame every witness opens and closes with ────────────────────
    def _begin(self):
        """Register `_end_own` FIRST, so it runs LAST — after every release,
        join and close — then read that the campus is quiet."""
        self._mine = []
        self.addCleanup(self._end_own)
        self.assertEqual(
            self._quiet(), {shape: 0 for shape in QUIET},
            "precondition: the campus is not quiet — a strand another "
            "witness left would be reset, claimed or swept by this one's "
            "beats, and its counts would not be its own")

    def _quiet(self):
        out = {}
        with self.conn.cursor() as cur:
            for shape, sql in QUIET.items():
                cur.execute(sql, {"t": loop.T1})
                out[shape] = cur.fetchone()[0]
        return out

    def _end_own(self):
        """The witness's own leftovers, ended through incumbent doors so the
        next witness meets a quiet campus: a `sending` row by the incumbent
        sweep (every thread and child of this witness has ended by now, so
        no live wire call can be stolen), a `dispatching` notice by the
        incumbent resume, an `approved` one through the console's withdraw
        route (plan v3 §5). Before the build W1 and I-2 need the first two;
        after it they find nothing to do. A notice these doors cannot end
        stays, and the next witness's precondition names it."""
        # ponytail: `mark_ambiguous` sweeps the whole campus at 0 s; a
        # per-notice sweep if the incumbent ever grows one.
        mine = [str(n) for n in self._mine if n]
        if not mine:
            return
        if self._scalar(
                "SELECT count(*) FROM spine.delivery_projections WHERE "
                "tenant_id = %s AND state = 'sending' AND "
                "notice_id::text = ANY(%s)", (loop.T1, mine)):
            mark_ambiguous(self.conn, tenant_id=loop.T1, older_than_seconds=0)
        signed = False
        for notice in mine:
            state = self._notice_state(notice)
            if state == "dispatching":
                try:
                    resume_send(self.conn, tenant_id=loop.T1,
                                notice_id=notice, adapter=loop.FakeWire())
                except (EpochStale, ValueError):
                    pass     # it stays; the next precondition names it
            elif state == "approved":
                if not signed:
                    self._sign_in()
                    signed = True
                self.assertEqual(self._withdraw(notice), 200,
                                 f"cleanup could not withdraw {notice}")

    # ── acts, each through its route or its beat ─────────────────────────
    def _admitted(self, text):
        """`_report`, once the campus's ratified admission window has room.

        The class posts 21 reports and the damper admits 20 unverified ones
        a minute (`damper.ADMISSION`); a red run can finish fast enough to
        meet that cap, and an overflowed report is not a card. So this reads
        the damper's own `headroom` and waits only while the window is
        full — until the oldest report ages out on the database clock."""
        from packages.spine.api.app import MEMBER_WEB_CHANNEL
        self._until(lambda: headroom(
            self.conn, tenant_id=loop.T1,
            source_channel=MEMBER_WEB_CHANNEL) > 0,
            90, "the campus's admission window had room for a report")
        return self._report(text)

    def _drafted(self, card):
        """The notice the last beat drafted for `card`, remembered as this
        witness's own."""
        got = self._notice_of(card)
        notice = got[0] if got else None
        self._mine.append(notice)
        return notice

    def _approved_notice(self, text):
        card = self._admitted(text)
        self._beat()
        notice = self._drafted(card)
        self._approve(notice)
        return notice

    def _approve(self, notice):
        self._sign_in()
        r = self.client.post(f"/api/console/notices/{notice}/approve",
                             json={"reason": "the hall must be told"})
        self.assertEqual(r.status_code, 200, r.text)

    def _withdraw(self, notice):
        return self.client.post(
            f"/api/console/notices/{notice}/withdraw",
            json={"reason": "a fictional strand the witness ends by hand"}
        ).status_code

    def _ledger(self, card, literal):
        r = self.client.get(f"/api/console/cards/{card}/ledger")
        self.assertEqual(r.status_code, 200, r.text)
        return [e["event_id"] for e in r.json()["entries"]
                if e["literal"] == literal]

    def _correct(self, card, notice):
        """The incumbent route recipe (`test_living_loop.py`'s
        EXPIRED_APOLOGY witness): a named human names Okafor as harmed by
        this card's approved notice. A beat must seal it."""
        self._sign_in()
        r = self.client.post(
            f"/api/console/cards/{card}/corrections",
            json={"reason": "the notice sent residents to a locked bay",
                  "corrects_event_id": (self._ledger(
                      card, "notice.approved") or [None])[0],
                  "corrects_notice_id": notice,
                  "harmed_recipients": [loop.OKAFOR]})
        self.assertEqual(r.status_code, 200, r.text)

    def _confess(self, card):
        """The same recipe's confession, with a FUTURE expiry; it arms its
        own rail item. Returns the confession's notice."""
        self._sign_in()
        r = self.client.post(
            f"/api/console/cards/{card}/confessions",
            json={"correction_event_id": (self._ledger(
                      card, "correction.issued") or [None])[-1],
                  "expiry": (datetime.now(timezone.utc)
                             + timedelta(days=2)).isoformat()})
        self.assertEqual(r.status_code, 200, r.text)
        notice = (self._notice_of(card, harm=True) or (None,))[0]
        self._mine.append(notice)
        return notice

    def _child(self, mode, path, n=None):
        """One crash child to its death; `subprocess.run` reaps it, and a
        timeout kills it, reaps it and fails."""
        spec = json.dumps({"mode": mode, "tenant": loop.T1, "path": path,
                           "n": n,
                           "dsn": os.environ["SPINE_DATABASE_URL"]})
        try:
            return subprocess.run(
                [sys.executable, "-B", "-c", SENDCRASH_CHILD, spec],
                cwd=db_util.REPO, capture_output=True, text=True,
                timeout=120)
        except subprocess.TimeoutExpired as exc:
            self.fail(f"bound reached: the {mode} child did not end in "
                      f"120 s ({exc})")

    def _wire_file(self):
        """The durable wire's file, created EMPTY before any child runs."""
        d = tempfile.mkdtemp(prefix="libration-sendcrash-")
        self.addCleanup(shutil.rmtree, d, True)
        path = os.path.join(d, "wire.log")
        open(path, "w", encoding="utf-8").close()
        return path

    def _wired(self, path):
        """The durable file's lines, each mapped by SQL to its (recipient,
        notice), sorted; an id the campus does not hold maps to itself,
        never to an error."""
        ids = pathlib.Path(path).read_text(encoding="utf-8").split()
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT delivery_id::text, recipient_ref, notice_id::text "
                "FROM spine.delivery_projections WHERE tenant_id = %s AND "
                "delivery_id::text = ANY(%s)", (loop.T1, ids))
            known = {d: (r, n) for d, r, n in cur.fetchall()}
        return sorted(known.get(i, (f"unknown delivery {i}", "")) for i in ids)

    def _token(self, notice, revoked):
        """A `case` token on the notice's approval (`test_epoch_hold.py`'s
        fixture), revoked at once when asked."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approval_tokens (tenant_id, approval_id, "
                "kind, digest) SELECT tenant_id, approval_id, 'case', %s "
                "FROM spine.notices WHERE tenant_id = %s AND "
                "notice_id::text = %s RETURNING token_id",
                (b"fictional-send-crash-token", loop.T1, str(notice)))
            row = cur.fetchone()
            self.assertIsNotNone(row, f"construction: no approval to "
                                      f"tokenise on {notice}")
            if revoked:
                cur.execute("UPDATE spine.approval_tokens SET revoked_at = "
                            "now() WHERE tenant_id = %s AND token_id = %s",
                            (loop.T1, row[0]))

    def _expired_by_hand(self, notice):
        """A past expiry written by SQL (`test_living_loop.py`'s precedent),
        only on an `approved` notice already on the rail — S6 after its
        strand formed, Q while its item waits `pending`."""
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET expiry = now() - interval "
                        "'1 hour' WHERE tenant_id = %s AND notice_id::text = "
                        "%s AND state = 'approved'", (loop.T1, str(notice)))
            self.assertEqual(cur.rowcount, 1, "construction: the notice is "
                                              "not approved")

    # ── the watch, the threads, the waits ────────────────────────────────
    def _watch(self, **hooks):
        conn = races.cutc_watch(os.environ["SPINE_DATABASE_URL"], loop.T1,
                                **hooks)
        self.addCleanup(conn.close)
        return conn

    def _worker_conn(self):
        conn = worker._connect(os.environ["SPINE_DATABASE_URL"], loop.T1)
        self.addCleanup(conn.close)
        return conn

    def _daemon(self, name, conn, wire, results):
        """An UNSTARTED daemon thread running one real beat as claimant
        `fictional-<name>`; its report, or what it raised, lands in
        `results[name]`. Unstarted, so its bounded join can be registered
        before any release."""
        def run():
            try:
                results[name] = worker.beat(
                    conn, tenant_id=loop.T1, adapter=wire,
                    claimant=f"fictional-{name}", now=loop.NOW)
            except Exception as exc:  # noqa: BLE001 — asserted, never lost
                results[name] = {"raised": f"{type(exc).__name__}: {exc}"}
        return threading.Thread(target=run, daemon=True,
                                name=f"fictional-sendcrash-{name}")

    def _joined(self, thread, bound=60):
        """The bounded join a cleanup runs; a thread never started has
        nothing to join."""
        if thread.ident is None:
            return
        thread.join(bound)
        self.assertFalse(thread.is_alive(), f"bound reached: {thread.name} "
                                            f"did not end within {bound} s")

    @staticmethod
    def _pause_once():
        """A pause point: `hold()` sets `paused` and waits on `release` the
        first time it is reached, and passes through after that."""
        paused, release = threading.Event(), threading.Event()

        def hold():
            if not paused.is_set():
                paused.set()
                release.wait()
        return paused, release, hold

    def _claimant(self, name, results, wire, *, hold_at_notice_move=False):
        """Worker X on the watch: it arms and claims its notice, passes the
        fence, and pauses at the next BEGIN — its dispatch transaction's —
        holding nothing (autocommit reads only since the fence). With
        `hold_at_notice_move` it pauses again before the statement carrying
        `UPDATE spine.notices SET state = 'dispatching'`: after the build it
        then HOLDS its item, the claimant's lock being the dispatch
        transaction's first statement. The thread is returned unstarted."""
        fenced = threading.Event()
        at_begin, begin_release, begin_hold = self._pause_once()
        at_move, move_release, move_hold = self._pause_once()

        def statement(text):
            if FENCE in text:
                fenced.set()
            elif hold_at_notice_move and NOTICE_MOVE in text:
                move_hold()
        conn = self._watch(before_statement=statement,
                           before_begin=lambda: (
                               begin_hold() if fenced.is_set() else None))
        return SimpleNamespace(
            thread=self._daemon(name, conn, wire, results),
            pid=conn.info.backend_pid,
            at_begin=at_begin, begin_release=begin_release,
            at_move=at_move, move_release=move_release)

    def _blocked(self, pid):
        """Read from the database, never inferred from a clock: is this
        backend waiting on a lock right now?"""
        return self._scalar("SELECT wait_event_type = 'Lock' FROM "
                            "pg_stat_activity WHERE pid = %s", (pid,)) is True

    # ── reads ────────────────────────────────────────────────────────────
    def _scalar(self, sql, params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            row = cur.fetchone()
        return row[0] if row else None

    def _notice_state(self, notice):
        return self._scalar("SELECT state FROM spine.notices WHERE "
                            "tenant_id = %s AND notice_id::text = %s",
                            (loop.T1, str(notice)))

    def _item(self, notice):
        """`(outbox_id, state, claimant, attempt_count)` of the notice's
        rail item — four Nones when it has none, so a read FAILS rather
        than errors."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT outbox_id::text, state, claimant, attempt_count "
                "FROM spine.outbox WHERE tenant_id = %s AND "
                "side_effect_type = 'notice.dispatch' AND "
                "payload_ref->>'notice_id' = %s", (loop.T1, str(notice)))
            return cur.fetchone() or (None, None, None, None)

    def _rail(self, notice):
        """`(state, attempt_count)` of the notice's rail item."""
        item = self._item(notice)
        return item[1], item[3]

    def _states(self, notice):
        return {m: s for m, (s, _) in self._rows(notice).items()}

    def _delivery(self, notice, member):
        return self._scalar(
            "SELECT delivery_id::text FROM spine.delivery_projections WHERE "
            "tenant_id = %s AND notice_id::text = %s AND recipient_ref = %s "
            "AND channel = 'sms'", (loop.T1, str(notice), member))

    def _row_count(self, notice):
        return self._scalar(
            "SELECT count(*) FROM spine.delivery_projections WHERE "
            "tenant_id = %s AND notice_id::text = %s", (loop.T1, str(notice)))

    def _age_lease(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.outbox SET lease_expires_at = now() - "
                        "interval '10 minutes' WHERE tenant_id = %s AND "
                        "side_effect_type = 'notice.dispatch' AND "
                        "payload_ref->>'notice_id' = %s",
                        (loop.T1, str(notice)))
            self.assertEqual(cur.rowcount, 1, f"no lease to age on {notice}")

    @staticmethod
    def _recovered(out):
        """`out["dispatch"]["recovered"]`, by `.get` at every level: before
        the build the beat carries no such key and this reads `{}`."""
        return (out.get("dispatch", {}) or {}).get("recovered", {}) or {}

    @staticmethod
    def _refusals(out, outbox_id, key="refused"):
        """The sentences a beat's drain gave for one item under `key`:
        `refused` for an `EpochStale` (a refusal), `error` for anything else
        the drain caught (`worker._dispatch`)."""
        return [r[key] for r in
                (out.get("dispatch", {}) or {}).get("refused", []) or []
                if r.get("outbox_id") == outbox_id and key in r]

    # ═════════════════════════════════════════════════════════════════════
    # A5 — a failing recovery step leaves the drain running.
    # ═════════════════════════════════════════════════════════════════════
    def test_A5_a_FAILING_RECOVERY_STEP_leaves_the_DRAIN_running(self):
        """**A5.** FAILURE MODE: a recovery step's failure stops fresh sends
        — the database refuses the reaper once, and the approved notice
        behind it waits a beat, or for ever.

        CONSTRUCTION: one approved notice; ONE beat on the watch, whose
        `before_statement` raises `RuntimeError("fictional fault")` on the
        reaper's statement 0 — text carrying `make_interval(secs =>
        %(grace)s)` and not `o.outbox_id = %(o)s`.

        SURFACE: the fake wire; the notice by SQL; the beat's returned dict.

        SABOTAGE: let a step's exception propagate out of `_recover_sends`
        → "the notice was sent" is red.

        FIRST RED BEFORE THE BUILD: `reap: RuntimeError: fictional fault` in
        `errors["dispatch"]` — no statement 0 exists, so the hook never
        fires; the send itself happens today and holds."""
        self._begin()
        notice = self._approved_notice(
            "The Loop Hall laundry room lost power and the dryers stopped "
            "mid-cycle.")

        def fault(text):
            if GRACE in text and ONE_ITEM not in text:
                raise RuntimeError("fictional fault")
        wire = loop.FakeWire()
        out = worker.beat(self._watch(before_statement=fault),
                          tenant_id=loop.T1, adapter=wire,
                          claimant="fictional-a5", now=loop.NOW)
        self.assertEqual(sorted(wire.sent),
                         sorted(loop.EP[m] for m in REACHED),
                         f"the approved notice was not sent: {out}")
        self.assertEqual(self._notice_state(notice), "notice_active")
        self.assertIn(
            "reap: RuntimeError: fictional fault",
            out["errors"].get("dispatch", ""),
            f"the failing recovery step is not named in the beat's errors in "
            f"its `<step>: TypeName: sentence` form: {out['errors']}")
        self.assertIsNotNone(
            out.get("dispatch", {}).get("recovered"),
            "the beat dropped its recovery report when one step failed")

    # ═════════════════════════════════════════════════════════════════════
    # I-2 — two workers sweep one row once.
    # ═════════════════════════════════════════════════════════════════════
    def test_I_2_TWO_WORKERS_sweep_ONE_ROW_once(self):
        """**I-2.** FAILURE MODE: a second worker's sweep fails its beat or
        seals twice — two healthy workers find the same stale `sending` row.

        CONSTRUCTION: one beat whose wire raises `RuntimeError` on its first
        call (`test_send_worker.py`'s crash-schedule (iii) precedent) leaves
        Okafor's row `sending` (the release in the same beat carries Tam and
        Wren); its `updated_at` is aged by SQL. Worker A (the watch) pauses
        before its first statement carrying `UPDATE
        spine.delivery_projections SET state = %(to)s` — BEGIN sent, holding
        nothing. Once A has paused (or finished), worker B beats whole and is
        joined within 60 s; then A is released and joined within 60 s.

        SURFACE: `spine.event_staging`; both beats' returned dicts.

        SABOTAGE: remove the per-row `except EpochStale` in `mark_ambiguous`
        → A's beat names a `sweep:` error; "both beats have errors == {}" is
        red.

        FIRST RED BEFORE THE BUILD: exactly one staged `sending →
        outcome_ambiguous` for the row — 0, because no beat sweeps today (A
        never pauses, so the wait ends on "A finished")."""
        self._begin()
        notice = self._approved_notice(
            "The Loop Hall boiler tripped and the radiators on the north "
            "side are cold.")

        class DiesOnce:
            wire = "fake"
            calls = 0

            def send(self, *, endpoint, body, client_ref):
                DiesOnce.calls += 1
                if DiesOnce.calls == 1:
                    raise RuntimeError("fictional death between the wire "
                                       "and the record")
                return f"SM-{client_ref[:8]}"
        self._beat(wire=DiesOnce())
        self.assertEqual(self._states(notice),
                         {**SENT, loop.OKAFOR: "sending"},
                         "construction: one row stranded `sending`")
        row = self._delivery(notice, loop.OKAFOR)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET updated_at = "
                        "now() - interval '10 minutes' WHERE tenant_id = %s "
                        "AND delivery_id::text = %s AND state = 'sending'",
                        (loop.T1, row))
            self.assertEqual(cur.rowcount, 1, "no stale row to age")

        paused, release, hold = self._pause_once()
        a_conn = self._watch(before_statement=lambda text: (
            hold() if ROW_MOVE in text else None))
        results = {}
        a = self._daemon("a", a_conn, loop.FakeWire(), results)
        b = self._daemon("b", self._worker_conn(), loop.FakeWire(), results)
        self.addCleanup(self._joined, a)
        self.addCleanup(self._joined, b)
        self.addCleanup(release.set)
        a.start()
        self._until(lambda: paused.is_set() or not a.is_alive(), 60,
                    "worker A paused before its sweep's move, or finished")
        b.start()
        b.join(60)
        self.assertFalse(b.is_alive(), "bound reached: worker B did not end "
                                       "within 60 s")
        release.set()
        a.join(60)
        self.assertFalse(a.is_alive(), "bound reached: worker A did not end "
                                       "within 60 s")

        self.assertEqual(
            self._scalar(
                "SELECT count(*) FROM spine.event_staging WHERE "
                "tenant_id = %s AND literal = 'delivery.state_changed' AND "
                "payload->>'delivery_id' = %s AND payload->>'from' = "
                "'sending' AND payload->>'to' = 'outcome_ambiguous'",
                (loop.T1, row)), 1,
            "the stale row was not swept exactly once across two workers")
        self.assertEqual(
            (results.get("a", {}).get("errors"),
             results.get("b", {}).get("errors")), ({}, {}),
            f"a worker's beat failed on the other's sweep: {results}")
        rec_a = self._recovered(results.get("a", {}))
        rec_b = self._recovered(results.get("b", {}))
        self.assertEqual(
            rec_a.get("ambiguous", 0) + rec_b.get("ambiguous", 0), 1,
            f"the sweep counts do not sum to the one row moved: "
            f"{rec_a} {rec_b}")
        self.assertGreaterEqual(
            rec_a.get("contended", 0), 1,
            f"worker A lost the row's compare-and-swap and did not count "
            f"it: {rec_a}")

    # ═════════════════════════════════════════════════════════════════════
    # I-B1a..d — the item lock (plan v3 §1.3): both sides skip a locked
    # item, so nobody waits on the rail item, and a reset never lands over a
    # dispatched notice.
    # ═════════════════════════════════════════════════════════════════════
    def test_I_B1a_a_STALE_CLAIMANT_woken_after_a_RESET_MINTS_NOTHING(self):
        """**I-B1a.** FAILURE MODE: a claimant past its fence dispatches over
        an item the reaper already returned to `pending` — the rail reads
        `pending` over a dispatched notice, and the send can fly twice.

        CONSTRUCTION: X (the watch) flags the statement carrying `SET state =
        'executed'` and pauses at the next BEGIN, holding nothing; its lease
        is aged by SQL. Y (the watch) pauses before its first statement
        carrying `UPDATE spine.outbox SET state = 'claimed'`; the witness
        waits for Y paused, or finished (60 s). The precondition includes no
        `pending` item of an `approved` notice (door 4688 RECHECK A2), so
        Y's first claim can only be the reset item.

        SURFACE: the rail item and the notice by SQL; both fake wires; X's
        and Y's returned dicts.

        SABOTAGE: delete the claimant's lock statement → red at "the notice
        is `approved` with zero rows" (X dispatches over the `pending`
        item); never-twice stays green, held by the notice compare-and-swap.

        FIRST RED BEFORE THE BUILD: (1) `y_paused` — nothing returns X's item
        today, so Y has nothing to claim and finishes without pausing."""
        self._begin()
        notice = self._approved_notice(
            "The Loop Hall front doors will not unlock and the card readers "
            "are dark.")
        results, x_wire, y_wire = {}, loop.FakeWire(), loop.FakeWire()
        x = self._claimant("x", results, x_wire)
        y_paused, y_release, y_hold = self._pause_once()
        y = self._daemon("y", self._watch(before_statement=lambda text: (
            y_hold() if CLAIM in text else None)), y_wire, results)
        self.addCleanup(self._joined, x.thread)
        self.addCleanup(self._joined, y)
        self.addCleanup(x.begin_release.set)
        self.addCleanup(y_release.set)
        x.thread.start()
        self._until(lambda: x.at_begin.is_set() or not x.thread.is_alive(),
                    60, "X paused at the BEGIN after its fence")
        self.assertTrue(x.at_begin.is_set(), f"construction: X never reached "
                                             f"its dispatch BEGIN: {results}")
        item = self._item(notice)
        self.assertEqual(item[1:3], ("executed", "fictional-x"))
        self._age_lease(notice)
        y.start()
        self._until(lambda: y_paused.is_set() or not y.is_alive(), 60,
                    "Y paused before its claim, or finished")

        self.assertTrue(
            y_paused.is_set(),
            f"(1) Y never reached a claim: nothing returned the stale "
            f"claimant's item to re-validation: {results.get('y')}")
        self.assertEqual(self._item(notice)[1], "pending",
                         "(2) the reaper did not return the item")
        x.begin_release.set()
        x.thread.join(60)
        self.assertFalse(x.thread.is_alive(), "bound reached: X did not end")
        refused = self._refusals(results.get("x", {}), item[0])
        self.assertEqual(len(refused), 1, f"(3) X's drain did not name the "
                                          f"item once: {results.get('x')}")
        self.assertIn(MINTS_NOTHING, refused[0],
                      "(3) the stale claimant was not refused in PR-137's "
                      "words")
        self.assertIn(item[0], refused[0])
        self.assertEqual((self._notice_state(notice), self._row_count(notice)),
                         ("approved", 0),
                         "(3) the stale claimant minted over a `pending` item")
        y_release.set()
        y.join(60)
        self.assertFalse(y.is_alive(), "bound reached: Y did not end")
        self.assertEqual(sorted(x_wire.sent + y_wire.sent),
                         sorted(loop.EP[m] for m in REACHED),
                         "(4) across both wires a resident was not reached "
                         "exactly once")
        self.assertEqual(self._item(notice)[1:],
                         ("executed", "fictional-y", 1))
        self.assertEqual(self._notice_state(notice), "notice_active")

    def test_I_B1b_the_REAPER_never_WAITS_and_never_RESETS_a_HELD_item(self):
        """**I-B1b.** FAILURE MODES: a reset lands over a claimant holding its
        dispatch transaction; a healthy worker's beat waits on a stalled
        claimant's lock (door 4688's measured B1, cured by `SKIP LOCKED`).

        CONSTRUCTION: X pauses at the BEGIN after its fence; its lease is
        aged by SQL; X is released to a second pause before the statement
        carrying `UPDATE spine.notices SET state = 'dispatching'` — after the
        build X then HOLDS its item. Y runs a whole beat on
        `worker._connect` in a daemon thread WHILE X is still paused: the
        witness waits for Y's beat to return, or for Y's backend to read a
        lock wait in `pg_stat_activity` (60 s).

        SURFACE: Y's returned dict and its backend; the rail item and the
        rows by SQL; both fake wires.

        SABOTAGE (the only one — PR-137 A6 dropped the second): remove `SKIP
        LOCKED` from statement 1 → Y waits on X's lock and (1) is red; the
        cleanup releases X, then joins Y.

        FIRST RED BEFORE THE BUILD: (2) `recovered.contended >= 1` — Y's beat
        carries no `recovered` today, so the `.get` reads 0."""
        self._begin()
        notice = self._approved_notice(
            "Water is pooling under the Loop Hall stairwell from a burst "
            "pipe.")
        results, x_wire, y_wire = {}, loop.FakeWire(), loop.FakeWire()
        x = self._claimant("x", results, x_wire, hold_at_notice_move=True)
        y_conn = self._worker_conn()
        y_pid = y_conn.info.backend_pid
        y = self._daemon("y", y_conn, y_wire, results)
        self.addCleanup(self._joined, x.thread)
        self.addCleanup(self._joined, y)
        self.addCleanup(x.begin_release.set)
        self.addCleanup(x.move_release.set)
        x.thread.start()
        self._until(lambda: x.at_begin.is_set() or not x.thread.is_alive(),
                    60, "X paused at the BEGIN after its fence")
        self.assertTrue(x.at_begin.is_set(), f"construction: X never reached "
                                             f"its dispatch BEGIN: {results}")
        self._age_lease(notice)
        x.begin_release.set()
        self._until(lambda: x.at_move.is_set() or not x.thread.is_alive(),
                    60, "X paused before its notice move")
        self.assertTrue(x.at_move.is_set(), f"construction: X never reached "
                                            f"its notice move: {results}")
        y.start()
        self._until(lambda: not y.is_alive() or self._blocked(y_pid), 60,
                    "Y's beat returned, or Y waited on a lock")

        self.assertFalse(
            y.is_alive(),
            "(1) the reaper WAITED on a held item: the healthy worker's "
            "backend reads a lock wait while the claimant holds its dispatch "
            "transaction")
        recovered = self._recovered(results.get("y", {}))
        self.assertGreaterEqual(
            recovered.get("contended", 0), 1,
            f"(2) the reaper did not count the held item as contended: "
            f"{results.get('y')}")
        self.assertEqual(recovered.get("executed_strands"), 0,
                         f"(2) the reaper reset a held item: {recovered}")
        self.assertEqual(self._item(notice)[1:3], ("executed", "fictional-x"),
                         "(3) the held item was taken from its claimant")
        x.move_release.set()
        x.thread.join(60)
        self.assertFalse(x.thread.is_alive(), "bound reached: X did not end")
        self.assertEqual(self._states(notice), SENT,
                         "(4) the claimant's rows were not minted once")
        self.assertEqual(sorted(x_wire.sent),
                         sorted(loop.EP[m] for m in REACHED))
        self.assertEqual(y_wire.sent, [], "(4) the healthy worker sent it too")

    # **DECLARED, NOT WITNESSED — σ-B1-2** (plan v3 §1.3, in the tree's
    # convention of `dispatch.py`'s subsumption comments): statements 1 and 2
    # merged into one `… FOR UPDATE SKIP LOCKED` carrying the strand
    # predicate. Door 4688 MEASURED it wrong even while skipping — B6, "the
    # reset lands over the dispatched notice" (RECHECK-2-REPORT.md §C) — and
    # a product witness cannot place a commit between that one statement's
    # snapshot and its lock. The next witness holds the separate statement 2.
    def test_I_B1c_STATEMENT_2_spares_a_DISPATCHED_notice(self):
        """**I-B1c.** FAILURE MODE: a claimant commits between the reaper's
        statements 0 and 1, and the reset lands over the dispatched notice.

        CONSTRUCTION: X pauses at the BEGIN after its fence; its lease is
        aged by SQL. Y (the watch) flags the first statement carrying
        `make_interval(secs => %(grace)s)` (statement 0) and pauses at the
        next BEGIN — the per-item transaction — holding nothing. Once Y has
        paused, X is released and its WHOLE beat joined (60 s) before Y is
        released (PR-137 A7), then Y is joined (60 s).

        SURFACE: the rail item and the notice by SQL; both fake wires; Y's
        returned dict.

        SABOTAGE (σ-B1-3): drop statement 2 → the reset lands, and (2) is red
        (door 4688's B5s).

        FIRST RED BEFORE THE BUILD: (1) `y_paused` — the text keyed on exists
        only in the new code (the claim and the sweep spell `%s`)."""
        self._begin()
        notice = self._approved_notice(
            "The Loop Hall elevator is stuck between floors and its alarm "
            "keeps ringing.")
        results, x_wire, y_wire = {}, loop.FakeWire(), loop.FakeWire()
        x = self._claimant("x", results, x_wire)
        listed = threading.Event()
        y_paused, y_release, y_hold = self._pause_once()

        def y_statement(text):
            if GRACE in text:
                listed.set()
        y = self._daemon("y", self._watch(
            before_statement=y_statement,
            before_begin=lambda: y_hold() if listed.is_set() else None),
            y_wire, results)
        self.addCleanup(self._joined, x.thread)
        self.addCleanup(self._joined, y)
        self.addCleanup(x.begin_release.set)
        self.addCleanup(y_release.set)
        x.thread.start()
        self._until(lambda: x.at_begin.is_set() or not x.thread.is_alive(),
                    60, "X paused at the BEGIN after its fence")
        self.assertTrue(x.at_begin.is_set(), f"construction: X never reached "
                                             f"its dispatch BEGIN: {results}")
        self._age_lease(notice)
        y.start()
        self._until(lambda: y_paused.is_set() or not y.is_alive(), 60,
                    "Y paused at its per-item BEGIN, or finished")

        self.assertTrue(
            y_paused.is_set(),
            f"(1) Y never listed the item and opened its per-item "
            f"transaction: {results.get('y')}")
        x.begin_release.set()
        x.thread.join(60)
        self.assertFalse(x.thread.is_alive(),
                         "bound reached: X's whole beat did not end")
        y_release.set()
        y.join(60)
        self.assertFalse(y.is_alive(), "bound reached: Y did not end")
        self.assertEqual(
            self._item(notice)[1:], ("executed", "fictional-x", 0),
            "(2) the reset landed over the dispatched notice")
        self.assertIn(self._notice_state(notice),
                      ("dispatching", "notice_active"), "(3)")
        self.assertEqual(sorted(x_wire.sent),
                         sorted(loop.EP[m] for m in REACHED), "(4)")
        self.assertEqual(y_wire.sent, [], "(4) the reaper's beat re-sent it")
        recovered = self._recovered(results.get("y", {}))
        self.assertEqual(recovered.get("executed_strands"), 0,
                         f"(5) {recovered}")
        self.assertGreaterEqual(recovered.get("contended", 0), 1,
                                f"(5) {recovered}")

    def test_I_B1d_the_CLAIMANT_never_WAITS(self):
        """**I-B1d.** FAILURE MODE: a claimant waits without bound on a
        reaper that holds its item.

        CONSTRUCTION: X pauses at the BEGIN after its fence; its lease is
        aged by SQL (PR-137 A5: or Y's statement 0 never lists it). Y (the
        watch) pauses before its statement 2 — the first statement carrying
        both `o.outbox_id = %(o)s` and `make_interval(secs => %(grace)s)` —
        so Y HOLDS the item. Once Y has paused, X is released into its
        dispatch transaction; the witness waits for X's beat to return, or
        for X's backend to read a lock wait in `pg_stat_activity` (60 s),
        WHILE Y is still paused.

        SURFACE: X's returned dict and its backend; the rail item, the
        notice and the rows by SQL; both fake wires; Y's returned dict.

        SABOTAGE: remove `SKIP LOCKED` from the claimant's lock → X waits
        and (2) is red; the cleanup releases Y, then joins X.

        FIRST RED BEFORE THE BUILD: (1) `y_paused` — Y never pauses today."""
        self._begin()
        notice = self._approved_notice(
            "The Loop Hall kitchen smoke detector is sounding with no smoke "
            "anywhere.")
        results, x_wire, y_wire = {}, loop.FakeWire(), loop.FakeWire()
        x = self._claimant("x", results, x_wire)
        y_paused, y_release, y_hold = self._pause_once()
        y = self._daemon("y", self._watch(before_statement=lambda text: (
            y_hold() if ONE_ITEM in text and GRACE in text else None)),
            y_wire, results)
        self.addCleanup(self._joined, x.thread)
        self.addCleanup(self._joined, y)
        self.addCleanup(x.begin_release.set)
        self.addCleanup(y_release.set)
        x.thread.start()
        self._until(lambda: x.at_begin.is_set() or not x.thread.is_alive(),
                    60, "X paused at the BEGIN after its fence")
        self.assertTrue(x.at_begin.is_set(), f"construction: X never reached "
                                             f"its dispatch BEGIN: {results}")
        item = self._item(notice)
        self._age_lease(notice)
        y.start()
        self._until(lambda: y_paused.is_set() or not y.is_alive(), 60,
                    "Y paused holding the item, or finished")

        self.assertTrue(
            y_paused.is_set(),
            f"(1) Y never reached its statement 2 holding the item: "
            f"{results.get('y')}")
        x.begin_release.set()
        self._until(lambda: not x.thread.is_alive() or self._blocked(x.pid),
                    60, "X's beat returned, or X waited on a lock")
        self.assertFalse(
            x.thread.is_alive(),
            "(2) the claimant WAITED on the reaper's lock: its backend reads "
            "a lock wait while the reaper holds the item")
        refused = self._refusals(results.get("x", {}), item[0])
        self.assertEqual(len(refused), 1, f"(3) X's drain did not name the "
                                          f"item once: {results.get('x')}")
        self.assertIn(MINTS_NOTHING, refused[0],
                      "(3) the claimant was not refused in PR-137's words")
        self.assertIn(item[0], refused[0])
        self.assertEqual((self._notice_state(notice), self._row_count(notice)),
                         ("approved", 0),
                         "(4) the claimant minted under the reaper's lock")
        y_release.set()
        y.join(60)
        self.assertFalse(y.is_alive(), "bound reached: Y did not end")
        self.assertEqual(self._item(notice)[1:],
                         ("executed", "fictional-y", 1),
                         "(5) the reaper's own drain did not send the reset "
                         "item in the same beat")
        self.assertEqual(self._recovered(results.get("y", {})).get(
            "executed_strands"), 1, f"(5) {results.get('y')}")
        self.assertEqual(sorted(y_wire.sent),
                         sorted(loop.EP[m] for m in REACHED), "(5)")
        self.assertEqual(x_wire.sent, [], "(5) the refused claimant sent")

    # ═════════════════════════════════════════════════════════════════════
    # I-B2 — the guard between the reaper and every past send.
    # ═════════════════════════════════════════════════════════════════════
    # **DECLARED SUBSUMED, NOT WITNESSED** (plan v3 §1.3, in `dispatch.py`'s
    # convention): `_EXECUTED_STRAND`'s ROWS leg ALONE — the one writer of
    # `'approved'` moves only from `draft` or `pending_approval`, so a notice
    # the notice leg admits has no row; its sabotage survives and is said to
    # — and the constant's own `o.state = 'executed'`, subsumed by statement
    # 1's state leg. The notice and rows legs dropped TOGETHER are witnessed
    # below (D1–D3).
    def test_I_B2_the_GUARD_spares_EVERY_PAST_SEND(self):
        """**I-B2.** FAILURE MODE: the reset takes an item it must spare.
        Every notice ever sent rests `executed` with a long-expired lease,
        so this guard is all that stands between the reaper and every past
        send; the witness is a population.

        CONSTRUCTION, in order: eight reports and one beat draft D1–D3 and
        S1–S5 (`worker.CARDS_PER_BEAT` is 10). D1–D3 are approved and a beat
        sends them. S6 is a CONFESSION by the incumbent route recipe
        (`test_living_loop.py`'s EXPIRED_APOLOGY witness): D1's
        `notice.approved` read from the ledger, a correction naming Okafor, a
        beat that seals it, the confession with a future expiry, which arms
        S6. S1–S5 are approved. One beat on the watch raises
        `RuntimeError("fictional fault before the notice move")` on the
        statement carrying `UPDATE spine.notices SET state = 'dispatching'`:
        S1–S6 become strands (`executed`, `approved`, no row, attempt 0).
        Then: S1 withdrawn through the route; S3 given a `case` token,
        revoked; S5 a token revoked and then a new live one (0064's partial
        index admits it); S6's expiry written into the past by SQL AFTER its
        strand formed (in production only a confession is `approved` with an
        expiry). The leases of D1–D3, S1, S2, S3, S5 and S6 are aged by SQL;
        S4's is left fresh. One beat, on the durable wire.

        SURFACE: rows and rail items by SQL; the durable file; the beat's
        returned dict.

        SABOTAGES, one per assertion class (plan v3): drop `n.state =
        'approved'` → S1 red; drop the notice and rows legs → D1–D3 red; drop
        the lease leg → S4 red; drop the revocation clause → S3 red (it
        flies); drop the clause's "no live token" half → S5 red; drop the
        expiry clause → S6 red (reset, then refused at the claim, attempt 1).

        FIRST RED BEFORE THE BUILD: S2 re-sent — its rows exist, each
        recipient once. Nothing resets a strand today: 0 rows, by SQL."""
        self._begin()
        cards = [self._admitted(text) for text in (
            "The Loop Hall east corridor lights are flickering and then going "
            "dark.",
            "The Loop Hall mailroom door is jammed and packages are piling "
            "up.",
            "The Loop Hall study lounge heater is blowing cold air all night.",
            "The Loop Hall bike room gate lock is broken and swinging open.",
            "The Loop Hall third floor bathroom sink is leaking onto the "
            "tiles.",
            "The Loop Hall courtyard sprinklers are running across the "
            "walkway.",
            "The Loop Hall vending machines are dark and the fridge is warm.",
            "The Loop Hall west entrance ramp railing has come loose.")]
        self._beat()
        d1, d2, d3, s1, s2, s3, s4, s5 = (self._drafted(c) for c in cards)
        for notice in (d1, d2, d3):
            self._approve(notice)
        self._beat(wire=loop.FakeWire())
        self.assertEqual([self._notice_state(n) for n in (d1, d2, d3)],
                         ["notice_active"] * 3,
                         "construction: D1–D3 were not sent")
        self._correct(cards[0], d1)
        self._beat(wire=loop.FakeWire())                  # seals the naming
        s6 = self._confess(cards[0])
        for notice in (s1, s2, s3, s4, s5):
            self._approve(notice)

        def fault(text):
            if NOTICE_MOVE in text:
                raise RuntimeError("fictional fault before the notice move")
        worker.beat(self._watch(before_statement=fault), tenant_id=loop.T1,
                    adapter=loop.FakeWire(), claimant="fictional-faulted",
                    now=loop.NOW)
        strands = {"S1": s1, "S2": s2, "S3": s3, "S4": s4, "S5": s5, "S6": s6}
        self.assertEqual(
            {k: (*self._rail(n), self._notice_state(n), self._row_count(n))
             for k, n in strands.items()},
            {k: ("executed", 0, "approved", 0) for k in strands},
            "construction: the six strands did not form")

        self._sign_in()
        self.assertEqual(self._withdraw(s1), 200, "construction: S1")
        self._token(s3, revoked=True)
        self._token(s5, revoked=True)
        self._token(s5, revoked=False)
        self._expired_by_hand(s6)
        for notice in (d1, d2, d3, s1, s2, s3, s5, s6):
            self._age_lease(notice)
        spared = {"D1": d1, "D2": d2, "D3": d3, "S1": s1, "S3": s3,
                  "S4": s4, "S6": s6}
        rows_before = {k: self._row_count(n) for k, n in spared.items()}
        path = self._wire_file()
        out = self._beat(wire=DurableWire(path))

        self.assertEqual(self._states(s2), SENT,
                         "S2 — an approved strand with no row, no expiry and "
                         "no revocation — was not re-sent")
        self.assertEqual(self._rail(s2), ("executed", 1), "S2")
        self.assertEqual(self._states(s5), SENT,
                         "S5 — a rotated token, revoked and re-issued live — "
                         "was not re-sent")
        self.assertEqual(self._rail(s5), ("executed", 1), "S5")
        self.assertEqual(
            {k: (*self._rail(n), self._row_count(n))
             for k, n in spared.items()},
            {k: ("executed", 0, rows_before[k]) for k in spared},
            "a send the guard must spare was reset: a past send (D1–D3), a "
            "withdrawn one (S1), a revoked one (S3), a fresh lease (S4) or an "
            "expired approval (S6)")
        self.assertEqual(self._recovered(out).get("executed_strands"), 2,
                         f"{self._recovered(out)}")
        self.assertEqual(self._wired(path),
                         sorted([(m, s2) for m in REACHED]
                                + [(m, s5) for m in REACHED]),
                         "the wire carried something other than S2 and S5, "
                         "each resident once")

    # ═════════════════════════════════════════════════════════════════════
    # I-R — the read.
    # ═════════════════════════════════════════════════════════════════════
    def _newer_snapshot(self, card):
        """A newer ordinary-lineage snapshot of the card under the same
        release (`test_notify_dispatch.py`'s fixture, a small count): the
        fence then refuses the approval every beat and `_release` counts."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, "
                "criteria_version, graph_release_ref, memberships_digest, "
                "threshold_versions, recipient_count) VALUES "
                "(%s,%s,'criteria/v1',%s,%s,'{}',3)",
                (loop.T1, card, loop.RELEASE, bytes(range(31, -1, -1))))

    def _clock(self, value):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET timezone = %s "
                        "WHERE tenant_id = %s", (value, loop.T1))

    def test_I_R_the_READ_shows_what_only_a_HUMAN_can_end(self):
        """**I-R.** FAILURE MODES: a send retried past the threshold, or an
        approved send past its own expiry, is shown nowhere; the read lists
        a draft's live arm.

        CONSTRUCTION, in this order (door 4688 RECHECK A8): report E and
        beat with urgency `routine`; reports D, P and C and one beat; the
        campus clock set NULL (`test_cascade_wire.py`'s idiom; restored in
        cleanup); D and E approved. b3 sends D, while E raises "no configured
        timezone" after its fence and rests `executed`, attempt 0. D's
        approval is corrected through the route; P and C approved; newer
        ordinary-lineage snapshots inserted for P's and C's cards. E's lease
        aged; b4 (the correction folds). A confession on D's card with a
        future expiry → Q, whose expiry is then written into the past by
        SQL; E's lease aged; b5 (Q refused at the claim, EXPIRED, attempt 0).
        E's lease aged; b6. C retouched to `pending_approval`
        (`test_terminal_organ.py`'s `reassess.py` retouch).

        SURFACE: rail items by SQL; `GET /api/console/rail`'s JSON; the
        withdraw route.

        SABOTAGES, one per assertion class (plan v3): drop `executed` from
        the read's rail states → E red; drop its expiry arm → Q red; drop
        `n.state = 'approved'` → C red.

        FIRST RED BEFORE THE BUILD: after b4, E's attempt_count is 1 — 0
        today, by SQL: nothing resets E's strand."""
        self._begin()
        e_card = self._admitted("The Loop Hall parking lot lamps are out "
                                "along the north row.")
        self._beat(urgency="routine")
        n_e = self._drafted(e_card)
        d_card, p_card, c_card = (self._admitted(text) for text in (
            "The Loop Hall main breaker tripped and every room on the second "
            "floor is dark.",
            "The Loop Hall hot water is out in every shower on the ground "
            "floor.",
            "The Loop Hall fire door on the landing will not latch shut."))
        self._beat()
        n_d, n_p, n_c = (self._drafted(c) for c in (d_card, p_card, c_card))
        clock = self._scalar("SELECT timezone FROM spine.tenants WHERE "
                             "tenant_id = %s", (loop.T1,))
        self._clock(None)
        self.addCleanup(self._clock, clock)
        self._approve(n_d)
        self._approve(n_e)
        b3 = self._beat(wire=loop.FakeWire())
        self.assertEqual(self._notice_state(n_d), "notice_active",
                         "construction: D was not sent")
        self.assertEqual((*self._rail(n_e), self._notice_state(n_e),
                          self._row_count(n_e)),
                         ("executed", 0, "approved", 0),
                         "construction: E did not strand after its fence")
        self.assertIn("timezone",
                      " ".join(self._refusals(b3, self._item(n_e)[0],
                                              key="error")),
                      f"construction: E's post-fence refusal: "
                      f"{b3.get('dispatch')}")
        self._correct(d_card, n_d)
        self._approve(n_p)
        self._approve(n_c)
        self._newer_snapshot(p_card)
        self._newer_snapshot(c_card)
        self._age_lease(n_e)
        self._beat(wire=loop.FakeWire())                              # b4

        self.assertEqual(self._rail(n_e), ("executed", 1),
                         "after b4: E's strand was not reset and re-fenced")
        self.assertEqual({"P": self._rail(n_p), "C": self._rail(n_c)},
                         {"P": ("pending", 1), "C": ("pending", 1)})
        n_q = self._confess(d_card)
        self._expired_by_hand(n_q)
        self._age_lease(n_e)
        b5 = self._beat(wire=loop.FakeWire())
        self.assertEqual(
            {k: self._rail(n) for k, n in
             (("E", n_e), ("P", n_p), ("C", n_c), ("Q", n_q))},
            {"E": ("executed", 2), "P": ("pending", 2), "C": ("pending", 2),
             "Q": ("pending", 0)}, "after b5")
        self.assertIn("EXPIRED",
                      " ".join(self._refusals(b5, self._item(n_q)[0])),
                      "b5: Q was not refused at the claim as EXPIRED")
        self._age_lease(n_e)
        self._beat(wire=loop.FakeWire())                              # b6
        self.assertEqual(
            {k: self._rail(n) for k, n in
             (("E", n_e), ("P", n_p), ("C", n_c))},
            {"E": ("executed", 3), "P": ("pending", 3), "C": ("pending", 3)},
            "after b6")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'pending_approval', "
                        "approval_id = NULL WHERE tenant_id = %s AND "
                        "notice_id::text = %s AND state = 'approved'",
                        (loop.T1, n_c))
            self.assertEqual(cur.rowcount, 1, "construction: C's retouch")

        self._sign_in()
        r = self.client.get("/api/console/rail")
        self.assertEqual(r.status_code, 200, r.text)
        listed = {x.get("notice_id"): x for x in r.json().get("refused", [])}
        self.assertEqual(
            {n: (x.get("rail_state"), x.get("attempt_count"), x.get("expired"))
             for n, x in listed.items()},
            {n_p: ("pending", 3, False), n_e: ("executed", 3, False),
             n_q: ("pending", 0, True)},
            "the read does not list exactly P (retried), E (retried, "
            "executed) and Q (expired) — and never C, a draft's live arm")
        for notice, card in ((n_p, p_card), (n_e, e_card), (n_q, d_card)):
            self.assertEqual(set(listed[notice]), RAIL_REFUSED)
            self.assertEqual(
                (listed[notice]["outbox_id"], listed[notice]["card_id"],
                 listed[notice]["notice_state"]),
                (self._item(notice)[0], card, "approved"))
        for notice in (n_p, n_e, n_q):
            self.assertEqual(self._withdraw(notice), 200)
        r = self.client.get("/api/console/rail")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(
            {n_p, n_e, n_q} & {x.get("notice_id")
                               for x in r.json().get("refused", [])},
            set(), "a send a human withdrew is still listed as refused")

    # ═════════════════════════════════════════════════════════════════════
    # W1 — end to end.
    # ═════════════════════════════════════════════════════════════════════
    def test_W1_a_SEND_CRASH_recovered_ONCE_and_a_STRANGER_verifies_it(self):
        """**W1 — end to end.** FAILURE MODES: a stranded `dispatching`
        notice never activates; a `sending` row never reaches an honest
        state; recovery re-sends a row that may have reached the wire; the
        sweep takes a young row; the operator is not shown the unknown.

        CONSTRUCTION: a member's report, a beat, a named human's approval
        through the route. A `die_after_call` child with n = 2 drives
        Okafor, Tam, Wren (Nadia said STOP, `test_living_loop.py`'s ⓪) and
        dies (exit 29) inside Tam's wire call: Okafor `gateway_accepted`,
        Tam `sending`, Wren `queued`, the notice `dispatching`. Parent beat
        1 on the durable wire, with the local test authority's signer. THE
        ONE REAL WAIT: until the database's `now()` passes Tam's
        `updated_at` plus A (`worker.SEND_AMBIGUOUS_AFTER_SECONDS`, 60 s;
        about 60 s from the child's death, bounded at 120 s). Parent beat 2.
        Then the read, cookieless and signed in, and the proof: the campus
        re-anchored under the one authority, the route's export verified by
        the published verifier in its own process.

        SURFACE: the durable file (delivery ids mapped to recipients by
        SQL); rows and the notice by SQL; both beats' returned dicts;
        `GET /api/console/rail`'s JSON; the verifier's verdict and the
        verified export's events.

        SABOTAGE: remove the `activate_stranded` call → (d) is red. (The
        cookieless read's 401 is a carved-out security refusal; its
        sabotage is not counted.)

        FIRST RED BEFORE THE BUILD: (d) the notice is `notice_active` —
        `'dispatching' != 'notice_active'`. (a)–(c) hold today:
        `release_deferred` drives Wren, and nothing activates."""
        self._begin()
        card = self._admitted("The Loop Hall fire panel is chirping and the "
                              "corridor lights keep cutting out.")
        self._beat()
        notice = self._drafted(card)
        self._approve(notice)
        path = self._wire_file()
        child = self._child("die_after_call", path, n=2)
        self.assertEqual(child.returncode, 29,
                         f"construction: the child did not die inside its "
                         f"second wire call: {child.stderr[-2000:]}")
        self.assertEqual(self._states(notice),
                         {loop.OKAFOR: "gateway_accepted",
                          loop.TAM: "sending", loop.WREN: "queued",
                          loop.NADIA: "endpoint_suppressed"},
                         "construction: the crash did not leave the rows")
        self.assertEqual(self._notice_state(notice), "dispatching")
        sign, ca, ca_path = self._authority()
        b1 = self._beat(wire=DurableWire(path), sign=sign)

        self.assertEqual(b1["errors"], {}, f"(a) {b1['errors']}")
        self.assertEqual(self._wired(path),
                         sorted((m, notice) for m in REACHED),
                         "(b) the wire did not carry Okafor, Tam and Wren "
                         "exactly once each")
        self.assertEqual(self._states(notice).get(loop.TAM), "sending",
                         "(c) a young `sending` row was swept, or re-sent")
        self.assertEqual(self._notice_state(notice), "notice_active",
                         "(d) the stranded `dispatching` notice was not "
                         "activated by the next beat")

        wait = getattr(worker, "SEND_AMBIGUOUS_AFTER_SECONDS", 60)
        tam = self._delivery(notice, loop.TAM)
        self._until(lambda: self._scalar(
            "SELECT now() > updated_at + make_interval(secs => %s) FROM "
            "spine.delivery_projections WHERE tenant_id = %s AND "
            "delivery_id::text = %s", (wait, loop.T1, tam)) is True, 120,
            f"Tam's send outlived A = {wait} s on the database clock")
        wired = self._wired(path)
        b2 = self._beat(wire=DurableWire(path), sign=sign)
        self.assertEqual(b2["errors"], {}, f"{b2['errors']}")
        self.assertEqual(self._rows(notice).get(loop.TAM),
                         ("outcome_ambiguous", f"stuck in sending > {wait}s"),
                         "Tam's silent send is not recorded as unknown")
        self.assertEqual(self._wired(path), wired,
                         "the recovery re-sent a row that may have reached "
                         "the wire")

        self.client.cookies.clear()
        self.assertEqual(self.client.get("/api/console/rail").status_code,
                         401, "an unwitnessed caller read the rail")
        self._sign_in()
        r = self.client.get("/api/console/rail")
        self.assertEqual(r.status_code, 200, r.text)
        unknown = [u for u in r.json().get("unknown", [])
                   if u.get("notice_id") == notice]
        self.assertEqual([(u.get("channel"), u.get("count")) for u in unknown],
                         [("sms", 1)],
                         "the operator is not shown the one unknown outcome")
        self.assertEqual(set(unknown[0]), RAIL_UNKNOWN)
        for person_data in ("loop-", "+1555015", "@example.edu"):
            self.assertNotIn(person_data, r.text,
                             "the read serves a person's reference")

        self._one_authority(sign)
        events = self._skeptic(card, ca_path)
        self.assertEqual(
            [(e["payload"].get("from"), e["payload"].get("to"))
             for e in events if e["literal"] == "delivery.state_changed"
             and e["payload"].get("delivery_id") == tam],
            [("queued", "sending"), ("sending", "outcome_ambiguous")],
            "the verified export does not carry Tam's one hand-off to the "
            "wire and its one sweep, and nothing else")

    # ═════════════════════════════════════════════════════════════════════
    # I-1 — NAMED TO SORT LAST (the class docstring says why).
    # ═════════════════════════════════════════════════════════════════════
    def test_the_DEAD_CLAIMANT_and_the_POST_FENCE_STRAND_are_each_SENT_ONCE_I_1(  # noqa: E501
            self):
        """**I-1.** FAILURE MODES: a dead claimant's item stays `claimed`
        for ever; a post-fence strand stays `executed` for ever.

        CONSTRUCTION: two notices drafted. Notice 1 approved, then a
        `die_before_fence` child (exit 41): its item `claimed` by the dead
        child. Notice 2 approved, then a `die_before_dispatch_commit` child
        (exit 31): its item `executed`, the notice `approved`, no row. Both
        leases aged by SQL. One parent beat on the durable wire.

        SURFACE: the durable file (mapped by SQL); rail items by SQL; the
        beat's returned dict.

        SABOTAGE: remove the reaper's claimed arm → notice 1 is red.

        FIRST RED BEFORE THE BUILD: each of notice 1's recipients once in the
        file — 0 lines, because `_pending_items` never lists a `claimed`
        item (`worker.py`); the file exists (created empty), so this FAILS.

        NAMED to sort after every other witness: before the build the dead
        claimant's item has no incumbent exit, and a witness after it would
        meet it at its precondition."""
        self._begin()
        first = self._admitted("The Loop Hall south stair lights failed and "
                               "the steps are pitch dark.")
        second = self._admitted("The Loop Hall ground floor windows will not "
                                "close after the storm.")
        self._beat()
        n1, n2 = self._drafted(first), self._drafted(second)
        path = self._wire_file()
        self._approve(n1)
        died = self._child("die_before_fence", path)
        self.assertEqual(died.returncode, 41,
                         f"construction: {died.stderr[-2000:]}")
        self.assertEqual(self._item(n1)[1:], ("claimed", "fictional-child", 0))
        self._approve(n2)
        died = self._child("die_before_dispatch_commit", path)
        self.assertEqual(died.returncode, 31,
                         f"construction: {died.stderr[-2000:]}")
        self.assertEqual(self._item(n2)[1:],
                         ("executed", "fictional-child", 0))
        self.assertEqual(
            [(self._notice_state(n), self._row_count(n)) for n in (n1, n2)],
            [("approved", 0), ("approved", 0)])
        self.assertEqual(self._wired(path), [], "construction: a child "
                                                "reached the wire")
        self._age_lease(n1)
        self._age_lease(n2)
        out = self._beat(wire=DurableWire(path))

        wired = self._wired(path)
        self.assertEqual([w for w in wired if w[1] == n1],
                         sorted((m, n1) for m in REACHED),
                         "the dead claimant's item was never sent — it "
                         "stayed `claimed` for ever")
        self.assertEqual([w for w in wired if w[1] == n2],
                         sorted((m, n2) for m in REACHED),
                         "the post-fence strand was never sent — it stayed "
                         "`executed` for ever")
        self.assertEqual(len(wired), 6, f"the wire carried more: {wired}")
        self.assertEqual((self._rail(n1), self._rail(n2)),
                         (("executed", 1), ("executed", 1)))
        recovered = self._recovered(out)
        self.assertEqual(
            (recovered.get("claims"), recovered.get("executed_strands")),
            (1, 1), f"{recovered}")


if __name__ == "__main__":
    unittest.main()
