"""PILOT ARC B — RESTORE-REACH on the founder's ratified slate.

**FOUNDER RULING 4 (2026-08-11), verbatim:** *"RESTORE-REACH SLAs
RATIFIED (my slate as law): SMS channel-timeout 30 min from dispatch ·
email 60 min · restore-reach task opens IMMEDIATELY at timeout ·
unreached HIGH-NEED pages the named human immediately at timeout."*

The subject is a READ and an idempotent WRITE, so the witnesses seat
delivery rows DIRECTLY at the states and accept-moments they mean to
measure. `accepted_at` FILLS ONCE (0089's schema guard refuses both a
re-stamp and an erase). A row driven through `run_send` keeps its first
accept stamp, so this fixture seats a 31-minute-old dispatch at insertion.
The schema permits insertion at any state, as described in
`notify/send.py`'s note on the 0006 harness witness.

**THE NINE ORIGINAL WITNESSES went RED against the tree before
`notify/restore_reach.py` existed. THE THREE ADDED LATER did not, and each
says so where it sits:** the ghost-recipient refusal was RED-FIRST against
the FINISHED module (which opened that person's task marked ordinary, in
silence), while the two clock witnesses were GREEN AT BIRTH BY CONSTRUCTION
— they PINNED a reading the module already had, so their proof is the
sabotage named in each docstring and not a red. Every sabotage named in a
docstring was run against the finished module and restored.

**THE FRONTIER COUNCIL'S RULINGS R5 + R6 (2026-08-12) LAND HERE, AND TWO
PINNED MEASUREMENTS MOVED WITH THEM — each said out loud where it moved
rather than quietly re-seated:**

  * **R5 · THE SPLIT CLOCK** — *"HIGH-NEED opens at the EARLIEST channel
    lapse; ordinary opens at ALL-LAPSED."* This RETIRES the reading
    `test_a_DUAL_CHANNEL_persons_clock_is_the_EARLIEST_one` pinned (the
    module's old FOUNDER FLAG 7, which existed to be re-ruled and now has
    been). Its replacement below witnesses BOTH legs and went RED-FIRST on
    both.
  * **R6 · FLAGS 2 AND 5** — a wire-refused send and a hard-failed channel
    open the task with NO clock. That MOVED the SMS half of
    `test_the_TIMEOUT_is_a_BOUNDARY_and_it_is_PER_CHANNEL`: a `failed` SMS
    29 minutes old used to be "inside the window, not yet unreached" and
    is now unreached on sight. ~~The migration-free consequence is measured
    and stated there — the ratified SMS window has nothing left to time,
    because an SMS's accept rung IS the bar.~~ *(Corrected by #512, SMS-1,
    founder ruling 161: an SMS provider's accept is `dispatched`, below the
    bar, so the SMS 30 times every text no carrier has confirmed;
    `test_sms_accept_is_dispatched` witnesses it through the beat.)*
  * **R6 · FLAG 3** — the task-opening seals `restore_reach.opened`
    (minted in 0094), witnessed here through the fold into
    `spine.events`, because "staged" and "sealed" are different claims.
  * **R6 · FLAG 6** — `high_need == declared` is PINNED, in both
    directions, naming criteria-engine v2 as the only lawful door.
"""
import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.lifecycle import expire_due_notices  # noqa: E402
from packages.spine.paging import sweep_pages  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    UnknownSuppressionReason, derive_unreached, open_restore_reach_tasks)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402

T1 = db_util.TENANT
#: **P2-2's OWN CAMPUS**, and the isolation is the witness's subject rather
#: than its convenience: the cure is that ONE broken notice no longer denies
#: A WHOLE CAMPUS, so the sweep has to run over a campus whose entire contents
#: this test seeded. On the shared campus a sweep would open every other
#: witness's tasks as a side effect, and "the clean ones swept" would be a
#: claim about whichever test ran first.
T_P22 = "00000000-0000-4000-8000-0000000000e2"
T_SUPP = "00000000-0000-4000-8000-0000000000e5"
T_TERM = "00000000-0000-4000-8000-0000000000e6"
T_END = "00000000-0000-4000-8000-0000000000e7"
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
                        "ghost", "wire", "seal", "pin", "fex",
                        "fexbadread", "fexbadbool", "fexgoodread"):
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
    def _notice(self, sfx, members=(), declared=(), *, conn=None, tenant=T1):
        """An APPROVED notice whose sealed snapshot signed exactly these
        people — the real assess → approve path, because `high_need` is
        only readable through the approval's own `inclusion_traces`.

        `conn`/`tenant` default to this campus (T1); P2-2's witness passes a
        SECOND campus's connection and tenant so its sweep sees exactly the
        notices it seeded — the `test_console_escalations.py` precedent."""
        conn = conn or self.conn
        space = f"space-rr-{sfx}"
        with conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (tenant,))
            card = str(cur.fetchone()[0])
            for ref in members:
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (tenant, ref, space, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
            for ref in declared:
                # the §5.5 most-at-risk class: a standing declared
                # dependency, which is where `high_need` comes from.
                cur.execute(
                    "INSERT INTO spine.declared_dependencies (tenant_id, "
                    "member_ref, target_ref, target_kind, relation, "
                    "placed_at) VALUES (%s,%s,%s,'space','depends on it',%s)",
                    (tenant, ref, space, NOW - timedelta(days=5)))
        drafted = assess_and_draft(conn, tenant_id=tenant, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW)
        record_approval(conn, tenant_id=tenant,
                        notice_id=drafted["notice_id"],
                        approver_ref=APPROVER,
                        reason="the outage affects Reach Hall")
        return drafted["notice_id"]

    def _row(self, notice, ref, channel, state, *, ago_minutes=None,
             ago=None, detail=None, conn=None, tenant=T1):
        """One delivery projection, seated. `ago_minutes` is the ACCEPT
        MOMENT — the honest dispatch anchor (0089), NULL when the bytes
        never left; `ago` gives it as an interval's own text instead, for
        an edge finer than a minute.

        The moment is relative to `now()`, the TRANSACTION's timestamp: a
        witness that seats and reads inside one transaction holds the
        row's age exactly, whatever the wall clock does in between."""
        if ago_minutes is not None:
            ago = f"{ago_minutes} minutes"
        accepted = None if ago is None else f"now() - interval '{ago}'"
        with (conn or self.conn).cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                f"detail, accepted_at) VALUES (%s,%s,%s,%s,%s,%s,%s,"
                f"{accepted or 'NULL'})",
                (tenant, notice, ref, channel,
                 "+12015550142" if channel == "sms" else "r@example.edu",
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

    def _isolated_campus(self, tenant, slug, sfxs):
        """A campus whose sweep sees only this witness's notices."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,%s,%s,true) "
                "ON CONFLICT DO NOTHING",
                (tenant, slug, f"Restore Reach {slug} College"))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
            seed_approver_cur(cur, tenant, APPROVER)
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (tenant, RELEASE, self.ontology,
                 json.dumps({"source": "synthetic fixture",
                             "ingestion_run": slug})))
            for sfx in sfxs:
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}') "
                    "ON CONFLICT DO NOTHING",
                    (tenant, RELEASE, self.ontology, f"space-rr-{sfx}",
                     f"Reach Hall {sfx}"))
        return conn

    def _suppression_campus(self):
        return self._isolated_campus(
            T_SUPP, "restore-reach-suppression", ("suppbad", "suppgood"))

    # ── the witnesses ────────────────────────────────────────────────

    def test_the_TIMEOUT_is_a_BOUNDARY_and_it_is_PER_CHANNEL(self):
        """The founder's ratified email window, both sides of it — and
        the SMS half of this witness MOVED with R6's flag 5, which is
        recorded here rather than quietly re-seated.

        **WHAT MOVED AND WHY.** This test used to assert that a `failed`
        SMS 29 minutes old was NOT unreached (inside the ratified 30) and
        one at 31 was. R6 (frontier council, 2026-08-12) ruled that *"a
        hard-failed SMS fast-paths"* — a channel the machine KNOWS is dead
        does not wait out a window — so the 29-minute row is unreached on
        sight and the old assertion is now the opposite of the law.

        ~~**AND THE MEASURED CONSEQUENCE, STATED:** the ratified SMS
        30-minute window now times NOTHING REACHABLE.~~ *(Corrected by #512,
        SMS-1, founder ruling 161: an SMS provider's accept is `dispatched`,
        below canon's bar, so an SMS row waits its 30 minutes for the
        carrier's report; the clock's two sides are witnessed through the
        beat in `test_sms_accept_is_dispatched`, W1. This test keeps the
        dead-channel fast path it pins.)* The row stays ratified and stays READ (an
        unseeded one still refuses, two tests down); it simply has nothing
        left to time. EMAIL's 60 is the live clock, and it is witnessed on
        both sides here.

        SABOTAGE (`<=` flipped to `>=` in `_CLOSED`): the email legs cross
        — 59 appears and 61 vanishes. SABOTAGE (`<=` made `<`): the row at
        exactly 60 vanishes. SABOTAGE (the email window read as 59): 59
        and the row one microsecond inside 60 appear. SABOTAGE (one timeout
        read for both channels): with the SMS legs no longer clock-driven
        this test stops seeing it, and nothing here holds the two numbers
        apart (`test_an_UNSEEDED_timeout_REFUSES` and the value pins check
        only that each policy row is present and carries its value). The
        swap is NOT harmless: since #885 an SMS row the carrier accepted is
        `dispatched` and is timed at 30 minutes, so one timeout for both
        channels would move every texted person's follow-up. What holds the
        two numbers apart is `test_sms_accept_is_dispatched` (W1 and its
        siblings fail under that swap).

        **THE ROWS' AGES ARE HELD BY CONSTRUCTION, NOT BY A MARGIN (#874).**
        The sweep reads `now()`, the transaction's timestamp, and takes no
        clock of ours; so every row is seated against that same `now()` in
        the SAME transaction as the read, and no wall-clock time a slow
        runner spends between the seat and the read can age a row. Before,
        `rr-mail-early` was seated in one statement and read in another,
        and turned unreached if more than 60 seconds passed between them."""
        n = self._notice("main", members=[
            "rr-sms-early", "rr-sms-late", "rr-mail-early", "rr-mail-inside",
            "rr-mail-edge", "rr-mail-late"])
        with self.conn.transaction():
            # An SMS the carrier failed is DEAD (R6 flag 5), at 29 minutes
            # exactly as much as at 31. (Since #512 the provider's accept
            # is `dispatched` and the carrier's "failed" moves it to
            # `failed`.)
            self._row(n, "rr-sms-early", "sms", "failed", ago_minutes=29)
            self._row(n, "rr-sms-late", "sms", "failed", ago_minutes=31)
            # EMAIL's accept rung is `dispatched` — our ESP took it. The
            # recipient's own MX has not answered, so the row sits BELOW
            # gateway-accepted for as long as the mail server stays silent.
            self._row(n, "rr-mail-early", "email", "dispatched",
                      ago_minutes=59)
            # The edge itself, from both sides at the timestamp's own
            # resolution: one microsecond inside the window, and exactly
            # on it (`_CLOSED`'s `<=` makes the edge itself unreached).
            self._row(n, "rr-mail-inside", "email", "dispatched",
                      ago="59 minutes 59.999999 seconds")
            self._row(n, "rr-mail-edge", "email", "dispatched",
                      ago_minutes=60)
            self._row(n, "rr-mail-late", "email", "dispatched",
                      ago_minutes=61)

            rows = derive_unreached(self.conn, tenant_id=T1, notice_id=n)
        found = self._people(rows)
        reasons = {r["member_ref"]: r["reason"] for r in rows}
        self.assertIn("rr-mail-late", found,
                      "61 minutes past an email dispatch is UNREACHED and "
                      "the derivation did not say so")
        self.assertNotIn("rr-mail-early", found,
                         "59 minutes is INSIDE the ratified email window — "
                         "calling it unreached opens a task on a person the "
                         "machine may still reach")
        self.assertNotIn("rr-mail-inside", found,
                         "one microsecond short of 60 minutes is still "
                         "INSIDE the ratified email window")
        self.assertIn("rr-mail-edge", found,
                      "EXACTLY 60 minutes past an email dispatch is "
                      "UNREACHED — the ratified window has run out")
        self.assertEqual(reasons.get("rr-mail-edge"), "unreached_timeout")
        self.assertEqual(reasons.get("rr-mail-late"), "unreached_timeout",
                         "a window that ran out is a CLOCK, and the human "
                         "working the last inch is owed that word")
        self.assertIn("rr-sms-late", found,
                      "a failed SMS is a dead channel and must be unreached")
        self.assertIn("rr-sms-early", found,
                      "R6 flag 5 (2026-08-12): a hard-failed SMS FAST-PATHS "
                      "— 29 minutes of a window nobody can be reached "
                      "through is delay, not patience. THIS ASSERTION IS "
                      "THE MOVED PIN: it read assertNotIn until the ruling")
        self.assertEqual(reasons.get("rr-sms-early"), "channel_failed",
                         "a dead channel must not be recorded as a clock "
                         "that ran out — no clock ran out")

    def test_the_CLOCK_SPLITS_BY_NEED_earliest_for_HIGH_NEED(self):
        """**FOUNDER RULING R5 (frontier council, 2026-08-12), both legs:**
        *"HIGH-NEED opens at the EARLIEST channel lapse; ordinary opens at
        ALL-LAPSED."* This REPLACES the reading the module carried as
        FOUNDER FLAG 7 (`test_a_DUAL_CHANNEL_persons_clock_is_the_
        EARLIEST_one`, retired here), which pinned any-channel-expired for
        EVERYONE and existed precisely so a re-rule would land against a
        measurement.

        THE SHAPE IS THE CASCADE'S OWN and it is the cost he ruled on: the
        fallback email is staggered fifteen minutes behind the primary SMS
        (`cascade.py:194`, the ratified slate-G window), so a person whose
        SMS died at 31 minutes still has ~44 minutes of live email window.
        The ordinary one is left alone; the most-at-risk one is not.

        (The SMS leg closes by DEATH rather than by clock because a live
        accepted SMS window cannot exist — an SMS accept IS the bar. That
        is R6 flag 5's consequence, one test up, and it does not change
        what this measures: one channel closed, one still running.)

        RED-FIRST, BOTH LEGS, against the pre-R5 module: `rr-ord-live`
        derived (the any-channel reading) and this test failed on the
        first assertion. SABOTAGE (`bool_and` → `bool_or` on the ordinary
        leg): `rr-ord-live` appears — red. SABOTAGE (`any_closed if mark
        else all_closed` → `all_closed`): `rr-hn-live` vanishes — red."""
        n = self._notice("clock", members=["rr-ord-live", "rr-ord-lapsed"],
                         declared=["rr-hn-live"])
        # ORDINARY, dual-channel, ONE WINDOW STILL LIVE — the person R5
        # keeps out of the queue.
        self._row(n, "rr-ord-live", "sms", "failed", ago_minutes=31)
        self._row(n, "rr-ord-live", "email", "dispatched", ago_minutes=16)
        # HIGH-NEED, the IDENTICAL rows. The only difference between these
        # two people is the declared dependency, which is the whole ruling.
        self._row(n, "rr-hn-live", "sms", "failed", ago_minutes=31)
        self._row(n, "rr-hn-live", "email", "dispatched", ago_minutes=16)
        # ORDINARY with EVERY channel closed — the positive control, so
        # "the ordinary leg opens nothing ever" cannot pass this test.
        self._row(n, "rr-ord-lapsed", "sms", "failed", ago_minutes=31)
        self._row(n, "rr-ord-lapsed", "email", "dispatched", ago_minutes=61)

        found = self._people(derive_unreached(self.conn, tenant_id=T1,
                                              notice_id=n))
        self.assertNotIn("rr-ord-live", found,
                         "R5: an ORDINARY person opens only when ALL "
                         "channels have lapsed — this one's email has ~44 "
                         "minutes to run and the machine is still working. "
                         "A task here is the queue noise the ruling removes")
        self.assertIn("rr-hn-live", found,
                      "R5: a HIGH-NEED person opens at the EARLIEST lapse "
                      "— §5.5's most-at-risk person gets human eyes at the "
                      "first closed channel, and this one did not")
        self.assertIn("rr-ord-lapsed", found,
                      "the ordinary leg's positive control did not derive, "
                      "so the assertNotIn above measures nothing")

    def test_the_TIMEOUT_EDGE_ITSELF_is_INCLUSIVE(self):
        """The boundary is `<=`, and WALL-CLOCK DRIFT CANNOT WITNESS IT:
        a row seated "60 minutes ago" in one statement and read in the
        next is really 60 minutes and some microseconds old, which an
        exclusive `<` passes just as happily. So the seat and the read
        share ONE TRANSACTION — `now()` is the transaction timestamp,
        identical in both statements — and `accepted_at + 60 min <=
        now()` becomes an exact equality.

        **THE SMS LEG WAS RETIRED FROM THIS WITNESS BY R6 FLAG 5**, not
        dropped quietly: a `failed` SMS is now unreached by the dead-channel
        arm, so it would pass this test with the boundary broken — an
        assertion that cannot fail is worse than no assertion. Email's 60
        is the one live clock and it is what this measures.

        SABOTAGE (`<=` → `<`): this person vanishes and this witness goes
        red; the 59/61 legs one test up straddle the edge and cannot see
        it, though since #874 that test's own exact-60 row goes red with
        this one."""
        n = self._notice("edge", members=["rr-edge-mail"])
        with self.conn.transaction():
            self._row(n, "rr-edge-mail", "email", "dispatched",
                      ago_minutes=60)
            found = self._people(derive_unreached(self.conn, tenant_id=T1,
                                                  notice_id=n))
        self.assertEqual(
            found, {"rr-edge-mail"},
            "EXACTLY 60 minutes past an email dispatch is UNREACHED — the "
            "ratified window has run out, and a window that has run out is "
            "the whole of his clause")

    def test_a_REACHED_person_is_NEVER_tasked_and_reach_is_PER_PERSON(self):
        """`gateway-accepted-or-better` is the bar (ARCHITECTURE.md:803),
        and it is asked of the PERSON, not the row: someone whose SMS
        failed but whose email the recipient's MX accepted HAS the notice.
        `run_send` uses `bool_and` over a person's rows for its
        `suppressed` count. Getting the grain wrong opens a last-inch task for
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

    def test_later_UNKNOWN_suppression_refuses_whole_notice_not_clean_campus(self):
        """A later bad detail cannot let an earlier person open a task on
        the same notice; another notice still opens on this campus sweep."""
        conn = self._suppression_campus()
        try:
            bad = self._notice(
                "suppbad", members=["rr-supp-a", "rr-supp-z"],
                conn=conn, tenant=T_SUPP)
            good = self._notice(
                "suppgood", members=["rr-supp-clean"],
                conn=conn, tenant=T_SUPP)
            self._row(bad, "rr-supp-a", "email", "dispatched",
                      ago_minutes=61, conn=conn, tenant=T_SUPP)
            self._row(bad, "rr-supp-z", "sms", "endpoint_suppressed",
                      detail="private-rr-supp-z", conn=conn, tenant=T_SUPP)
            self._row(good, "rr-supp-clean", "email", "dispatched",
                      ago_minutes=61, conn=conn, tenant=T_SUPP)

            with self.assertRaises(UnknownSuppressionReason) as direct:
                derive_unreached(conn, tenant_id=T_SUPP, notice_id=bad)
            self.assertIn("private-rr-supp-z", str(direct.exception))

            errors = []
            with self.assertLogs("packages.spine.notify.restore_reach",
                                 "ERROR") as logged:
                rows = open_restore_reach_tasks(conn, tenant_id=T_SUPP,
                                                errors=errors)
            by_ref = {r["member_ref"]: r for r in rows}
            self.assertEqual(set(by_ref),
                             {"rr-supp-a", "rr-supp-z", "rr-supp-clean"})
            for ref in ("rr-supp-a", "rr-supp-z"):
                row = by_ref[ref]
                self.assertEqual(row["notice_id"], bad)
                self.assertIsNotNone(row["refused"])
                self.assertIsNone(row["reason"])
                self.assertIsNone(row["high_need"])
                self.assertFalse(row["opened"])
                self.assertIsNone(row["task_id"])
            self.assertEqual(by_ref["rr-supp-clean"]["notice_id"], good)
            self.assertTrue(by_ref["rr-supp-clean"]["opened"])
            self.assertIsNone(by_ref["rr-supp-clean"]["refused"])
            self.assertEqual(errors, [{"notice_id": bad,
                                       "code": "unknown_suppression_reason"}])
            message = "\n".join(logged.output)
            self.assertIn(bad, message)
            self.assertIn("2 candidate person(s)", message)
            for protected in ("rr-supp-a", "rr-supp-z",
                              "private-rr-supp-z"):
                self.assertNotIn(protected, message)
            with conn.cursor() as cur:
                cur.execute("SELECT notice_id::text, member_ref FROM "
                            "spine.restore_reach_tasks WHERE tenant_id = %s "
                            "ORDER BY notice_id, member_ref", (T_SUPP,))
                self.assertEqual(cur.fetchall(), [(good, "rr-supp-clean")])
            with self.assertLogs("packages.spine.notify.restore_reach",
                                 "ERROR"):
                counts = worker._sweep(conn, tenant_id=T_SUPP, now=NOW)
            self.assertEqual(counts["refused"], 2)
            self.assertEqual(counts["standing"], 1)
            self.assertEqual(counts["unreadable_notices"], 1)
        finally:
            conn.close()

    def test_later_UNKNOWN_suppression_on_expired_dispatch_refuses_whole_notice(self):
        """An ended dispatch's later bad detail refuses its whole notice;
        reached and revoked people stay outside it, and a clean notice opens."""
        conn = self._isolated_campus(
            T_END, "restore-reach-expired-suppression",
            ("suppbad", "suppgood"))
        try:
            bad = self._notice(
                "suppbad", members=["rr-supp-a", "rr-supp-z",
                                    "rr-supp-reached"],
                declared=["rr-supp-revoked"],
                conn=conn, tenant=T_END)
            good = self._notice(
                "suppgood", members=["rr-supp-clean"],
                conn=conn, tenant=T_END)
            self._row(bad, "rr-supp-a", "email", "dispatched",
                      ago_minutes=61, conn=conn, tenant=T_END)
            self._row(bad, "rr-supp-z", "sms", "endpoint_suppressed",
                      detail="private-rr-supp-z", conn=conn, tenant=T_END)
            self._row(bad, "rr-supp-reached", "sms", "gateway_accepted",
                      ago_minutes=1, conn=conn, tenant=T_END)
            self._row(bad, "rr-supp-revoked", "sms", "queued",
                      conn=conn, tenant=T_END)
            self._row(good, "rr-supp-clean", "email", "dispatched",
                      ago_minutes=61, conn=conn, tenant=T_END)
            with conn.cursor() as cur:
                cur.execute("UPDATE spine.declared_dependencies SET "
                            "revoked_at = now() WHERE tenant_id = %s "
                            "AND member_ref = 'rr-supp-revoked'", (T_END,))
                cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                            "expiry = clock_timestamp() WHERE tenant_id = %s "
                            "AND notice_id = %s", (T_END, bad))
            self.assertEqual(
                [(e["notice_id"], e["state"]) for e in
                 expire_due_notices(conn, tenant_id=T_END)],
                [(bad, "dispatch_expired")])

            with self.assertRaises(UnknownSuppressionReason) as direct:
                derive_unreached(conn, tenant_id=T_END, notice_id=bad)
            self.assertIn("private-rr-supp-z", str(direct.exception))

            errors = []
            with self.assertLogs("packages.spine.notify.restore_reach",
                                 "ERROR") as logged:
                rows = open_restore_reach_tasks(conn, tenant_id=T_END,
                                                errors=errors)
            by_ref = {r["member_ref"]: r for r in rows}
            self.assertEqual(set(by_ref),
                             {"rr-supp-a", "rr-supp-z", "rr-supp-clean"})
            self.assertNotIn("rr-supp-reached", by_ref)
            self.assertNotIn("rr-supp-revoked", by_ref)
            for ref in ("rr-supp-a", "rr-supp-z"):
                row = by_ref[ref]
                self.assertEqual(row["notice_id"], bad)
                self.assertIsNotNone(row["refused"])
                self.assertIsNone(row["reason"])
                self.assertIsNone(row["high_need"])
                self.assertFalse(row["opened"])
                self.assertIsNone(row["task_id"])
            self.assertEqual(by_ref["rr-supp-clean"]["notice_id"], good)
            self.assertTrue(by_ref["rr-supp-clean"]["opened"])
            self.assertIsNone(by_ref["rr-supp-clean"]["refused"])
            self.assertEqual(errors, [{"notice_id": bad,
                                       "code": "unknown_suppression_reason"}])
            message = "\n".join(logged.output)
            self.assertIn(bad, message)
            self.assertIn("2 candidate person(s)", message)
            for protected in ("rr-supp-a", "rr-supp-z",
                              "private-rr-supp-z"):
                self.assertNotIn(protected, message)
            with conn.cursor() as cur:
                cur.execute("SELECT notice_id::text, member_ref FROM "
                            "spine.restore_reach_tasks WHERE tenant_id = %s "
                            "ORDER BY notice_id, member_ref", (T_END,))
                self.assertEqual(cur.fetchall(), [(good, "rr-supp-clean")])
            with self.assertLogs("packages.spine.notify.restore_reach",
                                 "ERROR"):
                counts = worker._sweep(conn, tenant_id=T_END, now=NOW)
            self.assertEqual(counts["refused"], 2)
            self.assertEqual(counts["standing"], 1)
            self.assertEqual(counts["unreadable_notices"], 1)
        finally:
            conn.close()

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
        *"pages the named human immediately at timeout"*. The page
        lane (2026-08-28) carries no ruled trigger for the high-need
        class — where that page lands is his fork, ⚑ on
        sheets/PAGE_LANE.md — so the page IS still this mark, and a mark
        that is wrong in the safe-looking direction (false) is the §5.5
        most-at-risk person going into the queue as ordinary.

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

    def test_a_WIRE_REFUSED_send_opens_the_task_with_NO_CLOCK(self):
        """**FOUNDER RULING R6, FLAG 2 (2026-08-12):** *"a wire-refused
        send opens the task IMMEDIATELY"*. The provider refused the send
        at the wire (`sending → failed`, `send.py:644-648`), so the row
        never reached an accept rung, so it has no `accepted_at` and NO
        CLOCK CAN EVER ELAPSE FROM IT.

        RED-FIRST against the pre-R6 module: this person did not derive at
        all — the machine knew instantly it had not reached them and told
        no human, which is the gap the flag named.

        **AND THE SEAM WITH R5 IS WITNESSED, NOT ASSUMED — the one place
        this build reconciled two rulings and the founder should see how.**
        R6 says a wire refusal opens the task immediately; R5 says an
        ORDINARY person opens only when ALL channels have lapsed. Read
        strictly against each other they collide on one shape: an ordinary
        person whose SMS was refused while the fallback email is still in
        flight. This build resolves it by making the REFUSAL close its own
        channel instantly (no clock waited, which is R6's whole point) and
        letting R5 decide how many closed channels open a task — so
        `rr-wire-alone` (every channel refused) opens NOW under either
        ruling, `rr-wire-hn` (high-need, one refused) opens NOW, and
        `rr-wire-fallback` waits for the email the cascade is still
        driving. The alternative reading — any refusal opens any task at
        once — would re-create for the cascade's ordinary shape exactly
        the queue noise R5 was ruled to remove.

        SABOTAGE (`d.state = 'failed'` dropped from `_CLOSED`): all three
        people vanish and the wire refusal is invisible again."""
        n = self._notice("wire", members=["rr-wire-alone",
                                          "rr-wire-fallback"],
                         declared=["rr-wire-hn"])
        # THE BYTES NEVER LEFT: no accept moment, ever.
        self._row(n, "rr-wire-alone", "sms", "failed",
                  detail="provider refused: endpoint unroutable")
        self._row(n, "rr-wire-hn", "sms", "failed",
                  detail="provider refused: endpoint unroutable")
        self._row(n, "rr-wire-hn", "email", "dispatched", ago_minutes=16)
        self._row(n, "rr-wire-fallback", "sms", "failed",
                  detail="provider refused: endpoint unroutable")
        self._row(n, "rr-wire-fallback", "email", "dispatched",
                  ago_minutes=16)

        rows = derive_unreached(self.conn, tenant_id=T1, notice_id=n)
        found = self._people(rows)
        reasons = {r["member_ref"]: r["reason"] for r in rows}
        self.assertIn("rr-wire-alone", found,
                      "a send the wire REFUSED left this person unreached "
                      "with no clock that can ever elapse — R6 flag 2 says "
                      "the task opens now, and nothing opened")
        self.assertEqual(reasons.get("rr-wire-alone"), "channel_failed",
                         "the refusal must be recorded as a dead channel, "
                         "never as a clock that ran out — no clock ran")
        self.assertIn("rr-wire-hn", found,
                      "a HIGH-NEED person with a refused channel waits for "
                      "nothing (R5's earliest-lapse leg + R6 flag 2)")
        self.assertNotIn("rr-wire-fallback", found,
                         "R5: this ordinary person's fallback email is 16 "
                         "minutes into a live hour and the cascade is still "
                         "driving it. If this derives, the R5/R6 seam moved "
                         "and the founder's queue-noise ruling with it")

    def test_the_TASK_OPENING_SEALS_the_ratified_word(self):
        """**FOUNDER RULING R6, FLAG 3 (2026-08-12):** *"task-opening
        seals a minted `restore_reach.opened` event"* — the word he minted
        against the flag this module carried (*"IT SEALS NOTHING"*), landed
        in 0094.

        **STAGED IS NOT SEALED, so this witness FOLDS.** The staged row
        proves the worker wrote something; only `fold_staging` proves the
        closed vocabulary ADMITS it — the `events_literal_fkey` and 0002's
        `card_scope` CHECK both have to pass, and the second is why the
        seal carries the notice's own card (`restore_reach.*` is not one of
        the four system-scoped namespaces). A quarantined row would count
        as folded and seal nothing, so the event is read back out of
        `spine.events` by name.

        RED-FIRST against the pre-0094 tree twice over: the literal did not
        exist (FK refusal) and the worker staged nothing.

        SABOTAGE (the `event_staging` INSERT dropped): nothing is sealed
        and this goes red. SABOTAGE (the seal moved outside the
        `if row is not None`): the re-sweep leg goes red — a sweep that
        opens nothing would seal a record of the worker running."""
        n = self._notice("seal", members=["rr-sealed"])
        self._row(n, "rr-sealed", "email", "dispatched", ago_minutes=61)
        out = open_restore_reach_tasks(self.conn, tenant_id=T1, notice_id=n)
        task_id = out[0]["task_id"]
        fold_staging(self.conn, tenant_id=T1)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT e.card_id, e.actor_type, e.actor_ref, e.payload, "
                "  (SELECT n.card_id FROM spine.notices n "
                "     WHERE n.notice_id = %s) "
                "FROM spine.events e WHERE e.tenant_id = %s "
                "AND e.literal = 'restore_reach.opened' "
                "AND e.payload->>'task_id' = %s", (n, T1, task_id))
            sealed = cur.fetchall()
        self.assertEqual(len(sealed), 1,
                         "opening a task sealed no `restore_reach.opened` "
                         "event — the task row is back to being the only "
                         "record of the last inch")
        card_id, actor_type, actor_ref, payload, notice_card = sealed[0]
        self.assertEqual(card_id, notice_card,
                         "the seal did not carry the NOTICE'S OWN card — a "
                         "card-free `restore_reach.*` seal is refused by "
                         "card_scope, and a wrong card files a person's "
                         "last inch under another incident")
        self.assertEqual((actor_type, actor_ref),
                         ("system_job", "notify.restore_reach"),
                         "the sweep is the machine's act and must say so: a "
                         "named human enters when they RESOLVE the task")
        self.assertEqual(
            {k: payload[k] for k in ("member_ref", "reason", "high_need")},
            {"member_ref": "rr-sealed", "reason": "unreached_timeout",
             "high_need": False},
            "the seal must carry the task's identity, the reason it opened "
            "and the high-need mark — a seal that says only 'a task opened' "
            "cannot be read back as the record of THIS person's last inch")

        # …and a re-sweep, which opens nothing, seals nothing.
        open_restore_reach_tasks(self.conn, tenant_id=T1, notice_id=n)
        fold_staging(self.conn, tenant_id=T1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.events WHERE "
                        "tenant_id = %s AND literal = 'restore_reach.opened' "
                        "AND payload->>'member_ref' = 'rr-sealed'", (T1,))
            self.assertEqual(cur.fetchone()[0], 1,
                             "an idempotent re-sweep sealed a SECOND event "
                             "for a task that was already standing — the "
                             "chain would fill with a record of the worker "
                             "running, not of anything happening")

    def test_HIGH_NEED_is_the_DECLARED_class_and_R6_PINS_it(self):
        """**FOUNDER RULING R6, FLAG 6 (2026-08-12):** *"high_need ==
        declared until criteria-engine v2"*. Pinned in BOTH directions,
        because the mark is what his page rides on and a silent
        reclassification would move who the most-at-risk people are
        without anyone ruling it.

        The identity has two halves and both are asserted: the ratified
        ontology rule that MAKES it true (`declared_depends_on.
        high_need_on_blocks`, one release-wide boolean — `people.py:532`
        applies it to every declaration holder), and the mark as it lands
        on real tasks (exactly the declaration holder, never the
        membership-only person).

        **IF THIS GOES RED, IT IS NOT A BUG TO FIX HERE.** Changing who
        counts as high-need is a criteria-engine v2 act with the founder's
        ruling behind it; the fix is a new ruling and a new pin in the same
        commit, never a quiet edit to this expectation."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT rule FROM graph.edge_expansion WHERE "
                        "release_id = %s AND edge_type = "
                        "'declared_depends_on'", (self.ontology,))
            rule = cur.fetchone()
        self.assertIsNotNone(rule, "the ratified `declared_depends_on` rule "
                                   "is gone — §5.5 step 4 has no law behind "
                                   "it and every holder reads NOT high-need")
        self.assertIs(
            rule[0].get("high_need_on_blocks"), True,
            "R6 (2026-08-12) pins high_need == declared until "
            "criteria-engine v2: the ratified ontology says a declared "
            "dependency does NOT make its holder high-need, so the "
            "most-at-risk class just changed size. The lawful door is "
            "criteria-engine v2 with his ruling — not this rule quietly "
            "moving under the same release")

        n = self._notice("pin", members=["rr-pin-member"],
                         declared=["rr-pin-declared"])
        self._row(n, "rr-pin-member", "email", "dispatched", ago_minutes=61)
        self._row(n, "rr-pin-declared", "email", "dispatched", ago_minutes=61)
        open_restore_reach_tasks(self.conn, tenant_id=T1, notice_id=n)
        self.assertEqual(
            {ref for ref, _reason, high in self._open_tasks(n) if high},
            {"rr-pin-declared"},
            "R6's pin: the high-need class is EXACTLY the declared-"
            "dependency holders. Either a membership-only person became "
            "most-at-risk or a declaration holder stopped being one — both "
            "are criteria-engine v2's to rule, and neither may arrive as a "
            "diff nobody had to sign")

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

    # ── P2-2 · ONE BROKEN NOTICE IS NOT A BROKEN CAMPUS ─────────────────
    def _p22_campus(self):
        """A campus of this witness's own: its own connection, its own
        session tenant, its own graph. Returns the connection."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'restore-reach-p22','Restore Reach "
                "P22 College',true) ON CONFLICT DO NOTHING", (T_P22,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (T_P22,))
            seed_approver_cur(cur, T_P22, APPROVER)
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T_P22, RELEASE, self.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"p22"}'))
            for sfx in ("p22a", "p22b", "p22g"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}') "
                    "ON CONFLICT DO NOTHING",
                    (T_P22, RELEASE, self.ontology, f"space-rr-{sfx}",
                     f"Reach Hall {sfx}"))
        return conn

    def test_ONE_GHOST_NOTICE_DOES_NOT_DENY_THE_WHOLE_CAMPUS_SWEEP(self):
        """**P2-2 — THE NEVER-DROP MODULE COULD DROP EVERYONE AT ONCE**
        (ARC-β door docket, cured at C2-1's entry-condition door
        2026-08-13).

        `_high_need` was consulted for every notice inside ONE dict
        comprehension, so a single ghost row — a delivery for someone the
        sealed snapshot never signed — raised out of `derive_unreached`
        wholesale. Every unreached person on every OTHER notice on that
        campus then went untasked, silently, and the sweep looked like a
        campus with nobody unreached: the exact failure this module exists
        to prevent, at the widest possible scale.

        **WHAT THE CURE MAY NOT DO IS TURN THE REFUSAL INTO A SKIP.** The
        person behind a ghost row is precisely who needs a human — a record
        the machine cannot read is not a person who is fine — so the
        refusal stays a refusal: it is LOGGED at ERROR, and every candidate
        on the refused notice comes back carrying `refused` with no task,
        no reason and no `high_need`, because inventing any of those three
        is the silent downgrade `_high_need` refuses in the first place.

        RED-first: restore the campus-wide raise (put `_high_need` back in
        one comprehension) and the two clean people vanish from the sweep
        entirely — the assertion below goes RED on a `ValueError` where a
        task should be.

        **AND SINCE γ-D2 (ruled C3-4) THIS WITNESS ALSO HOLDS THE LOG'S
        SHAPE**, in leg 4: the refusal names the notice and a count and
        carries no `member_ref` at all, while the RETURN still names every
        person. RED-first for that half: put `exc` back into the log's
        format arguments and leg 4's `assertFalse` goes RED naming the ref
        that escaped."""
        conn = self._p22_campus()
        clean = {"p22a": "p22-clean-alvarez", "p22b": "p22-clean-boateng"}
        notices = {}
        for sfx, ref in clean.items():
            n = self._notice(sfx, members=[ref], conn=conn, tenant=T_P22)
            self._row(n, ref, "email", "dispatched", ago_minutes=61,
                      conn=conn, tenant=T_P22)
            notices[sfx] = n
        # THE GHOST NOTICE: one person the snapshot signed, and one it never
        # did — the shape `test_a_GHOST_recipient_REFUSES…` drives one notice
        # at a time, here sitting on a campus that has other work to do.
        ghost_n = self._notice("p22g", members=["p22-signed-castellanos"],
                               conn=conn, tenant=T_P22)
        self._row(ghost_n, "p22-signed-castellanos", "email", "dispatched",
                  ago_minutes=61, conn=conn, tenant=T_P22)
        self._row(ghost_n, "p22-ghost-delacroix", "email", "dispatched",
                  ago_minutes=61, conn=conn, tenant=T_P22)

        with self.assertLogs("packages.spine.notify.restore_reach",
                             "ERROR") as logged:
            swept = {(o["notice_id"], o["member_ref"]): o
                     for o in open_restore_reach_tasks(conn, tenant_id=T_P22)}

        # 1 · THE CLEAN NOTICES SWEPT. This is the whole cure: before it,
        # this dict was never built because the call raised.
        for sfx, ref in clean.items():
            row = swept[(notices[sfx], ref)]
            self.assertTrue(
                row["opened"],
                f"{ref} was not tasked — a broken notice elsewhere on the "
                "campus denied a person who has nothing to do with it")
            # `["refused"]` since F-09 (2026-08-21): the key is on every
            # row now, so this asserts the VALUE is None rather than
            # tolerating an absent key — the workaround was hiding the
            # asymmetry it was written for.
            self.assertIsNone(row["refused"])
            self.assertEqual(
                self._open_tasks_on(conn, notices[sfx]),
                [(ref, "unreached_timeout", False)],
                "the clean notice's task did not land in the table")

        # 2 · THE GHOST'S NOTICE REFUSED, LOUDLY, AND NAMED THE PERSON.
        ghost = swept[(ghost_n, "p22-ghost-delacroix")]
        self.assertIn(
            "p22-ghost-delacroix", ghost["refused"] or "",
            "the refusal that came back does not name the person it cannot "
            "class — a scoped refusal nobody can act on is a skip with a "
            "longer message")
        self.assertFalse(ghost["opened"])
        self.assertIsNone(ghost["task_id"])
        self.assertIsNone(ghost["reason"],
                          "a reason word was invented for a person the "
                          "sealed record cannot classify")
        self.assertIsNone(ghost["high_need"],
                          "the most-at-risk flag was decided for someone the "
                          "traces refuse to place — the silent downgrade")

        # 3 · AND NOBODY ELSE ON THAT NOTICE WAS QUIETLY DROPPED. The person
        # the snapshot DID sign is on a notice whose classification failed,
        # so no clock can be chosen for them either; they surface refused
        # rather than vanishing, which is the safe direction of an
        # unreadable record.
        self.assertIsNotNone(
            swept[(ghost_n, "p22-signed-castellanos")]["refused"],
            "a person on the refused notice came back as if nothing was "
            "wrong, or did not come back at all")
        self.assertEqual(
            self._open_tasks_on(conn, ghost_n), [],
            "a task was written on a notice whose classification refused — "
            "the half-built queue that reads exactly like a finished one")

        # 4 · THE LOG IS THE 'VISIBLY' HALF — AND IT NAMES THE RECORD, NEVER
        # THE PERSON (γ-D2, ruled C3-4 at THE THIRD COUNCIL 2026-08-13:
        # *"notice_id+count in logs; refs stay in the return"*).
        #
        # **THIS ASSERTION USED TO REQUIRE THE OPPOSITE, AND THE INVERSION IS
        # HIS RULING RATHER THAN A RELAXATION.** What stood here was
        # `assertTrue(any("p22-ghost-delacroix" in line …))` — it held the
        # loudness half and, in doing so, PINNED a person's ref into a
        # process log. γ-D2 was the open question about exactly that trade,
        # and the ruling took both halves: loud, and person-free. So the one
        # assertion becomes three, and every one of them can fail:
        #   * the refusal is still LOGGED at ERROR (the `assertLogs` context
        #     above fails the test outright if nothing is);
        #   * it names the NOTICE, so an operator can act on it;
        #   * it carries a COUNT and no `member_ref` — the strictly stronger
        #     claim, and the one the old line made impossible.
        # The person is still returned (assertion 2 above reads
        # `ghost["refused"]` and requires the ref IN IT), so the surface that
        # owes a human their name still gets it. Nothing was dropped: what
        # was one check is now a check on the log's loudness, a check on its
        # usefulness, and a check on its silence about people.
        self.assertTrue(
            any(ghost_n in line for line in logged.output),
            f"the refusal did not name the NOTICE — a log line an operator "
            f"cannot act on is not the loud half: {logged.output}")
        self.assertTrue(
            any("1 person(s)" in line for line in logged.output),
            f"the refusal did not carry the COUNT that replaced the refs — "
            f"a scale nobody can read is not a substitute: {logged.output}")
        for ref in ("p22-ghost-delacroix", "p22-signed-castellanos"):
            self.assertFalse(
                any(ref in line for line in logged.output),
                f"{ref} reached the process log — γ-D2's whole point is that "
                f"a log lands outside every access control this repo has: "
                f"{logged.output}")

    def _open_tasks_on(self, conn, notice):
        with conn.cursor() as cur:
            cur.execute(
                "SELECT member_ref, reason, high_need FROM "
                "spine.restore_reach_tasks WHERE tenant_id = %s AND "
                "notice_id = %s AND resolved_at IS NULL ORDER BY member_ref",
                (T_P22, notice))
            return cur.fetchall()

    def test_a_NON_IMMEDIATE_ruling_REFUSES_because_nothing_can_honor_it(self):
        """The two behaviour rows are read, not decoration. There is no
        delayed-open mechanism, and the page lane (2026-08-28) carries no
        ruled trigger for these rows, so a row that said "wait 5 minutes"
        could only be silently ignored — and a policy row an operator
        sets that the machine ignores is worse than no row at all."""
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


    def test_expired_dispatch_tasks_each_unreached_signed_person_and_pages_high_need(self):
        """The public expiry sweep must recover attempt-zero and mixed-channel
        people from the signed audience, with one person-grain task each."""
        notice = self._notice(
            "fex", members=["rr-fex-zero", "rr-fex-mixed", "rr-fex-reached"],
            declared=["rr-fex-high", "rr-fex-revoked"])
        self._row(notice, "rr-fex-mixed", "sms", "queued")
        self._row(notice, "rr-fex-mixed", "email", "outcome_ambiguous")
        self._row(notice, "rr-fex-reached", "sms", "gateway_accepted",
                  ago_minutes=1)
        self._row(notice, "rr-fex-revoked", "sms", "queued")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.declared_dependencies SET "
                        "revoked_at = now() WHERE tenant_id = %s "
                        "AND member_ref = 'rr-fex-revoked'", (T1,))
            cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = clock_timestamp() WHERE tenant_id = %s "
                        "AND notice_id = %s", (T1, notice))
        ended = expire_due_notices(self.conn, tenant_id=T1, now=NOW)
        self.assertEqual([(e["notice_id"], e["state"]) for e in ended],
                         [(notice, "dispatch_expired")])
        first = open_restore_reach_tasks(self.conn, tenant_id=T1,
                                         notice_id=notice)
        self.assertEqual({r["member_ref"] for r in first},
                         {"rr-fex-zero", "rr-fex-mixed", "rr-fex-high"})
        self.assertEqual(self._open_tasks(notice),
                         [("rr-fex-high", "dispatch_expired", True),
                          ("rr-fex-mixed", "dispatch_expired", False),
                          ("rr-fex-zero", "dispatch_expired", False)])
        self.assertTrue(all(not r["opened"] for r in
                            open_restore_reach_tasks(self.conn, tenant_id=T1,
                                                     notice_id=notice)))
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
                        "VALUES (%s,'fictional-night-seat') "
                        "ON CONFLICT DO NOTHING", (T1,))
            cur.execute("SELECT task_id FROM spine.restore_reach_tasks "
                        "WHERE tenant_id = %s AND notice_id = %s "
                        "AND member_ref = 'rr-fex-high'", (T1, notice))
            high_task = cur.fetchone()[0]
        sweep_pages(self.conn, tenant_id=T1,
                    window_at=lambda _: "business_hours")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.pages WHERE tenant_id = %s "
                        "AND subject_kind = 'restore_reach_high_need' "
                        "AND subject_id = %s", (T1, high_task))
            self.assertEqual(cur.fetchone()[0], 1)

    def test_unreadable_terminal_snapshot_reports_refusal_and_sweeps_other_notice(self):
        """Malformed sealed pointers and need flags refuse their own notice;
        the other notice still opens its person-grain task on this beat."""
        conn = self._isolated_campus(
            T_TERM, "restore-reach-terminal",
            ("fexbadread", "fexbadbool", "fexgoodread"))
        try:
            def malformed(sfx, member, *, invalid_boolean):
                original = self._notice(sfx, members=[member], conn=conn,
                                        tenant=T_TERM)
                with conn.cursor() as cur:
                    cur.execute("SELECT n.card_id, n.audience_idx, "
                                "a.artifact->>'snapshot_id' FROM spine.notices n "
                                "JOIN spine.approvals a ON a.approval_id = n.approval_id "
                                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                                (T_TERM, original))
                    card, audience_idx, original_snapshot = cur.fetchone()
                    snapshot_ref = "private-rr-fex-badread"
                    if invalid_boolean:
                        cur.execute(
                            "INSERT INTO spine.impact_snapshots "
                            "(tenant_id,card_id,criteria_version,graph_release_ref,"
                            "memberships_digest,threshold_versions,recipient_count,"
                            "inclusion_traces) "
                            "SELECT tenant_id,card_id,criteria_version,graph_release_ref,"
                            "memberships_digest,threshold_versions,recipient_count,"
                            "jsonb_set(inclusion_traces,'{0,high_need}',"
                            "'\"private-rr-fex-badbool\"'::jsonb) "
                            "FROM spine.impact_snapshots WHERE tenant_id = %s "
                            "AND snapshot_id = %s::uuid RETURNING snapshot_id",
                            (T_TERM, original_snapshot))
                        snapshot_ref = str(cur.fetchone()[0])
                    cur.execute(
                        "INSERT INTO spine.approvals (tenant_id,card_id,"
                        "approver_ref,reason,rendering_hash,artifact) "
                        "VALUES (%s,%s,'dean-rivera','fictional malformed witness',"
                        "%s,%s::jsonb) RETURNING approval_id",
                        (T_TERM, card, b"\x00",
                         json.dumps({"snapshot_id": snapshot_ref})))
                    approval_id = cur.fetchone()[0]
                    cur.execute(
                        "INSERT INTO spine.notices (tenant_id,card_id,audience_idx,"
                        "state,owner_ref,approval_id,expiry) "
                        "VALUES (%s,%s,%s,'dispatching','ops-lead',%s,"
                        "clock_timestamp()) RETURNING notice_id",
                        (T_TERM, card, audience_idx, approval_id))
                    return str(cur.fetchone()[0])

            bad_uuid = malformed("fexbadread", "rr-fex-badread",
                                 invalid_boolean=False)
            bad_boolean = malformed("fexbadbool", "rr-fex-badbool",
                                    invalid_boolean=True)
            good = self._notice("fexgoodread", members=["rr-fex-goodread"],
                                conn=conn, tenant=T_TERM)
            with conn.cursor() as cur:
                cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                            "expiry = clock_timestamp() WHERE tenant_id = %s "
                            "AND notice_id = %s", (T_TERM, good))
            ended = expire_due_notices(conn, tenant_id=T_TERM)
            self.assertEqual({e["notice_id"] for e in ended},
                             {bad_uuid, bad_boolean, good})
            with self.assertLogs("packages.spine.notify.restore_reach",
                                 "ERROR") as logged:
                result = worker._sweep(conn, tenant_id=T_TERM, now=NOW)
            self.assertEqual(result["unreadable_notices"], 2)
            self.assertEqual(result["opened"], 1)
            messages = "\n".join(logged.output)
            self.assertIn(bad_uuid, messages)
            self.assertIn(bad_boolean, messages)
            for protected in ("private-rr-fex-badread",
                              "private-rr-fex-badbool", "rr-fex-badread",
                              "rr-fex-badbool", "rr-unknown"):
                self.assertNotIn(protected, messages)
            with conn.cursor() as cur:
                cur.execute("SELECT notice_id::text, member_ref FROM "
                            "spine.restore_reach_tasks WHERE tenant_id = %s "
                            "AND notice_id = ANY(%s::uuid[])",
                            (T_TERM, [bad_uuid, bad_boolean, good]))
                self.assertEqual(cur.fetchall(), [(good, "rr-fex-goodread")])
        finally:
            conn.close()

if __name__ == "__main__":
    unittest.main()
