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
  5. a task a named human CLOSES THROUGH THE ROUTE drops out — this is the
     live work, not a history — and the seal of the closing SURVIVES it;
  6. the measured console-reader refusal: `spine_console_reader` is denied on
     the task tables, which is WHY this reads as the connected role;
  7. an UNSET tenant GUC REFUSES rather than reading the calm empty — the
     silent-zero that would read as the best possible news.

These went RED against the tree before `console/escalation_read.py` existed
(ImportError), and each sabotage named below was run against the finished
module and restored.

**AND SINCE R4a THIS FILE ALSO HOLDS THE ACT** (founder ruling, frontier
council 2026-08-12: *"the RESOLVE act behind require_operator — named human
closes the last inch, reasoned, sealed"*). The act's witnesses live here
rather than in a new module because everything they need is already
standing: the TestClient, the real login seam, the production task-opening
path, and the rival campus `_seed_campus` mints for the isolation proof. The
properties, in the last section:

  * the act CLOSES the task, and the permanent record names the SESSION's
    operator — never a string a caller supplied;
  * the seal FOLDS ONCE into the chain, as a HUMAN's act;
  * every refusal is its own honest answer — 401 flat and naming nobody, 422
    for a body smuggling a resolver, 422 for a blank reason, 409 for a second
    close (naming the OPERATOR who already walked it, never the person), and
    the FLAT 404 for a task this seat cannot see, which leaves the other
    campus's task standing;
  * the schema refuses a close with no human behind it (0095's CHECK);
  * the act refuses a caller-owned transaction (ARC-β door P2-1).
"""
import inspect
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.api.console_api import (  # noqa: E402
    ResolveIn, console_resolve_escalation)
from packages.spine.api.session import require_operator  # noqa: E402
from packages.spine.console.escalation_read import read_escalations  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks, resolve_restore_reach_task)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "escalation-read-graph/v1"
NOW = datetime(2026, 8, 11, 14, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"
#: The seeded sandbox password (migration 0092, documented there in the open).
PW = "meridian-sandbox"


class Escalations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        # R3's route-level witnesses ride the SAME database this module
        # already stands up — a second `start_db()` in a second class would
        # `docker rm -f` this one out from under it. The env is the
        # `test_console_approve.py` protocol: a FIXED signing secret so
        # sign-in is deterministic (unset, `session.py` signs with an
        # ephemeral per-run key and no cookie survives its own request).
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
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
            for sfx in ("mix", "supp", "sort", "resolve", "guc", "iso",
                        "route"):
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
    def _notice(self, sfx, members=(), declared=(), *, conn=None, tenant=T1,
                space=None, owner="ops-lead", approver=APPROVER):
        """An APPROVED notice whose sealed snapshot signed exactly these
        people — the real assess → approve path, because `high_need` is only
        readable through the approval's own `inclusion_traces`.

        `conn`/`tenant`/`space`/`owner`/`approver` default to this campus (T1);
        F1's cross-tenant witness passes a SECOND campus's connection + tenant
        so the rival's notice is minted through the IDENTICAL machinery."""
        conn = conn or self.conn
        space = space or f"space-esc-{sfx}"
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
                cur.execute(
                    "INSERT INTO spine.declared_dependencies (tenant_id, "
                    "member_ref, target_ref, target_kind, relation, "
                    "placed_at) VALUES (%s,%s,%s,'space','depends on it',%s)",
                    (tenant, ref, space, NOW - timedelta(days=5)))
        drafted = assess_and_draft(conn, tenant_id=tenant, card_id=card,
                                   entities=[space], owner_ref=owner, now=NOW)
        record_approval(conn, tenant_id=tenant,
                        notice_id=drafted["notice_id"], approver_ref=approver,
                        reason="the outage affects Reach Hall")
        return drafted["notice_id"]

    def _row(self, notice, ref, channel, state, *, ago_minutes=None,
             detail=None, conn=None, tenant=T1):
        conn = conn or self.conn
        accepted = (None if ago_minutes is None
                    else f"now() - interval '{ago_minutes} minutes'")
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                f"detail, accepted_at) VALUES (%s,%s,%s,%s,%s,%s,%s,"
                f"{accepted or 'NULL'})",
                (tenant, notice, ref, channel,
                 "+15550142" if channel == "sms" else "r@example.edu",
                 state, detail))

    def _seed_campus(self, conn, tenant, slug, display_name, space):
        """A SECOND campus — its tenant row + a release/graph/space node — so
        its notices draft through the same machinery T1's do (F1's rival).
        SETS `conn`'s session tenant to the new campus: this connection reads
        and writes AS that campus for the rest of the test, which is why F1
        gives it its OWN connection and never touches `self.conn` (T1's)."""
        with conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s,%s,%s,true)",
                        (tenant, slug, display_name))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (tenant, RELEASE, self.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"rival"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (tenant, RELEASE, self.ontology, space, "Rival Hall"))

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
        stops standing on the seat — otherwise the queue never empties and the
        calm best-state (§7.1) can never be true.

        **CLOSED THROUGH THE ROUTE (R4a), not a direct write.** This witness
        used to stand in for the act with `UPDATE … SET resolved_at = now()`,
        because the act did not exist and the property under test was the
        READ's. The act exists now, so the loop is closed end to end: a named
        human posts the resolve, the read is asked again, and the person is
        gone. The direct write would ALSO no longer be lawful — 0095's
        `restore_reach_resolved_together` refuses a close with no human behind
        it, which is its own witness two tests down.

        **AND THE SEAL SURVIVES THE DROP.** Falling off the queue is not
        disappearing: the row keeps its resolution and the chain keeps the
        record of who closed it. A surface that dropped the person and a
        record that forgot the walk would be the same failure twice."""
        ref = "esc-worked"
        task_id = self._a_task_on_the_seat(ref)
        self.assertIn(ref, self._by_ref(self._read()),
                      "the fixture's task is not on the seat — every "
                      "assertion below would be vacuous")

        self._sign_in()
        r = self._resolve(task_id, reason="reached them at the front desk")
        self.assertEqual(r.status_code, 200, r.text)

        self.assertNotIn(ref, self._by_ref(self._read()),
                         "a resolved task still stands on the seat — the read "
                         "shows history, not the open work")
        # the record does NOT drop with it.
        resolved_at, resolved_by, resolved_reason = self._task_row(task_id)
        self.assertIsNotNone(resolved_at)
        self.assertEqual(resolved_by, APPROVER)
        self.assertIn("front desk", resolved_reason)
        self.assertEqual(len(self._staged(task_id)), 1,
                         "the close left no seal — the person came off the "
                         "queue and the chain has no record of the walk")

    def test_spine_console_reader_is_DENIED_on_the_task_tables(self):
        """THE MEASURED REFUSAL, recorded as a live assertion rather than a
        comment. `spine_console_reader` (0015) holds SELECT on three `console.`
        views and no base table (a fourth, `console.card_assignment`, was
        granted at 0048 and dropped at 0049) — so `spine.restore_reach_tasks`
        and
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
        """~~"`restore_reach_tasks` is FORCE-RLS: on a connection whose
        `app.tenant_id` is unset, RLS returns ZERO rows and this read would
        report 'no one is unreached'"~~ — RETIRED 2026-08-21 (the re-door's
        quarantine F-2, whose class this is): `bare` below is `db_util.DSN`,
        i.e. role `postgres` — rolsuper/rolbypassrls — so RLS does not bind
        and the unset GUC returns no zero at all. THIS FILE was edited in the
        same diff that retired the sentence in `escalation_read.py`, and kept
        it here. (The method NAME still ends `_rather_than_reading_EMPTY`;
        renaming it is outside this cure's named limb, so it is reported
        rather than done.)

        WHAT THIS TEST ACTUALLY WITNESSES, UNCHANGED: `read_escalations`
        calls `assert_session_tenant`, so an unset GUC refuses LOUDLY
        (naming the GUC) rather than answering. Without it the read would
        answer — about whatever tenant it was handed, entitled or not — and
        "no one is unreached" said of the WRONG campus is the false calm
        that hides a person the machine did not reach, on the one surface
        where that is gravest.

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

    def test_NO_OTHER_CAMPUSS_person_or_owner_LEAKS_onto_this_seat(self):
        """**F1 — THE LOAD-BEARING ISOLATION PROOF, on the ONE console read
        that names a PERSON.** The app connects as superuser, so RLS does not
        bind and `WHERE t.tenant_id = %(t)s` is the WHOLE belt (the module's
        own words). `assert_session_tenant` proves the SESSION may see the
        tenant — but it CANNOT cover a MISSING predicate: an `OR true` sabotage
        of that WHERE would publish every campus's named unreached people and
        pass every OTHER witness in this file green, because this is the only
        one that seeds a SECOND campus. This is that witness — a rival campus
        with its own high-need unreached person and its own notice owner, and
        the proof that neither crosses onto this seat, in BOTH directions.

        SABOTAGE (neuter the predicate — `WHERE t.tenant_id = %(t)s OR true`):
        T1's read returns `t2-unreached-person` and the LEFT join carries
        `rival-ops-lead` through, so the two assertNotIns below go RED. This is
        the door's own live probe, seated to stand.

        **~~"or drop the tenant leg"~~ — RETIRED 2026-08-21 (the re-door's
        escalation R-4).** That clause read as if this witness covered BOTH
        legs of the belt. It does not: with the `WHERE` intact, 0091's
        COMPOSITE FK means a T1 task can only name a T1 notice, so deleting
        `n.tenant_id = t.tenant_id` from the JOIN changes nothing here and this
        test stays green (the door measured 9/9 green on exactly that
        deletion). The join's own leg has its own witness below —
        `test_the_JOINS_OWN_TENANT_LEG_refuses_a_CROSS_TENANT_notice`."""
        t2_id = str(uuid.uuid4())  # "Rival College" — a genuinely second campus
        t2 = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            # ── the rival campus, minted through the IDENTICAL machinery, on
            #    its OWN connection (its session tenant is the rival; T1's
            #    self.conn is never touched, so nothing here is confounded) ──
            self._seed_campus(t2, t2_id, "rival-college", "Rival College",
                              "space-rival")
            n2 = self._notice("rival", members=["t2-unreached-person"],
                              declared=["t2-unreached-person"], conn=t2,
                              tenant=t2_id, space="space-rival",
                              owner="rival-ops-lead", approver="rival-dean")
            self._row(n2, "t2-unreached-person", "email", "dispatched",
                      ago_minutes=61, conn=t2, tenant=t2_id)
            open_restore_reach_tasks(t2, tenant_id=t2_id, notice_id=n2)

            # ── this campus's OWN high-need unreached person — the positive
            #    control WITHOUT which the leak checks could pass on an empty
            #    read (an `OR true` still shows T1's own, so its absence would
            #    be a different bug hiding this one) ──
            n1 = self._notice("iso", members=["t1-iso-person"],
                              declared=["t1-iso-person"])
            self._row(n1, "t1-iso-person", "email", "dispatched",
                      ago_minutes=61)
            open_restore_reach_tasks(self.conn, tenant_id=T1, notice_id=n1)

            # THIS SEAT (T1): its own person, and NEITHER the rival's person
            # NOR — through the LEFT join — the rival's notice owner.
            t1_seat = read_escalations(self.conn, tenant_id=T1).escalations
            t1_refs = {e.member_ref for e in t1_seat}
            t1_owners = {e.notice_owner_ref for e in t1_seat}
            self.assertIn("t1-iso-person", t1_refs,
                          "this seat cannot see its OWN unreached person — the "
                          "read is broken and every isolation check below is "
                          "vacuous")
            self.assertNotIn("t2-unreached-person", t1_refs,
                             "the RIVAL campus's unreached person LEAKED onto "
                             "this seat — the tenant predicate is not "
                             "isolating, and a named person is published to "
                             "the wrong campus (the gravest failure this read "
                             "can have)")
            self.assertNotIn("rival-ops-lead", t1_owners,
                             "the rival campus's notice OWNER leaked through "
                             "the LEFT join — the join carried a cross-tenant "
                             "row's context onto this seat")

            # THE RIVAL SEAT (T2): its own person, and NOT this campus's — a
            # one-way check would miss a predicate that scopes T1 but not T2.
            t2_refs = {e.member_ref for e in
                       read_escalations(t2, tenant_id=t2_id).escalations}
            self.assertIn("t2-unreached-person", t2_refs,
                          "the rival seat cannot see its own person — the "
                          "seeding failed and its half of the proof is vacuous")
            self.assertNotIn("t1-iso-person", t2_refs,
                             "this campus's person leaked onto the RIVAL's "
                             "seat — isolation fails the other direction")
        finally:
            t2.close()

    def test_an_ORPHAN_NOTICE_task_SURVIVES_the_read_rather_than_DROPPING(self):
        """**F3 — THE LEFT JOIN, WITNESSED.** `_OPEN` LEFT-joins `spine.notices`
        so a task whose notice context does not resolve SURFACES anyway (its
        context `None`) — because hiding an unreached person is the one failure
        this surface exists to prevent, and an INNER join would DROP them.
        0091's FK (`restore_reach_tasks_notice_fkey`) makes such an orphan
        unconstructible in normal operation, so the branch is exercised the one
        honest way it can be: DROP the FK inside a transaction, insert an orphan
        high-need task, read, and ROLL BACK — the constraint is restored and
        nothing persists. (This is the door's own rolled-back FK-drop probe;
        the orphan IS constructible this way because Postgres DDL is
        transactional, so the behavioural witness stands rather than the weaker
        structural is-it-a-LEFT-JOIN source check.)

        SABOTAGE (change `LEFT JOIN` to `INNER JOIN` in `escalation_read.py`):
        the orphan person vanishes and this witness goes RED."""
        probe = psycopg.connect(db_util.DSN, autocommit=False)
        try:
            orphan_notice = str(uuid.uuid4())  # a notice id that does not exist
            with probe.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
                cur.execute("ALTER TABLE spine.restore_reach_tasks "
                            "DROP CONSTRAINT restore_reach_tasks_notice_fkey")
                cur.execute(
                    "INSERT INTO spine.restore_reach_tasks (tenant_id, "
                    "member_ref, notice_id, reason, high_need, opened_at) "
                    "VALUES (%s,'esc-orphan',%s,'unreached_timeout',true,"
                    "now())", (T1, orphan_notice))
            found = self._by_ref(
                read_escalations(probe, tenant_id=T1).escalations)
            self.assertIn("esc-orphan", found,
                          "the orphan-notice task was DROPPED — the read "
                          "INNER-joined and hid an unreached person, the one "
                          "failure this surface exists to prevent")
            e = found["esc-orphan"]
            self.assertTrue(e.high_need,
                            "the orphan lost its high-need mark in the read")
            self.assertIsNone(e.notice_owner_ref,
                              "the unresolved notice context is not None — the "
                              "LEFT join matched a row it could not have")
            self.assertIsNone(e.notice_state)
        finally:
            probe.rollback()  # the FK is restored; the orphan never persists
            probe.close()

    def test_the_JOINS_OWN_TENANT_LEG_refuses_a_CROSS_TENANT_notice(self):
        """**THE BELT'S SECOND LEG, WITNESSED ALONE (the re-door's escalation
        R-4).** `_OPEN` joins `ON n.tenant_id = t.tenant_id AND n.notice_id =
        t.notice_id`, and the first half of that ON clause had no witness: the
        door deleted it and every test in this module stayed GREEN.

        The reason it could is measured, not guessed. `spine.notices.notice_id`
        is a GLOBAL primary key and 0091's FK is COMPOSITE — `FOREIGN KEY
        (tenant_id, notice_id) REFERENCES spine.notices (tenant_id,
        notice_id)` — so in normal operation a task's notice is always its own
        campus's and the leg has nothing to refuse. That makes it a DEFENSIVE
        arm, and this module's own house rule is that a defensive arm is named
        and driven rather than trusted (`escalation_read.py` says exactly this
        about the LEFT join one line down).

        It is not decoration either: the leg is what keeps this read's answer a
        function of the READ's own law rather than of a constraint that is one
        migration away from being re-keyed or dropped. So it is driven the one
        honest way it can be, the orphan witness's own way — drop the FK inside
        a transaction, plant a T1 task pointing at the RIVAL campus's notice,
        read, ROLL BACK. Nothing persists and the constraint is restored.

        SABOTAGE (delete `n.tenant_id = t.tenant_id` from `_OPEN`'s ON clause):
        the rival campus's owner, urgency and state ride onto this seat
        underneath this campus's own person, and the three context assertions
        below go RED naming `rival-ops-lead`."""
        t2_id = str(uuid.uuid4())
        t2 = psycopg.connect(db_util.DSN, autocommit=True)
        probe = psycopg.connect(db_util.DSN, autocommit=False)
        try:
            self._seed_campus(t2, t2_id, "rival-xjoin", "Rival Join College",
                              "space-xjoin")
            n2 = self._notice("xjoin", members=["t2-xjoin-person"],
                              declared=["t2-xjoin-person"], conn=t2,
                              tenant=t2_id, space="space-xjoin",
                              owner="rival-ops-lead", approver="rival-dean")
            with probe.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
                cur.execute("ALTER TABLE spine.restore_reach_tasks "
                            "DROP CONSTRAINT restore_reach_tasks_notice_fkey")
                cur.execute(
                    "INSERT INTO spine.restore_reach_tasks (tenant_id, "
                    "member_ref, notice_id, reason, high_need, opened_at) "
                    "VALUES (%s,'esc-crosstenant',%s,'unreached_timeout',true,"
                    "now())", (T1, n2))
            found = self._by_ref(
                read_escalations(probe, tenant_id=T1).escalations)
            # THE VACUITY GUARD. If the planted task did not surface at all,
            # "no rival context" would be a statement about an empty read.
            self.assertIn("esc-crosstenant", found,
                          "the planted cross-tenant task did not surface "
                          "— the context assertions below would be vacuous")
            e = found["esc-crosstenant"]
            self.assertIsNone(
                e.notice_owner_ref,
                "the RIVAL campus's notice owner rode onto this seat through "
                "the join — `n.tenant_id = t.tenant_id` is not refusing a "
                "cross-tenant notice, and the accountable human shown beside "
                "an unreached person belongs to another institution")
            self.assertIsNone(
                e.notice_urgency,
                "the rival notice's urgency crossed the join")
            self.assertIsNone(
                e.notice_state,
                "the rival notice's state crossed the join")
        finally:
            probe.rollback()   # the FK is restored; nothing planted persists
            probe.close()
            t2.close()

    # ── R3 · THE ROUTE, BEHIND THE SEAT'S OWN AUTH (founder, 2026-08-12) ──
    def _a_task_on_the_seat(self, ref, *, conn=None, tenant=T1, space=None,
                            owner="ops-lead", approver=APPROVER):
        """One real OPEN task, minted the production way — the named person
        a signed-in seat must see, an unwitnessed caller must not, and the
        resolve act closes. Returns its `task_id`.

        The ref is the CALLER'S because `declared_one_live_per_target` holds
        one live declaration per (member, target, relation): a shared ref
        would make the second witness die on a unique violation rather than
        on its own assertion.

        The id comes from `open_restore_reach_tasks`' OWN return rather than
        a SELECT this file writes: the act is performed against the id the
        production opener minted, so nothing here can close a row the worker
        did not make."""
        n = self._notice("route", conn=conn, tenant=tenant, space=space,
                         owner=owner, approver=approver, declared=[ref])
        self._row(n, ref, "email", "dispatched", ago_minutes=61, conn=conn,
                  tenant=tenant)
        opened = open_restore_reach_tasks(conn or self.conn, tenant_id=tenant,
                                          notice_id=n)
        task = next(t for t in opened if t["member_ref"] == ref)
        self.assertTrue(task["opened"], "the fixture opened no task")
        return task["task_id"]

    # ── R4a · the resolve act's own helpers ──────────────────────────────
    def _resolve(self, task_id, **body):
        # R6: acquire the exact server review before an intended close. Keep
        # final HTTP refusals under test even when preparation itself refuses.
        reviewed = self.client.post(
            f"/api/console/escalations/{task_id}/resolve-review",
            json={"reason": body.get("reason", "")})
        commitment = (reviewed.json()["commitment"]
                      if reviewed.status_code == 200 else "0" * 64)
        return self.client.post(
            f"/api/console/escalations/{task_id}/resolve",
            json={"review_commitment": commitment, **body})

    def _sign_in(self, handle=APPROVER):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        return r

    def _task_row(self, task_id, *, conn=None):
        with (conn or self.conn).cursor() as cur:
            cur.execute("SELECT resolved_at, resolved_by, resolved_reason "
                        "FROM spine.restore_reach_tasks WHERE task_id = %s",
                        (task_id,))
            return cur.fetchone()

    def _staged(self, task_id, literal="restore_reach.resolved"):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id = %s AND literal = %s AND "
                        "payload->>'task_id' = %s", (T1, literal, task_id))
            return [r[0] for r in cur.fetchall()]

    def _sealed(self, task_id, literal="restore_reach.resolved"):
        """The FOLDED record — the chain's own rows, not the staging table.
        Staging proves the act wrote something; only this proves it became
        the sealed record a verifier reads."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT actor_type, actor_ref, payload, card_id "
                        "FROM spine.events WHERE tenant_id = %s AND "
                        "literal = %s AND payload->>'task_id' = %s",
                        (T1, literal, task_id))
            return cur.fetchall()

    def test_the_route_REFUSES_without_a_session_and_the_401_NAMES_NOBODY(self):
        """**R3 — THE ONE CONSOLE READ THAT NAMES A PERSON NOW SITS BEHIND
        `require_operator`** (FRONTIER COUNCIL, 2026-08-12): *"gate that one
        read now; the named-person surface stays on this seat."*

        Every other console read is unauthenticated by the declared T0 house
        posture (§6 puts SSO in phase 2) and they stay that way (the export's
        verbatim payloads can carry refs — flagged on its route, queued for
        the founder). This one's RESPONSE MODEL carries `member_ref`, the
        §11-A26 departure, and
        an unwitnessed caller must not receive a person's ref.

        **THE REFUSAL IS THE GUARD'S OWN, FLAT, AND NAMES NOBODY.** It reuses
        `session.py`'s single 401 sentence rather than inventing a second
        one — the guard's one-signal contract (absent / expired / forged are
        indistinguishable, deliberately). And the body is checked for the
        PERSON: a refusal that leaked the ref it was refusing to serve would
        be the whole defect wearing a 401.

        The assertion is not vacuous — `_a_task_on_the_seat` puts that exact
        ref on the seat, and `test_a_SIGNED_IN_seat_SEES_the_last_inch` reads
        it back through the same route with a cookie.

        RED-first: the route without `Depends(require_operator)` answers 200
        and publishes `esc-route-person` to a caller with no session."""
        ref = "esc-route-refused"
        self._a_task_on_the_seat(ref)
        self.client.cookies.clear()
        r = self.client.get("/api/console/escalations")
        self.assertEqual(r.status_code, 401, r.text)
        self.assertIn("no witnessed session", r.json()["detail"],
                      "the refusal is not the acting-plane guard's own flat "
                      "sentence — a second refusal string here is a second "
                      "contract to keep in sync")
        self.assertNotIn(ref, r.text,
                         "the 401 NAMED THE PERSON it was refusing to serve "
                         "— the person-data this gate exists for leaked "
                         "through the refusal itself")
        self.assertNotIn("member_ref", r.text,
                         "the refusal carries the person-data field at all — "
                         "an unwitnessed caller learns the shape of what is "
                         "behind the seat")

    def test_a_SIGNED_IN_seat_SEES_the_last_inch(self):
        """THE POSITIVE CONTROL, and it is load-bearing: a route that
        refused EVERYONE would pass the witness above green while the last
        inch became unreachable — the unreached person hidden from the very
        human who works them, which is worse than the leak the gate closes.

        The seat is a WITNESSED one (`dean-rivera`, 0092's fictional
        directory), signed in through the real login seam."""
        ref = "esc-route-witnessed"
        self._a_task_on_the_seat(ref)
        self._sign_in()
        r = self.client.get("/api/console/escalations")
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)
        refs = {e["member_ref"] for e in r.json()["escalations"]}
        self.assertIn(ref, refs,
                      "a signed-in operator cannot see the last inch — the "
                      "gate closed the surface instead of guarding it")

    # ── R4a · THE RESOLVE ACT — a named human closes the last inch ────────
    def test_the_RESOLVE_route_CLOSES_the_task_and_the_SEAL_NAMES_THE_HUMAN(
            self):
        """**THE ACT THIS SLICE EXISTS FOR** (founder ruling R4a, frontier
        council 2026-08-12). Until this route, `resolved_at` was a column
        nothing in `packages/` had ever written — the last-inch queue could
        only fill. A named human now closes one, and the permanent record
        names the human the SYSTEM WITNESSED, resolved from the signed cookie
        against the directory, never a string a caller supplied.

        **AND THE SEAL FOLDS ONCE.** Staging proves the act wrote something;
        only `fold_staging` proves it became the sealed record a verifier
        reads. It folds as a HUMAN's act (`actor_type = 'human'`, not the
        opener's `system_job`) and CARD-SCOPED against the notice's own card
        — `restore_reach` is not one of 0002's four system-scoped namespaces,
        so a card-free seal would have been refused by `card_scope` and
        quarantined instead of sealed.

        RED-first: the route did not exist (404 on the path), the literal was
        not minted (`events_literal_fkey` at the fold), and the columns did
        not exist (`resolved_by` unknown)."""
        task_id = self._a_task_on_the_seat("esc-closed-by-a-name")
        self._sign_in()
        r = self._resolve(task_id, reason="called them; they are at Reach Hall")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["resolved_by"], APPROVER,
                         "the act's own answer does not name the session "
                         "operator — the surface would report a walk to "
                         "somebody who did not take it")

        resolved_at, resolved_by, resolved_reason = self._task_row(task_id)
        self.assertIsNotNone(resolved_at, "the task did not close")
        self.assertEqual(resolved_by, APPROVER,
                         "the row does not name the SESSION operator — the "
                         "resolver is still a caller's string")
        self.assertIn("Reach Hall", resolved_reason)

        staged = self._staged(task_id)
        self.assertEqual(len(staged), 1, "the act did not seal, or sealed "
                                         "twice for one walk")
        self.assertEqual(staged[0]["_actor"],
                         {"type": "human", "ref": APPROVER},
                         "the sealed actor is not the witnessed human — a "
                         "verifier would read a walk with nobody behind it")
        self.assertEqual(staged[0]["resolved_by"], APPROVER)
        self.assertEqual(staged[0]["member_ref"], "esc-closed-by-a-name")
        self.assertEqual(staged[0]["opened_reason"], "unreached_timeout",
                         "the seal lost WHY the task opened — the chain can "
                         "no longer read 'opened because X, closed by Y'")

        fold_staging(self.conn, tenant_id=T1)
        sealed = self._sealed(task_id)
        self.assertEqual(len(sealed), 1,
                         "the close did not fold into the chain exactly once")
        actor_type, actor_ref, payload, card_id = sealed[0]
        self.assertEqual((actor_type, actor_ref), ("human", APPROVER))
        self.assertIsNotNone(card_id,
                             "the seal folded with NO CARD — `restore_reach` "
                             "is not a system-scoped namespace and 0002's "
                             "card_scope would have refused it; a card-free "
                             "row here means the guard moved")
        self.assertNotIn("_actor", payload,
                         "the envelope's actor leaked into the sealed "
                         "payload — the fold's own contract")

    def test_NO_SESSION_refuses_401_and_A_MACHINE_CANNOT_CLOSE_A_TASK(self):
        """No cookie → the acting-plane guard's flat 401, before the body
        runs, and the person STAYS ON THE QUEUE. **There is no machine path
        to a resolve**: this route is the only writer of
        `restore_reach_tasks.resolved_at` this API exposes, and it carries
        `require_operator`. The dependency is asserted STRUCTURALLY too,
        because a route that merely happens to 401 today could be un-guarded
        by an edit no behavioural test would catch (the approve witness's own
        reason).

        And the refusal NAMES NOBODY: a 401 that leaked the ref of the person
        whose task it was refusing to close would be the whole gate wearing a
        refusal."""
        ref = "esc-resolve-unwitnessed"
        task_id = self._a_task_on_the_seat(ref)
        self.client.cookies.clear()
        r = self._resolve(task_id, reason="no session")
        self.assertEqual(r.status_code, 401, r.text)
        self.assertIn("no witnessed session", r.json()["detail"])
        self.assertNotIn(ref, r.text,
                         "the 401 named the person whose last inch it was "
                         "refusing to close")
        self.assertIsNone(self._task_row(task_id)[0],
                          "an unwitnessed caller CLOSED a task — a person "
                          "came off the last-inch queue with nobody "
                          "accountable for the walk")
        self.assertEqual(self._staged(task_id), [])

        sig = inspect.signature(console_resolve_escalation)
        self.assertIs(sig.parameters["operator"].default.dependency,
                      require_operator,
                      "the resolve route is not behind the acting-plane "
                      "guard — ONLY a named human closes the last inch")
        self.assertEqual(
            [p for p in sig.parameters if "resolv" in p], [],
            "the handler has a parameter a caller could bind a resolver to")
        self.assertEqual(ResolveIn.model_config.get("extra"), "forbid",
                         "the resolve body does not FORBID extras — a "
                         "smuggled resolver would be silently dropped")

    def test_a_body_that_NAMES_A_RESOLVER_is_REFUSED_not_reinterpreted(self):
        """The house posture, third statement of it (`WithdrawIn`,
        `ApproveIn`): a body smuggling a resolver is REFUSED (extra=forbid →
        422), never silently dropped and re-attributed to the session
        operator. It matters most on THIS act — a resolve is a human's CLAIM
        to have reached someone, and quiet re-attribution would file a walk
        nobody took under a name that never took it."""
        task_id = self._a_task_on_the_seat("esc-resolve-smuggled")
        self._sign_in()
        r = self._resolve(task_id, reason="closed",
                          resolved_by="ghost-in-the-body")
        self.assertEqual(r.status_code, 422, r.text)
        self.assertIsNone(self._task_row(task_id)[0],
                          "a refused resolve still closed the task")
        self.assertEqual(self._staged(task_id), [],
                         "a refused resolve still sealed an event")

    def test_a_BLANK_reason_refuses_422_and_the_task_STAYS_OPEN(self):
        """A walk with no account of itself. `Field(min_length=1)` refuses
        `""` at the model; the route refuses the whitespace one space over,
        and the act refuses it again for any caller that does not come
        through the route."""
        task_id = self._a_task_on_the_seat("esc-resolve-wordless")
        self._sign_in()
        self.assertEqual(self._resolve(task_id, reason="   ").status_code, 422)
        self.assertEqual(self._resolve(task_id, reason="").status_code, 422)
        self.assertIsNone(self._task_row(task_id)[0])
        self.assertEqual(self._staged(task_id), [])

    def test_a_SECOND_close_refuses_409_and_NAMES_THE_OPERATOR_not_the_person(
            self):
        """**THE CAS, AND THE VANISH RACE NAMED.** `resolved_at IS NULL` is
        the predicate everything in this arc stands on — the read's `_OPEN`,
        0091's partial unique index — and the act moves only from it. A
        second close therefore moves NOTHING and seals NOTHING: recording a
        second walk would be recording a ceremony that did not happen (the
        re-approval lesson).

        **AND THE 409 IS USEFUL RATHER THAN BARE:** it names the OPERATOR who
        already walked it and when, so the second human learns a colleague
        got there first. It never names the PERSON — a refusal is not a place
        to publish who is unreached.

        SABOTAGE (drop `AND resolved_at IS NULL` from the CAS): the second
        close answers 200, overwrites the first human's name and reason, and
        seals a second walk — all three assertions below go RED."""
        task_id = self._a_task_on_the_seat("esc-resolve-twice")
        self._sign_in()
        self.assertEqual(
            self._resolve(task_id, reason="reached by phone").status_code, 200)

        again = self._resolve(task_id, reason="reached them again")
        self.assertEqual(again.status_code, 409, again.text)
        detail = again.json()["detail"]
        self.assertIn(APPROVER, detail,
                      "the 409 does not name the operator who already walked "
                      "it — the second human learns nothing useful")
        self.assertNotIn("esc-resolve-twice", detail,
                         "the refusal NAMED THE PERSON — a conflict is not a "
                         "place to publish who is unreached")
        self.assertEqual(len(self._staged(task_id)), 1,
                         "a refused second close sealed a second walk")
        self.assertIn("reached by phone", self._task_row(task_id)[2],
                      "the second close overwrote the first human's account "
                      "of the walk that actually happened")

    def test_a_MISSING_or_CROSS_TENANT_task_is_the_FLAT_404(self):
        """A fabricated id and a task belonging to ANOTHER CAMPUS answer ONE
        flat sentence. Never 409 'already closed', which would tell a
        witnessed seat at one campus that some other campus has an open
        last-inch task — the enumeration oracle the read's own gate exists to
        prevent, rebuilt out of an acting route.

        **THE LOAD-BEARING NEGATIVE is the rival's task STILL BEING OPEN.** A
        404 that had nonetheless closed the row would be the worst outcome
        available here: a person at another campus taken off their last-inch
        queue by an operator who has never heard of them, with the refusal
        saying it did not happen."""
        self._sign_in()
        ghost = self._resolve(str(uuid.uuid4()), reason="ghost")
        self.assertEqual(ghost.status_code, 404, ghost.text)
        self.assertIn("does not say which", ghost.json()["detail"])

        t2_id = str(uuid.uuid4())
        t2 = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            self._seed_campus(t2, t2_id, "rival-resolve", "Rival Resolve",
                              "space-rival-resolve")
            rival_task = self._a_task_on_the_seat(
                "t2-resolve-person", conn=t2, tenant=t2_id,
                space="space-rival-resolve", owner="rival-ops-lead",
                approver="rival-dean")

            r = self._resolve(rival_task, reason="not my campus")
            self.assertEqual(r.status_code, 404, r.text)
            self.assertIn("does not say which", r.json()["detail"])
            self.assertNotIn("t2-resolve-person", r.text)
            self.assertIsNone(
                self._task_row(rival_task, conn=t2)[0],
                "THIS seat closed ANOTHER CAMPUS's last-inch task — a person "
                "was taken off a queue by an operator with no business "
                "knowing they existed, and the refusal said it did not "
                "happen")
        finally:
            t2.close()

    def test_the_SCHEMA_refuses_a_close_with_NO_HUMAN_behind_it(self):
        """**0095's `restore_reach_resolved_together`.** `_end_notice`
        refuses an ending signed by nobody in PYTHON, and that is the right
        law in a place that binds one caller. `resolved_at` is a column any
        future sweeper, backfill or hand-run UPDATE can set, and a task that
        reads CLOSED with no human behind it drops a person off the queue
        with nobody accountable for the walk. So the law is in the schema,
        where every writer meets it — including the two probes in
        `db/apply_harness.py` that this CHECK made illegal and that moved in
        the same act.

        Four shapes, because a one-sided probe would pass a constraint that
        only caught the first: no human, no reason, a WHITESPACE human (the
        same falsehood one space over), and a resolution with no moment. The
        positive control is every other witness in this section."""
        task_id = self._a_task_on_the_seat("esc-resolve-schema")
        for bad in (
                "resolved_at = now()",
                "resolved_at = now(), resolved_by = 'ops-lead'",
                "resolved_at = now(), resolved_by = '  ', "
                "resolved_reason = 'walked it'",
                "resolved_by = 'ops-lead', resolved_reason = 'walked it'"):
            with self.assertRaises(psycopg.errors.CheckViolation,
                                   msg=f"the schema ADMITTED `{bad}` — a "
                                       f"task can close with no accountable "
                                       f"human behind the walk"):
                with self.conn.cursor() as cur:
                    cur.execute("UPDATE spine.restore_reach_tasks SET "
                                f"{bad} WHERE task_id = %s", (task_id,))
        self.assertIsNone(self._task_row(task_id)[0],
                          "one of the refused shapes landed anyway")

    def test_the_act_REFUSES_a_CALLER_OWNED_TRANSACTION(self):
        """**ARC-β DOOR P2-1, CURED RATHER THAN COMMENTED.** That docket says
        the one-transaction-per-act property *"holds only on AUTOCOMMIT — a
        caller-owned txn collapses it to savepoints → tied created_at, the
        exact tie it exists to prevent"*, and that the R4a caller MUST honor
        it *"or the property is a lie"*. A comment cannot hold that, so the
        act refuses: on a non-autocommit connection it writes nothing and
        says why, naming the docket.

        The counterfactual is load-bearing — the SAME task closes fine on the
        autocommit connection a moment later, so this is a real refusal and
        not a broken act."""
        task_id = self._a_task_on_the_seat("esc-resolve-txn")
        owned = psycopg.connect(db_util.DSN, autocommit=False)
        try:
            with owned.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
            with self.assertRaises(ValueError) as caught:
                resolve_restore_reach_task(
                    owned, tenant_id=T1, task_id=task_id,
                    resolver_ref=APPROVER, reason="inside somebody's txn")
            self.assertIn("AUTOCOMMIT", str(caught.exception))
            self.assertIn("P2-1", str(caught.exception),
                          "the refusal does not name the docket it enforces "
                          "— whoever hits it cannot find out why")
        finally:
            owned.rollback()
            owned.close()
        self.assertIsNone(self._task_row(task_id)[0],
                          "the refused act wrote anyway")
        # the counterfactual: autocommit, same task, and it closes.
        resolve_restore_reach_task(self.conn, tenant_id=T1, task_id=task_id,
                                   resolver_ref=APPROVER,
                                   reason="reached at the residence desk")
        self.assertIsNotNone(self._task_row(task_id)[0],
                             "the act does not work on an autocommit "
                             "connection either — the refusal above was "
                             "masking a broken act")


if __name__ == "__main__":
    unittest.main()
