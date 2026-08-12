"""PILOT ARC B — RESTORE-REACH on the founder's ratified slate.

**FOUNDER RULING 4 (2026-08-11), verbatim:** *"RESTORE-REACH SLAs
RATIFIED (my slate as law): SMS channel-timeout 30 min from dispatch ·
email 60 min · restore-reach task opens IMMEDIATELY at timeout ·
unreached HIGH-NEED pages the named human immediately at timeout."*

The subject is a READ and an idempotent WRITE, so the witnesses seat
delivery rows DIRECTLY at the states and accept-moments they mean to
measure rather than driving the wire. That is not a shortcut, it is the
only way to witness the boundary at all: `accepted_at` FILLS ONCE (0089's
schema guard refuses both a re-stamp and an erase), so a row driven
through `run_send` carries `now()` forever and a 31-minute-old dispatch
cannot be arranged after the fact. INSERT-at-any-state is deliberately
ungated (`notify/send.py`'s own note on the 0006 harness witness).

**THE NINE ORIGINAL WITNESSES went RED against the tree before
`notify/restore_reach.py` existed. THE THREE ADDED LATER did not, and each
says so where it sits:** the ghost-recipient refusal was RED-FIRST against
the FINISHED module (which opened that person's task marked ordinary, in
silence), while the two clock witnesses are GREEN AT BIRTH BY CONSTRUCTION
— they PIN a reading the module already had, so their proof is the sabotage
named in each docstring and not a red. Every sabotage named in a docstring
was run against the finished module and restored.
"""
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    derive_unreached, open_restore_reach_tasks)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "restore-reach-graph/v1"
NOW = datetime(2026, 8, 11, 14, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"


class _Rollback(Exception):
    """Seats a world without a ratified policy row and unseats it — the
    0083 header's own carve-out: the DELETE guard names only the kill
    switch, *"the other policy rows are ordinary ratified policy … a test
    that seats a world without a ceiling row is doing something lawful."*
    """


class RestoreReach(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (slate "
                "2026-08-11)','2026-08-11','the restore-reach campus')",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"rr"}'))
            for sfx in ("main", "hn", "supp", "grain", "clock", "edge",
                        "ghost"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, f"space-rr-{sfx}",
                     f"Reach Hall {sfx}"))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    # ── fixture ──────────────────────────────────────────────────────
    def _notice(self, sfx, members=(), declared=()):
        """An APPROVED notice whose sealed snapshot signed exactly these
        people — the real assess → approve path, because `high_need` is
        only readable through the approval's own `inclusion_traces`."""
        space = f"space-rr-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for ref in members:
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, ref, space, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
            for ref in declared:
                # the §5.5 most-at-risk class: a standing declared
                # dependency, which is where `high_need` comes from.
                cur.execute(
                    "INSERT INTO spine.declared_dependencies (tenant_id, "
                    "member_ref, target_ref, target_kind, relation, "
                    "placed_at) VALUES (%s,%s,%s,'space','depends on it',%s)",
                    (T1, ref, space, NOW - timedelta(days=5)))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref=APPROVER,
                        reason="the outage affects Reach Hall")
        return drafted["notice_id"]

    def _row(self, notice, ref, channel, state, *, ago_minutes=None,
             detail=None):
        """One delivery projection, seated. `ago_minutes` is the ACCEPT
        MOMENT — the honest dispatch anchor (0089), NULL when the bytes
        never left."""
        accepted = (None if ago_minutes is None
                    else f"now() - interval '{ago_minutes} minutes'")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                f"detail, accepted_at) VALUES (%s,%s,%s,%s,%s,%s,%s,"
                f"{accepted or 'NULL'})",
                (T1, notice, ref, channel,
                 "+15550142" if channel == "sms" else "r@example.edu",
                 state, detail))

    def _people(self, rows):
        return {r["member_ref"] for r in rows}

    def _open_tasks(self, notice):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT member_ref, reason, high_need FROM "
                "spine.restore_reach_tasks WHERE tenant_id = %s AND "
                "notice_id = %s AND resolved_at IS NULL ORDER BY member_ref",
                (T1, notice))
            return cur.fetchall()

    # ── the witnesses ────────────────────────────────────────────────

    def test_the_TIMEOUT_is_a_BOUNDARY_and_it_is_PER_CHANNEL(self):
        """The founder's two numbers, both sides of each. 30 minutes for
        SMS and 60 for email (ARCHITECTURE.md:803-807's channel-timeout,
        ruled 2026-08-11), measured from the ACCEPT MOMENT — canon's
        *"the unreached timer runs from actual dispatch"* (:634).

        SABOTAGE (`>=` flipped to `<=` in the derivation): this test goes
        red on all four people at once — the two early ones appear and
        the two late ones vanish. SABOTAGE (one timeout read for both
        channels): the sms-at-31 and email-at-59 legs cross and fail,
        which is why both channels are witnessed on BOTH sides rather
        than one number twice."""
        n = self._notice("main", members=[
            "rr-sms-early", "rr-sms-late", "rr-mail-early", "rr-mail-late"])
        # SMS reaches its accept rung AT `gateway_accepted` (§5.6a: a
        # provider accept IS that channel's gateway fact) and is demoted
        # by the carrier's own DLR — so an unreached SMS is a row that
        # WAS accepted and then failed.
        self._row(n, "rr-sms-early", "sms", "failed", ago_minutes=29)
        self._row(n, "rr-sms-late", "sms", "failed", ago_minutes=31)
        # EMAIL's accept rung is `dispatched` — our ESP took it. The
        # recipient's own MX has not answered, so the row sits BELOW
        # gateway-accepted for as long as the mail server stays silent.
        self._row(n, "rr-mail-early", "email", "dispatched", ago_minutes=59)
        self._row(n, "rr-mail-late", "email", "dispatched", ago_minutes=61)

        found = self._people(derive_unreached(self.conn, tenant_id=T1,
                                              notice_id=n))
        self.assertIn("rr-sms-late", found,
                      "31 minutes past an SMS dispatch is UNREACHED and the "
                      "derivation did not say so")
        self.assertIn("rr-mail-late", found,
                      "61 minutes past an email dispatch is UNREACHED and "
                      "the derivation did not say so")
        self.assertNotIn("rr-sms-early", found,
                         "29 minutes is INSIDE the ratified SMS window — "
                         "calling it unreached opens a task on a person the "
                         "machine may still reach")
        self.assertNotIn("rr-mail-early", found,
                         "59 minutes is INSIDE the ratified email window")

    def test_a_DUAL_CHANNEL_persons_clock_is_the_EARLIEST_one(self):
        """**PINS A READING, NOT A RULING** — the module header's FOUNDER
        FLAG 7. He ratified two numbers, one per channel; the derivation
        asks them of the PERSON with `bool_or`, so someone on both
        channels is unreached the moment their FIRST window closes:
        `min(sms + 30, email + 60)`, and the ratified email-60 governs
        alone only for an email-ONLY recipient.

        THE SHAPE HERE IS THE CASCADE'S OWN — the fallback email is
        staggered fifteen minutes behind the primary SMS (`cascade.py:
        194`, the ratified slate-G window) — so this person's task opens
        at SMS+31 with ~44 minutes of live email window still to run. The
        other honest reading (unreached only when the LAST window closes)
        is the founder's to rule; this pins what the machine does TODAY
        so a re-rule lands against a measurement rather than a memory.

        SABOTAGE (`bool_or` → `bool_and` on the clock clause — the
        every-channel reading): this witness goes red and the rest of the
        suite does not notice, which is the whole reason it exists."""
        n = self._notice("clock", members=["rr-both", "rr-mail-only"])
        # the cascade's shape: an SMS accepted and then demoted by the
        # carrier, the fallback email dispatched fifteen minutes behind.
        self._row(n, "rr-both", "sms", "failed", ago_minutes=31)
        self._row(n, "rr-both", "email", "dispatched", ago_minutes=16)
        # THE SAME EMAIL LEG, ALONE. 16 minutes is deep inside the
        # ratified hour, so this person is not unreached — which is what
        # makes the assertion above a measurement of the SMS clock and
        # not of the email one.
        self._row(n, "rr-mail-only", "email", "dispatched", ago_minutes=16)

        found = self._people(derive_unreached(self.conn, tenant_id=T1,
                                              notice_id=n))
        self.assertIn("rr-both", found,
                      "the reading as built is ANY-channel-expired: this "
                      "person's SMS window closed at 30 minutes, so the "
                      "derivation must say unreached. If this fails the "
                      "reading changed and FOUNDER FLAG 7 is stale")
        self.assertNotIn("rr-mail-only", found,
                         "16 minutes is INSIDE the ratified email window "
                         "— if this person derives, the assertion above "
                         "measures nothing about which clock governs")

    def test_the_TIMEOUT_EDGE_ITSELF_is_INCLUSIVE(self):
        """The boundary is `<=`, and WALL-CLOCK DRIFT CANNOT WITNESS IT:
        a row seated "30 minutes ago" in one statement and read in the
        next is really 30 minutes and some microseconds old, which an
        exclusive `<` passes just as happily. So the seat and the read
        share ONE TRANSACTION — `now()` is the transaction timestamp,
        identical in both statements — and `accepted_at + 30 min <=
        now()` becomes an exact equality.

        SABOTAGE (`<=` → `<`): both people vanish and this is the only
        witness that goes red; the 29/31 and 59/61 legs one test up
        straddle the edge and cannot see it."""
        n = self._notice("edge", members=["rr-edge-sms", "rr-edge-mail"])
        with self.conn.transaction():
            self._row(n, "rr-edge-sms", "sms", "failed", ago_minutes=30)
            self._row(n, "rr-edge-mail", "email", "dispatched",
                      ago_minutes=60)
            found = self._people(derive_unreached(self.conn, tenant_id=T1,
                                                  notice_id=n))
        self.assertEqual(
            found, {"rr-edge-sms", "rr-edge-mail"},
            "EXACTLY 30 minutes past an SMS dispatch and EXACTLY 60 past "
            "an email's are UNREACHED — the ratified window has run out, "
            "and a window that has run out is the whole of his clause")

    def test_a_REACHED_person_is_NEVER_tasked_and_reach_is_PER_PERSON(self):
        """`gateway-accepted-or-better` is the bar (ARCHITECTURE.md:803),
        and it is asked of the PERSON, not the row: someone whose SMS
        failed but whose email the recipient's MX accepted HAS the notice.
        The grain is `run_send`'s own (`bool_and` over a person's rows,
        send.py:550-556), and getting it wrong opens a last-inch task for
        someone already reached — the operator's time spent on a person
        who is fine.

        **THE POSITIVE CONTROL IS LOAD-BEARING.** Every assertion here is
        a `assertNotIn`, and against the RED-first stub (which returned
        `[]`) this test PASSED — a witness that a derivation returning
        nothing at all satisfies is a witness that proves nothing. So one
        genuinely unreached person rides in the same notice: the read has
        to be working for this test to be able to fail."""
        n = self._notice("grain", members=["rr-reached", "rr-multi",
                                           "rr-held", "rr-control"])
        self._row(n, "rr-control", "email", "dispatched", ago_minutes=61)
        self._row(n, "rr-reached", "email", "gateway_accepted",
                  ago_minutes=180)
        # failed on one channel, accepted by their mail server on the
        # other — reached, and long past BOTH timeouts.
        self._row(n, "rr-multi", "sms", "failed", ago_minutes=180)
        self._row(n, "rr-multi", "email", "gateway_accepted", ago_minutes=180)
        # a HELD row: the bytes never left, so there is no dispatch to
        # run a timer from. Canon:634 — *"a held routine notice is never
        # falsely counted unreached"*.
        self._row(n, "rr-held", "sms", "queued")

        found = self._people(derive_unreached(self.conn, tenant_id=T1,
                                              notice_id=n))
        self.assertIn("rr-control", found,
                      "the positive control did not derive, so every "
                      "assertNotIn below is vacuous")
        self.assertNotIn("rr-reached", found,
                         "an MX-accepted email is REACHED")
        self.assertNotIn("rr-multi", found,
                         "reach is per PERSON: this person's mail server "
                         "took the notice, and a failed sibling row does "
                         "not un-reach them")
        self.assertNotIn("rr-held", found,
                         "a queued row was never dispatched — starting the "
                         "unreached timer at anything but the accept moment "
                         "counts a quiet-hours hold as a failure to reach")

    def test_the_SUPPRESSED_endpoints_obligation_SURVIVES(self):
        """Canon's endpoint-invalidation law (ARCHITECTURE.md:462-475):
        *"the audience obligation survives suppression untouched and opens
        a restore-reach waiting task"*. No clock is involved — the bytes
        never left, and none ever will on that endpoint.

        AND IT TELLS THE OVERLOADED STATE APART, which is this repo's own
        docket for this worker (`test_migrations.py`'s 0077 note: D6
        *"OVERLOADS the state with a second, ending meaning … the
        restore-reach worker, WHEN BUILT, must tell them apart or it will
        chase reach for people a named human lawfully closed"*).

        **FOUR ARE TOLD APART BY THE DETAIL; THE FIFTH IS NOT TOLD APART
        AT ALL — said plainly rather than counted as five.** `rr-supp-
        none` and `rr-supp-stop` survive their suppression, `rr-
        withdrawn` and `rr-ended` are ended by theirs: those four
        exercise the discriminator. `rr-sibling` never reaches it — they
        carry a `carrier_delivered` row of their own, so
        `derive_unreached`'s `if reached: continue` drops them one gate
        earlier, and `_ENDING_MARKS`' `" delivered first"` arm is
        DEFENSIVE (measured: delete that fragment and all twelve
        witnesses here stay green). The row rides here as that arm's
        only fixture, and as the proof that a person who already HAS the
        notice by SMS is not last-inch work — a true and different
        claim."""
        n = self._notice("supp", members=[
            "rr-supp-none", "rr-supp-stop", "rr-withdrawn", "rr-ended",
            "rr-sibling"])
        # the invalidation law's own reasons (send.py:483-493) — the
        # person is still owed the notice on some other handle.
        self._row(n, "rr-supp-none", "sms", "endpoint_suppressed",
                  detail="no_endpoint")
        self._row(n, "rr-supp-stop", "sms", "endpoint_suppressed",
                  detail="opted_out")
        # NOT owed: the member revoked their own declaration — putting
        # them back is the act 0054 exists to make impossible.
        self._row(n, "rr-withdrawn", "sms", "endpoint_suppressed",
                  detail="declaration_revoked")
        # NOT owed: D6's ENDING — a named human resolved the notice and
        # the held rows ended with it (lifecycle.py:144's own words).
        self._row(n, "rr-ended", "sms", "endpoint_suppressed",
                  detail="notice resolved: never sent — the water is back on")
        # NOT owed: the sibling cancel — they already got it by SMS.
        self._row(n, "rr-sibling", "sms", "carrier_delivered",
                  ago_minutes=180)
        self._row(n, "rr-sibling", "email", "endpoint_suppressed",
                  detail="cancelled: sms delivered first")

        rows = derive_unreached(self.conn, tenant_id=T1, notice_id=n)
        found = self._people(rows)
        self.assertEqual(found, {"rr-supp-none", "rr-supp-stop"},
                         "the endpoint-invalidation law's obligation must "
                         "SURVIVE, and the three people who are NOT owed "
                         "(two ended by their own detail, one already "
                         "delivered to) must not become last-inch work")
        self.assertEqual(
            {r["reason"] for r in rows}, {"endpoint_suppressed"},
            "a suppression-opened task must say WHY it opened — a human "
            "working the last inch needs to know there is no endpoint, "
            "not that a clock ran out")

    def test_an_UNKNOWN_suppression_reason_REFUSES_rather_than_guessing(self):
        """A fourth suppression word would be a canon question, and
        answering it by accident is how a person stops being owed a
        notice quietly. `_ACCEPT_STATE`'s own discipline, one table
        over."""
        n = self._notice("main", members=["rr-unknown"])
        self._row(n, "rr-unknown", "sms", "endpoint_suppressed",
                  detail="quarantined")
        with self.assertRaises(ValueError) as caught:
            derive_unreached(self.conn, tenant_id=T1, notice_id=n)
        self.assertIn("quarantined", str(caught.exception),
                      "the refusal must name the word it does not know")

    def test_the_task_opens_ONCE_and_the_sweep_may_RE_RUN(self):
        """A sweep runs on a cadence; a cadence is not a change. One OPEN
        task per person per notice, held by the schema (0091's partial
        unique index) so the worker has nothing to remember.

        SABOTAGE (`ON CONFLICT DO NOTHING` dropped): the second sweep
        raises a UniqueViolation instead of returning `opened=False` —
        which is the honest failure, but a worker that dies every five
        minutes stops opening OTHER people's tasks, so the witness
        asserts the count as well as the return."""
        n = self._notice("main", members=["rr-once"])
        self._row(n, "rr-once", "email", "dispatched", ago_minutes=61)

        first = open_restore_reach_tasks(self.conn, tenant_id=T1, notice_id=n)
        self.assertEqual([(r["member_ref"], r["opened"]) for r in first],
                         [("rr-once", True)])
        second = open_restore_reach_tasks(self.conn, tenant_id=T1, notice_id=n)
        self.assertEqual([(r["member_ref"], r["opened"]) for r in second],
                         [("rr-once", False)],
                         "the second sweep re-opened a task that was already "
                         "open — an operator's queue fills with one person")
        self.assertEqual(
            [t for t in self._open_tasks(n) if t[0] == "rr-once"],
            [("rr-once", "unreached_timeout", False)],
            "exactly one open task, carrying the reason it opened")

    def test_the_HIGH_NEED_person_is_MARKED_and_the_others_are_NOT(self):
        """The founder's fourth clause: an unreached high-need person
        *"pages the named human immediately at timeout"*. No paging
        channel exists in this repo — every outbound seam is a bare
        Protocol — so the page IS this mark, and a mark that is wrong in
        the safe-looking direction (false) is the §5.5 most-at-risk person
        going into the queue as ordinary.

        SABOTAGE (the high-need read dropped, all tasks `high_need =
        false`): this test is the only one that goes red, which is why it
        asserts the NEGATIVE case too — a suite where every task is
        high-need would pass a stuck `true` just as happily."""
        n = self._notice("hn", members=["rr-hn-plain"],
                         declared=["rr-hn-dep"])
        self._row(n, "rr-hn-plain", "email", "dispatched", ago_minutes=61)
        self._row(n, "rr-hn-dep", "email", "dispatched", ago_minutes=61)

        open_restore_reach_tasks(self.conn, tenant_id=T1, notice_id=n)
        self.assertEqual(
            self._open_tasks(n),
            [("rr-hn-dep", "unreached_timeout", True),
             ("rr-hn-plain", "unreached_timeout", False)],
            "the declared-dependency person is §5.5's most-at-risk class "
            "and their task must carry the mark the founder's page rides on")

    def test_a_GHOST_recipient_REFUSES_rather_than_marking_them_ORDINARY(self):
        """A delivery row for someone the notice's SEALED snapshot never
        signed. **RED-FIRST AGAINST THE FINISHED MODULE:** `_high_need`
        returned only the high-need refs, so absence read as `false`, the
        ghost's task opened marked ORDINARY — `rr-ghost | unreached_
        timeout | f`, read off the table on the red run — and until this
        witness existed no other one noticed.

        It is the blind-refusal one clause up (a trace missing the
        `high_need` key) reached by a different road — the flag is not
        FALSE, it is UNREADABLE — and the person a silent downgrade
        costs is exactly the §5.5 person the founder's fourth clause is
        about. SABOTAGE (the ghost refusal dropped): red here, green
        everywhere else."""
        n = self._notice("ghost", members=["rr-signed"])
        self._row(n, "rr-signed", "email", "dispatched", ago_minutes=61)
        self._row(n, "rr-ghost", "email", "dispatched", ago_minutes=61)

        with self.assertRaises(ValueError) as caught:
            open_restore_reach_tasks(self.conn, tenant_id=T1, notice_id=n)
        self.assertIn("rr-ghost", str(caught.exception),
                      "the refusal must name the person it cannot class")
        self.assertEqual(self._open_tasks(n), [],
                         "the refusal must land BEFORE any task is "
                         "written — a sweep that marks one person and "
                         "then refuses leaves a half-built queue that "
                         "reads exactly like a finished one")

    def test_an_UNSEEDED_timeout_REFUSES_and_never_defaults(self):
        """D6's lesson, kept: *"a missing policy row is a broken schema
        and fails loud … never quiet on a fallback number"* (send.py:331).
        A guessed 30 minutes is a number no human ratified deciding when a
        person counts as unreached."""
        n = self._notice("main", members=["rr-unseeded"])
        self._row(n, "rr-unseeded", "sms", "failed", ago_minutes=31)
        try:
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute("DELETE FROM spine.send_policy WHERE "
                                "policy_key = 'channel_timeout_sms'")
                with self.assertRaises(ValueError) as caught:
                    derive_unreached(self.conn, tenant_id=T1, notice_id=n)
                self.assertIn("channel_timeout_sms", str(caught.exception),
                              "the refusal must name the unseeded row")
                raise _Rollback
        except _Rollback:
            pass
        # two-sided: with the ratified row back, the same world derives.
        self.assertIn("rr-unseeded",
                      self._people(derive_unreached(self.conn, tenant_id=T1,
                                                    notice_id=n)))

    def test_the_FOUR_RATIFIED_ROWS_carry_the_FOUNDERS_hand(self):
        """His slate, as rows. A value nobody ratified is a value nobody
        can be asked about."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT policy_key, value, ratified_by, ratified_at FROM "
                "spine.send_policy WHERE policy_key IN "
                "('channel_timeout_sms','channel_timeout_email',"
                "'restore_reach_opens_at_timeout','high_need_pages_at_"
                "timeout') ORDER BY policy_key")
            rows = cur.fetchall()
        self.assertEqual(len(rows), 4, "the ratified slate is not seeded")
        self.assertEqual(
            {k: v for k, v, _, _ in rows},
            {"channel_timeout_sms": {"minutes": 30},
             "channel_timeout_email": {"minutes": 60},
             "restore_reach_opens_at_timeout": {"immediate": True},
             "high_need_pages_at_timeout": {"immediate": True}})
        for key, _, by, at in rows:
            self.assertIn("founder", by, f"{key} carries no ratification")
            self.assertEqual(str(at), "2026-08-11",
                             f"{key} is not dated to the sitting that "
                             "ruled it")

    def test_a_NON_IMMEDIATE_ruling_REFUSES_because_nothing_can_honor_it(self):
        """The two behaviour rows are read, not decoration. There is no
        delayed-open mechanism and no pager anywhere in `packages/`, so a
        row that said "wait 5 minutes" could only be silently ignored —
        and a policy row an operator sets that the machine ignores is
        worse than no row at all."""
        n = self._notice("main", members=["rr-immediate"])
        self._row(n, "rr-immediate", "sms", "failed", ago_minutes=31)
        try:
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.send_policy SET value = "
                        "'{\"immediate\": false}' WHERE policy_key = "
                        "'restore_reach_opens_at_timeout'")
                with self.assertRaises(ValueError) as caught:
                    derive_unreached(self.conn, tenant_id=T1, notice_id=n)
                self.assertIn("restore_reach_opens_at_timeout",
                              str(caught.exception))
                raise _Rollback
        except _Rollback:
            pass


if __name__ == "__main__":
    unittest.main()
