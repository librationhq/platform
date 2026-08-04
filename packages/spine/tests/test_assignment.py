# G-18 piece 1, AFTER THE DOOR REFUSED IT. §5.4's assignment sub-machine
# on the INCUMBENT `spine.assignment_states` (0007), which 0048 did not
# look for and built a rival to.
#
# THE DOOR'S TWO GRAVEST FINDINGS WERE ONE FAILURE: **the restraint was
# engineered onto the column the law NAMED and left off its sibling.**
# 0048 withheld `assignee_ref` (a duty seat) and shipped a tenant-wide
# console view carrying `assigned_by` (a named human) — a dispatcher
# discipline report, through the surface that commit created, under a
# comment saying the capability did not exist.
#
# So the restraint here is stated over a SET of restrained columns, and
# every witness iterates that set. Adding a third person-column to the
# table without adding it to `RESTRAINED` is the gap this shape leaves,
# and `test_the_RESTRAINED_SET_COVERS_EVERY_PERSON_SHAPED_COLUMN` is why
# it is named rather than left implicit.
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.assign.store import (  # noqa: E402
    STALE_FIELDS, acknowledge, assign_card, stale_assignments)

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
NOW = datetime(2026, 8, 4, 4, 0, tzinfo=timezone.utc)

TABLE = "spine.assignment_states"

#: The columns §5.4/Goal §11 restrain — the SEAT and the NAMED HUMAN.
#: 0048 restrained the first and shipped the second to a console view.
RESTRAINED = ("assignee_ref", "assigned_by")

#: PostgreSQL's own predefined role. It holds TABLE-level SELECT on
#: everything and column-level withholding cannot override it, so no
#: schema can deny it — which makes the honest statement of the restraint
#: "no role a deployment creates", plus a DEPLOYMENT law: never grant
#: `pg_read_all_data` to a campus login. The door found the shipped
#: comment claiming "no role" and the witness excluding `pg_%` by name
#: pattern — a derived law behind an enumerated witness, in the one
#: docstring that boasted of being derived. It is pinned here, by name,
#: with its reason, instead of filtered out of sight.
UNAVOIDABLE = {"pg_read_all_data", "pg_write_all_data"}


class AssignmentSchema(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, "
                        "'cedar-hollow', 'Cedar Hollow College', true) "
                        "ON CONFLICT DO NOTHING", (T2,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    # ── fixtures ──────────────────────────────────────────────────────
    def _card(self, tenant=T1):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triaged') RETURNING card_id", (tenant,))
            card = str(cur.fetchone()[0])
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        return card

    def _assign(self, card, *, tenant=T1, state="assigned",
                seat="seat-locksmith-day", by="dispatch.rivera",
                at=NOW, deadline=NOW + timedelta(minutes=30),
                acked=None, escalated=None):
        with self.conn.cursor() as cur:
            cur.execute(
                f"INSERT INTO {TABLE} (tenant_id, card_id, state, "
                "assignee_ref, assigned_by, assigned_at, ack_deadline, "
                "acknowledged_at, escalated_at) VALUES "
                "(%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING assignment_id",
                (tenant, card, state, seat, by, at, deadline, acked, escalated))
            return str(cur.fetchone()[0])

    # ── the sub-machine and its honesty CHECKs (the ledger's docket) ──
    def test_AN_ASSIGNED_ROW_MUST_NAME_ITS_SEAT_ITS_HUMAN_AND_ITS_CLOCK(self):
        """The docket this ledger carried for two slices, closed. A row
        saying `assigned` that names nobody is the state machine's own
        version of presumed-shown-as-confirmed."""
        self._assign(self._card())  # lawful first, or nothing below counts
        for missing in ("seat", "by", "at", "deadline"):
            with self.subTest(missing=missing), self.assertRaises(
                    psycopg.errors.CheckViolation):
                self._assign(self._card(), **{missing: None})

    def test_AN_UNASSIGNED_ROW_CARRIES_NOTHING_the_twin(self):
        """The other direction. `0042` shipped two CHECKs and `0044`
        shipped one; a rider found the missing twin twice."""
        with self.conn.cursor() as cur:
            cur.execute(f"INSERT INTO {TABLE} (tenant_id, card_id) VALUES "
                        "(%s, %s)", (T1, self._card()))
        for field in ("seat", "by", "at", "deadline"):
            with self.subTest(field=field), self.assertRaises(
                    psycopg.errors.CheckViolation):
                self._assign(self._card(), state="unassigned",
                             **{k: None for k in
                                ("seat", "by", "at", "deadline")
                                if k != field})

    def test_AN_ACK_STATE_WITHOUT_AN_ACK_TIME_IS_REFUSED_AND_SO_IS_ITS_TWIN(self):
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._assign(self._card(), state="assignee_acknowledged",
                         acked=None)
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._assign(self._card(), state="assigned", acked=NOW)
        self._assign(self._card(), state="assignee_acknowledged", acked=NOW)

    def test_EVERY_CLOCK_ON_THIS_TABLE_IS_BOUNDED_AND_ORDERED(self):
        """§5.4 is titled "clocks that cannot rot silently". `0048`
        bounded two of its four timestamps; the door landed an
        acknowledgment BEFORE its assignment, an escalation in 1900 and
        one in 2999, all admitted."""
        far = datetime(2999, 1, 1, tzinfo=timezone.utc)
        old = datetime(1900, 1, 1, tzinfo=timezone.utc)
        for field, bad in (("at", far), ("at", old), ("deadline", far),
                           ("deadline", old), ("escalated", far),
                           ("escalated", old)):
            with self.subTest(field=field, value=bad.year), self.assertRaises(
                    psycopg.errors.CheckViolation):
                self._assign(self._card(), **{field: bad})
        for field, bad in (("acked", far), ("acked", old)):
            with self.subTest(field=field, value=bad.year), self.assertRaises(
                    psycopg.errors.CheckViolation):
                self._assign(self._card(), state="assignee_acknowledged",
                             **{field: bad})
        # ORDER: neither an ack nor an escalation may precede the
        # assignment it is about.
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._assign(self._card(), state="assignee_acknowledged",
                         acked=NOW - timedelta(hours=1))
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._assign(self._card(), escalated=NOW - timedelta(hours=1))
        # …and the lawful orderings land.
        self._assign(self._card(), state="assignee_acknowledged",
                     acked=NOW + timedelta(minutes=5))
        self._assign(self._card(), escalated=NOW + timedelta(hours=1))

    def test_A_DEADLINE_ALREADY_PAST_AT_ASSIGNMENT_TIME_IS_LAWFUL(self):
        """Routing seals `ack_deadline` when it ROUTES; a dispatcher may
        assign after it has passed, and that assignment is stale the
        moment it exists. A CHECK demanding `ack_deadline > assigned_at`
        would indict a lawful design — and a guard that indicts a lawful
        design gets loosened later, by me, under deadline. Same reason
        `escalated_at` is not ordered against `ack_deadline`: escalating
        EARLY is a dispatcher's lawful act."""
        self._assign(self._card(), deadline=NOW - timedelta(hours=2))
        self._assign(self._card(), deadline=NOW - timedelta(hours=2),
                     escalated=NOW + timedelta(minutes=1))

    def test_ONE_ASSIGNMENT_PER_CARD(self):
        card = self._card()
        self._assign(card)
        with self.assertRaises(psycopg.errors.UniqueViolation):
            self._assign(card, seat="seat-locksmith-night")

    def test_AN_ASSIGNMENT_CANNOT_BE_ATTACHED_TO_ANOTHER_TENANTS_CARD(self):
        """TWO-SIDED. `card_id` alone is a surrogate PK and a G-17 rider
        used exactly that shape to put a T1 row on a T2 card. RI checks
        bypass RLS, so the composite FK is the only thing standing."""
        self._assign(self._card(T1))
        with self.assertRaises(psycopg.errors.ForeignKeyViolation):
            self._assign(self._card(T2), tenant=T1)

    # ── THE RESTRAINT (§5.4 / Goal §11) ───────────────────────────────
    def test_NO_ROLE_A_DEPLOYMENT_CREATES_CAN_SELECT_A_RESTRAINED_COLUMN(self):
        """DERIVED OVER EVERY ROLE THE CLUSTER HAS — **including the
        `pg_` predefined ones, which the version the door refused
        excluded by name pattern while its docstring boasted of being
        derived.** `pg_read_all_data` genuinely holds these columns and
        no schema can deny it, so it is PINNED by name with its reason
        rather than filtered out of sight, and the deployment law
        ("never grant it to a campus login") is stated where a reader
        will find it."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT rolname FROM pg_roles WHERE NOT rolsuper "
                "AND rolname <> (SELECT relowner::regrole::text "
                f"                FROM pg_class WHERE oid = '{TABLE}'::regclass)")
            roles = [r[0] for r in cur.fetchall()]
            self.assertTrue(roles, "no unprivileged role exists, so this "
                                   "witness cannot fail")
            self.assertTrue(UNAVOIDABLE & set(roles),
                            "the pinned unavoidable roles are not in the "
                            "swept set, so pinning them proves nothing")
            exposed = []
            for role in roles:
                for col in RESTRAINED:
                    cur.execute(f"SELECT has_column_privilege(%s, '{TABLE}', "
                                "%s, 'SELECT')", (role, col))
                    if cur.fetchone()[0] and role not in UNAVOIDABLE:
                        exposed.append((role, col))
            self.assertEqual(
                [], exposed,
                "a deployment-created role reads a column §5.4 restrains: "
                "the SEAT and the NAMED HUMAN are per-card facts, never "
                "cross-card roll-ups")

    def test_ANY_ROLE_THAT_REACHES_THIS_TABLE_AT_ALL_IS_DENIED_BOTH(self):
        """The law that binds the FUTURE, not just today's empty grant
        list. Today no role holds any column, so the witness above is
        true the cheap way. This one says what must remain true the day
        AC-7's operator surface is built: whoever can read the table's
        harmless columns must hold NEITHER restrained one — which is
        what makes them unreachable THROUGH a definer view rather than
        merely unselected BY one (`0028`'s `ai_runs.input_refs`)."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT r.rolname, a.attname "
                "FROM pg_roles r, pg_attribute a "
                f"WHERE a.attrelid = '{TABLE}'::regclass AND a.attnum > 0 "
                "  AND NOT a.attisdropped AND NOT r.rolsuper "
                "  AND r.rolname <> ALL (%s) "
                f"  AND r.rolname <> (SELECT relowner::regrole::text FROM "
                f"       pg_class WHERE oid = '{TABLE}'::regclass) "
                f"  AND has_column_privilege(r.rolname, '{TABLE}', "
                "        a.attname, 'SELECT')", (list(UNAVOIDABLE),))
            reach = {}
            for role, col in cur.fetchall():
                reach.setdefault(role, set()).add(col)
        for role, cols in reach.items():
            for col in RESTRAINED:
                self.assertNotIn(
                    col, cols,
                    f"{role} reaches {TABLE} and holds {col} — a definer "
                    f"view it owns can project that column at any time")

    def test_NO_QUERY_SURFACE_ANYWHERE_DEPENDS_ON_A_RESTRAINED_COLUMN(self):
        """§5.4: *no query surface, no export contains it*. Asked of
        `pg_depend`, which records a view's rewrite dependency per
        COLUMN — so `SELECT assigned_by AS who` is caught where a scan
        for the column's NAME would not be. **The limit, stated: this
        sees VIEWS and RULES. A function body creates no rewrite
        dependency; that reach is closed by a different gate — the apply
        harness refuses `SECURITY DEFINER` in every non-system schema —
        and this witness does not prove it.**"""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT DISTINCT dependent.relname, a.attname "
                "FROM pg_depend d "
                "JOIN pg_rewrite rw ON rw.oid = d.objid "
                "JOIN pg_class dependent ON dependent.oid = rw.ev_class "
                "JOIN pg_attribute a ON a.attrelid = d.refobjid "
                "                   AND a.attnum = d.refobjsubid "
                f"WHERE d.refobjid = '{TABLE}'::regclass "
                "  AND d.classid = 'pg_rewrite'::regclass "
                "  AND a.attname = ANY (%s)", (list(RESTRAINED),))
            self.assertEqual(
                [], cur.fetchall(),
                "a view depends on a restrained column — cross-card "
                "per-worker aggregation is a MISSING CAPABILITY, not a "
                "setting, and a view is a capability")

    def test_the_RESTRAINED_SET_COVERS_EVERY_PERSON_SHAPED_COLUMN(self):
        """The gap this file's own shape leaves, named. `RESTRAINED` is
        a literal tuple, and the defect the door found was exactly a
        person-column left out of one. So the CATALOG is asked which
        columns this table actually has, and any new free-text column
        that is not a clock, a flag, a key or an already-restrained one
        must be ruled on — by a human, here — before it lands."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT a.attname FROM pg_attribute a "
                f"WHERE a.attrelid = '{TABLE}'::regclass AND a.attnum > 0 "
                "  AND NOT a.attisdropped "
                "  AND format_type(a.atttypid, a.atttypmod) = 'text'")
            text_columns = {r[0] for r in cur.fetchall()}
        self.assertEqual(
            text_columns, {"state", *RESTRAINED},
            "a new text column landed on the assignment: if it names or "
            "describes a PERSON it belongs in RESTRAINED, and if it does "
            "not, say so here. 0048 shipped `assigned_by` — a named "
            "human — outside the restraint and a door refused it.")

    # ── the WRITE PATH (piece 2) ──────────────────────────────────────
    def _blank(self, tenant=T1):
        """A card whose assignment row exists and is `unassigned` —
        0007's design, where the start state is a ROW and not an
        absence."""
        card = self._card(tenant)
        with self.conn.cursor() as cur:
            cur.execute(f"INSERT INTO {TABLE} (tenant_id, card_id) VALUES "
                        "(%s, %s)", (tenant, card))
        return card

    def _row(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, assignee_ref, assigned_by, "
                        f"assigned_at, ack_deadline, acknowledged_at FROM {TABLE} "
                        "WHERE tenant_id = %s AND card_id = %s", (T1, card))
            return cur.fetchone()

    def test_A_DISPATCHER_ASSIGNS_AND_THE_ASSIGNEE_ACKNOWLEDGES(self):
        """§5.4's sub-machine, end to end, on a row that started
        `unassigned` — and on one that did not exist at all, because
        0007's default and a first write are two different paths."""
        for card in (self._blank(), self._card()):
            with self.subTest(existing=self._row(card) is not None):
                assign_card(self.conn, tenant_id=T1, card_id=card,
                            assignee_ref="seat-locksmith-day",
                            assigned_by="dispatch.rivera",
                            ack_deadline=NOW + timedelta(minutes=30), now=NOW)
                state, seat, by, at, deadline, acked = self._row(card)
                self.assertEqual(
                    (state, seat, by, acked),
                    ("assigned", "seat-locksmith-day", "dispatch.rivera", None))
                acknowledge(self.conn, tenant_id=T1, card_id=card,
                            now=NOW + timedelta(minutes=4))
                state, _, _, _, _, acked = self._row(card)
                self.assertEqual(state, "assignee_acknowledged")
                self.assertIsNotNone(acked, "the work clock never started")

    def test_A_SECOND_DISPATCHER_CANNOT_QUIETLY_WIN_THE_CARD(self):
        """The upsert's WHERE is a COMPARE-AND-SWAP. §5.4's sub-machine
        has no reassignment edge, so the second write must REFUSE rather
        than overwrite whoever was already told to do the work."""
        card = self._blank()
        assign_card(self.conn, tenant_id=T1, card_id=card,
                    assignee_ref="seat-locksmith-day",
                    assigned_by="dispatch.rivera",
                    ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        with self.assertRaises(ValueError):
            assign_card(self.conn, tenant_id=T1, card_id=card,
                        assignee_ref="seat-locksmith-night",
                        assigned_by="dispatch.okonkwo",
                        ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        self.assertEqual(self._row(card)[1], "seat-locksmith-day",
                         "the second dispatcher overwrote the first")

    def test_AN_ACK_WITH_NOBODY_TO_MAKE_IT_IS_REFUSED(self):
        """An ack is a statement by the person the work was given to."""
        card = self._blank()
        with self.assertRaises(ValueError):
            acknowledge(self.conn, tenant_id=T1, card_id=card, now=NOW)
        with self.assertRaises(ValueError):
            acknowledge(self.conn, tenant_id=T1, card_id=self._card(), now=NOW)
        # …and no second ack: the clock starts once.
        assign_card(self.conn, tenant_id=T1, card_id=card,
                    assignee_ref="seat-locksmith-day",
                    assigned_by="dispatch.rivera",
                    ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        acknowledge(self.conn, tenant_id=T1, card_id=card, now=NOW)
        with self.assertRaises(ValueError):
            acknowledge(self.conn, tenant_id=T1, card_id=card, now=NOW)

    def test_the_DETECTOR_FINDS_ONLY_CLOCKS_THAT_ACTUALLY_RAN_OUT(self):
        """Five cards, one stale — and each of the four that are not
        stale is not-stale for a DIFFERENT reason, because a detector
        that cannot discriminate is not a detector. The `already
        escalated` case exercises the seam that keeps a re-running sweep
        from re-escalating: **a cadence is not a change**, and that
        clause was unwitnessed until a surviving sabotage said so."""
        late = self._blank()
        assign_card(self.conn, tenant_id=T1, card_id=late,
                    assignee_ref="seat-locksmith-day",
                    assigned_by="dispatch.rivera",
                    ack_deadline=NOW - timedelta(minutes=1), now=NOW)
        early = self._blank()          # deadline has NOT passed
        assign_card(self.conn, tenant_id=T1, card_id=early,
                    assignee_ref="seat-locksmith-day",
                    assigned_by="dispatch.rivera",
                    ack_deadline=NOW + timedelta(hours=2), now=NOW)
        acked = self._blank()          # past deadline but ACKNOWLEDGED
        assign_card(self.conn, tenant_id=T1, card_id=acked,
                    assignee_ref="seat-locksmith-day",
                    assigned_by="dispatch.rivera",
                    ack_deadline=NOW - timedelta(minutes=1), now=NOW)
        acknowledge(self.conn, tenant_id=T1, card_id=acked, now=NOW)
        self._blank()                  # never assigned at all
        already = self._card()         # past deadline but ALREADY escalated
        self._assign(already, deadline=NOW - timedelta(minutes=1),
                     escalated=NOW)
        found = {s.card_id for s in stale_assignments(
            self.conn, tenant_id=T1, now=NOW)}
        self.assertIn(late, found)
        for not_stale in (early, acked, already):
            self.assertNotIn(not_stale, found)

    def test_the_DETECTOR_CARRIES_NO_PERSON(self):
        """**The door's P0, one layer down.** A list of (worker, card)
        pairs across cards is a cross-card per-worker aggregation whether
        it is assembled in SQL or in Python — Goal §11 does not care
        which. Asserted from the TYPE, so adding a person field fails a
        witness instead of a review, and asserted over the same
        RESTRAINED set the schema witnesses use."""
        for col in RESTRAINED:
            self.assertNotIn(col, STALE_FIELDS,
                             f"the stale detector returns {col} across "
                             "cards — that is the roll-up §5.4 forbids")
        self.assertEqual(STALE_FIELDS,
                         ("card_id", "assigned_at", "ack_deadline"),
                         "the detector's shape changed: any new field "
                         "must be ruled person-shaped or not, here")

    def test_NOTHING_IN_THIS_MODULE_SEALS_ANYTHING_AND_THAT_IS_THE_GAP(self):
        """**A witness for what is MISSING.** §5.4 says every resolve-track
        transition is "clocked and sealed"; `0002` has no literal for an
        assignment or an acknowledgment, and inventing one is a schema
        act. So the write path stages NO event — and this test exists so
        that stays a KNOWN gap rather than a forgotten one. When the
        founder rules Q-18, this witness is what must change."""
        card = self._blank()
        assign_card(self.conn, tenant_id=T1, card_id=card,
                    assignee_ref="seat-locksmith-day",
                    assigned_by="dispatch.rivera",
                    ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        acknowledge(self.conn, tenant_id=T1, card_id=card, now=NOW)
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal FROM spine.event_staging WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual([], cur.fetchall(),
                             "the write path sealed something — if a "
                             "literal was ratified, map it in REFINEMENT "
                             "and rewrite this witness to demand it")
        # …and the ratified literal that DOES exist is still mapped to no
        # action, which is why the escalation is blocked and not merely
        # unwritten.
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_literals WHERE "
                        "literal = 'assign.stale_escalated'")
            self.assertEqual(cur.fetchone()[0], 1,
                             "assign.stale_escalated left the closed table")

    def test_AN_ASSIGNMENT_WRITE_CANNOT_CROSS_A_TENANT(self):
        """The write path, not just the schema: `assign_card` takes a
        tenant and a card and must not be able to pair them wrongly."""
        theirs = self._card(T2)
        with self.assertRaises(psycopg.errors.ForeignKeyViolation):
            assign_card(self.conn, tenant_id=T1, card_id=theirs,
                        assignee_ref="seat-locksmith-day",
                        assigned_by="dispatch.rivera",
                        ack_deadline=NOW + timedelta(minutes=30), now=NOW)


if __name__ == "__main__":
    unittest.main()
