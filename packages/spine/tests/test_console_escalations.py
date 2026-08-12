"""PILOT ARC · SAFETY FORK #2 — THE LAST INCH, READ AND WITNESSED.

`console/escalation_read.py` is the read behind the console surface that makes
an unreached HIGH-NEED person land LOUDLY on the operator's seat — the CARE
half of the loop, the mark `notify/restore_reach.py` set (`high_need = true`)
finally surfaced to the named human (ARCHITECTURE.md:803-807; NOT a pretended
NOC, canon §8.4). This file holds the properties the surface cannot hold for
itself:

  1. an unreached HIGH-NEED person APPEARS, flagged — and a REACHED person
     does NOT (the read is the open queue, not the roster);
  2. a survives-suppression obligation appears carrying its REASON;
  3. the read carries the notice's OWN context from the record, inventing
     nothing;
  4. HIGH-NEED sorts FIRST — the loud ones the founder pages are what the
     seat meets first;
  5. a RESOLVED task DROPS OUT — this is the live work, not a history;
  6. the measured console-reader refusal: `spine_console_reader` is denied on
     the task tables, which is WHY this reads as the connected role;
  7. an UNSET tenant GUC REFUSES rather than reading the calm empty — the
     silent-zero that would read as the best possible news.

These went RED against the tree before `console/escalation_read.py` existed
(ImportError), and each sabotage named below was run against the finished
module and restored.
"""
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console.escalation_read import read_escalations  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "escalation-read-graph/v1"
NOW = datetime(2026, 8, 11, 14, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"


class Escalations(unittest.TestCase):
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
                "2026-08-11)','2026-08-11','the last-inch campus')",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"esc"}'))
            for sfx in ("mix", "supp", "sort", "resolve", "guc"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, f"space-esc-{sfx}",
                     f"Reach Hall {sfx}"))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    # ── fixtures (the restore-reach witnesses' own, minimally) ───────────
    def _notice(self, sfx, members=(), declared=()):
        """An APPROVED notice whose sealed snapshot signed exactly these
        people — the real assess → approve path, because `high_need` is only
        readable through the approval's own `inclusion_traces`."""
        space = f"space-esc-{sfx}"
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
                cur.execute(
                    "INSERT INTO spine.declared_dependencies (tenant_id, "
                    "member_ref, target_ref, target_kind, relation, "
                    "placed_at) VALUES (%s,%s,%s,'space','depends on it',%s)",
                    (T1, ref, space, NOW - timedelta(days=5)))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Reach Hall")
        return drafted["notice_id"]

    def _row(self, notice, ref, channel, state, *, ago_minutes=None,
             detail=None):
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

    def _read(self):
        return read_escalations(self.conn, tenant_id=T1).escalations

    def _by_ref(self, escalations):
        return {e.member_ref: e for e in escalations}

    # ── the witnesses ────────────────────────────────────────────────────

    def test_a_HIGH_NEED_person_APPEARS_flagged_and_a_REACHED_one_does_NOT(self):
        """The whole point of the arc: the unreached HIGH-NEED person the
        founder's ruling pages lands on the seat, MARKED — and the person the
        machine DID reach is not on it, because a last-inch queue that listed
        the reached would send a human chasing someone who is fine.

        SABOTAGE (the read drops `high_need` / hardcodes it false): the
        high-need person still appears, but `high_need` reads False and this
        witness goes red — the surface's amber loudness rides on exactly this
        boolean. SABOTAGE (`resolved_at IS NULL` dropped, or the reached
        person tasked): the reached person appears and the read is no longer
        the open queue."""
        n = self._notice("mix",
                         members=["esc-plain", "esc-reached"],
                         declared=["esc-hn"])
        # HIGH-NEED (a declared dependency, §5.5's most-at-risk), timed out.
        self._row(n, "esc-hn", "email", "dispatched", ago_minutes=61)
        # ORDINARY unreached — the positive control that proves the read works
        # (a read returning [] would satisfy every assertNotIn below).
        self._row(n, "esc-plain", "email", "dispatched", ago_minutes=61)
        # REACHED — their mail server accepted it; no task is ever opened.
        self._row(n, "esc-reached", "email", "gateway_accepted",
                  ago_minutes=180)
        open_restore_reach_tasks(self.conn, tenant_id=T1, notice_id=n)

        found = self._by_ref(self._read())
        self.assertIn("esc-hn", found, "the unreached high-need person is not "
                      "on the seat — the whole arc's failure")
        self.assertTrue(found["esc-hn"].high_need,
                        "the high-need person appears but is not FLAGGED — the "
                        "amber the surface earns rides on this boolean")
        self.assertIn("esc-plain", found, "the ordinary unreached person is "
                      "the positive control and it must appear")
        self.assertFalse(found["esc-plain"].high_need,
                         "an ordinary unreached person was flagged high-need — "
                         "a stuck-true would make every row loud")
        self.assertNotIn("esc-reached", found,
                         "a REACHED person is on the last-inch queue — the "
                         "read shows the roster, not the open work")

    def test_a_SUPPRESSED_obligation_APPEARS_with_its_REASON(self):
        """Canon's endpoint-invalidation law (ARCHITECTURE.md:462-475): the
        obligation SURVIVES a suppression and opens a restore-reach task. It
        surfaces here carrying `endpoint_suppressed` — a human working the
        last inch needs to know there is no endpoint, not that a clock ran
        out. DON'T 5: the reason is never bare."""
        n = self._notice("supp", members=["esc-supp"])
        self._row(n, "esc-supp", "sms", "endpoint_suppressed",
                  detail="no_endpoint")
        open_restore_reach_tasks(self.conn, tenant_id=T1, notice_id=n)

        found = self._by_ref(self._read())
        self.assertIn("esc-supp", found,
                      "a survives-suppression obligation did not surface — a "
                      "person still owed the notice fell off the seat")
        self.assertEqual(found["esc-supp"].reason, "endpoint_suppressed",
                         "the task surfaced without the reason it opened — the "
                         "human cannot tell a dead endpoint from a dead clock")

    def test_the_read_carries_the_NOTICES_OWN_CONTEXT_from_the_record(self):
        """Nothing invented: the notice's own owner and state travel from
        `spine.notices` onto the escalation, so the operator knows WHICH
        incident this person is owed. `owner_ref` is the fixture's `ops-lead`
        and the notice is `notice_active` after approval — read off the
        record, never faked.

        The unresolvable-context branch (a `None` owner/state) is NOT
        witnessed because 0091's FK makes it unreachable — the read
        LEFT-joins so such a task would still SURFACE rather than be dropped
        (hiding an unreached person is the one failure this surface exists to
        prevent), and that arm is named defensive in the module rather than
        witnessed against an impossible row (the `confession.py` idiom)."""
        n = self._notice("sort", members=["esc-ctx"])
        self._row(n, "esc-ctx", "email", "dispatched", ago_minutes=61)
        open_restore_reach_tasks(self.conn, tenant_id=T1, notice_id=n)

        e = self._by_ref(self._read())["esc-ctx"]
        self.assertEqual(e.notice_owner_ref, "ops-lead",
                         "the notice's owner did not travel — the context is "
                         "invented or missing rather than read from the record")
        self.assertEqual(e.notice_id, str(n))
        self.assertIsNotNone(e.notice_state,
                             "the notice's state is absent — an INNER join "
                             "would have dropped the person; the read must "
                             "LEFT-join and carry the context")
        self.assertFalse(e.notice_harm_correction,
                         "an ordinary notice read as a harm correction")

    def test_HIGH_NEED_sorts_FIRST_the_loud_ones_the_seat_meets_first(self):
        """The read orders `high_need DESC, opened_at ASC` — the most-at-risk
        person the founder pages is the FIRST thing the seat meets. A queue
        that buried the high-need person under ordinary ones would be a page
        that does not page.

        SABOTAGE (`ORDER BY high_need DESC` dropped): the two rows come back
        in member-ref order and this witness goes red."""
        n = self._notice("resolve",
                         members=["aaa-ordinary"], declared=["zzz-highneed"])
        # names chosen so member-ref order (a < z) is the OPPOSITE of the
        # high-need-first order — the only way this test can tell them apart.
        self._row(n, "aaa-ordinary", "email", "dispatched", ago_minutes=61)
        self._row(n, "zzz-highneed", "email", "dispatched", ago_minutes=61)
        open_restore_reach_tasks(self.conn, tenant_id=T1, notice_id=n)

        order = [e.member_ref for e in self._read()
                 if e.member_ref in ("aaa-ordinary", "zzz-highneed")]
        self.assertEqual(order, ["zzz-highneed", "aaa-ordinary"],
                         "high-need did not sort first — the person the ruling "
                         "pages is buried under an ordinary one")

    def test_a_RESOLVED_task_DROPS_OUT_of_the_open_queue(self):
        """This is the LIVE work, not a history. A task a human has worked
        (`resolved_at` set) stops standing on the seat — otherwise the queue
        never empties and the calm best-state (§7.1) can never be true."""
        n = self._notice("guc", members=["esc-worked"])
        self._row(n, "esc-worked", "email", "dispatched", ago_minutes=61)
        open_restore_reach_tasks(self.conn, tenant_id=T1, notice_id=n)
        self.assertIn("esc-worked", self._by_ref(self._read()))

        # a named human works it (the phase-3 act, stood in here by a direct
        # write — this witness proves the READ honours `resolved_at`).
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.restore_reach_tasks SET "
                        "resolved_at = now() WHERE tenant_id = %s AND "
                        "notice_id = %s AND member_ref = 'esc-worked'", (T1, n))
        self.assertNotIn("esc-worked", self._by_ref(self._read()),
                         "a resolved task still stands on the seat — the read "
                         "shows history, not the open work")

    def test_spine_console_reader_is_DENIED_on_the_task_tables(self):
        """THE MEASURED REFUSAL, recorded as a live assertion rather than a
        comment. `spine_console_reader` (0015) holds SELECT on four `console.`
        views and no base table — so `spine.restore_reach_tasks` and
        `spine.notices` are outside its grants, which is WHY this read runs as
        the connected role with an explicit tenant predicate (the
        `console/ledger.py` precedent). **The day a migration grants the role
        these tables, this test goes RED** and whoever sees it should move
        `read_escalations` onto the reduced role.

        The probe needs the transaction: on an autocommit connection `SET
        LOCAL ROLE` is scoped to a transaction that ends with the statement,
        so the SELECT would run back as the superuser and measure nothing
        (the `test_console_ledger.py` lesson)."""
        for table in ("restore_reach_tasks", "notices"):
            with psycopg.connect(db_util.DSN, autocommit=True) as probe:
                with probe.transaction():
                    with probe.cursor() as cur:
                        cur.execute("SET LOCAL ROLE spine_console_reader")
                        with self.assertRaises(
                                psycopg.errors.InsufficientPrivilege,
                                msg=f"spine_console_reader can now read "
                                    f"spine.{table} — a grant landed, so "
                                    f"escalation_read.py should read under the "
                                    f"role and its docstring is now wrong"):
                            cur.execute(f"SELECT 1 FROM spine.{table} LIMIT 1")

    def test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY(self):
        """`restore_reach_tasks` is FORCE-RLS: on a connection whose
        `app.tenant_id` is unset, RLS returns ZERO rows and this read would
        report "no one is unreached" — the silent zero that reads as the best
        possible news, on the one surface where a false calm hides a person
        the machine did not reach. `read_escalations` calls
        `assert_session_tenant`, so the unset GUC refuses LOUDLY (naming the
        GUC) instead.

        The counterfactual is load-bearing: WITH the tenant set, the same read
        on the same data sees the task — so an assert that always raised could
        not pass the second half."""
        n = self._notice("mix", members=["esc-guc"])
        self._row(n, "esc-guc", "email", "dispatched", ago_minutes=61)
        open_restore_reach_tasks(self.conn, tenant_id=T1, notice_id=n)

        bare = psycopg.connect(db_util.DSN, autocommit=True)  # GUC unset
        try:
            with self.assertRaises(ValueError) as caught:
                read_escalations(bare, tenant_id=T1)
            self.assertIn("app.tenant_id", str(caught.exception),
                          "the refusal does not name the GUC an operator must "
                          "set — a psycopg error that never says app.tenant_id "
                          "tells them nothing")
            with bare.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
            refs = {e.member_ref for e in read_escalations(
                bare, tenant_id=T1).escalations}
            self.assertIn("esc-guc", refs,
                          "the same read read empty even WITH the tenant set — "
                          "the refusal was masking a real read failure")
        finally:
            bare.close()


if __name__ == "__main__":
    unittest.main()
