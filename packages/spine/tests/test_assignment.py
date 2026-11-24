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
import uuid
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

#: The columns §5.4/Goal §11 restrain — the SEAT, the NAMED HUMAN, and
#: (0122) the ACK'S CLOSER. 0048 restrained the first and shipped the
#: second to a console view; the third entered the restraint's set BY
#: THE FOUNDER'S OWN RULING (the 4AM council, 2026-08-29: the on-behalf
#: close — "the by-column enters the restraint's set"), exactly as the
#: store's acknowledge docstring anticipated. Per-card it is
#: accountability; aggregated it is the same discipline report the
#: other two would make.
RESTRAINED = ("assignee_ref", "assigned_by", "acknowledged_by")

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
            # VALIDATE-AT-ASSIGN (the 4AM council, 2026-08-29): the
            # store now refuses a seat the operators directory has never
            # witnessed, so the seats this file's write-path witnesses
            # assign to must BE seats (0092's own mint shape). The
            # schema-side witnesses' direct INSERTs stay directory-free
            # on purpose — the validator is the store's law, not the
            # table's.
            for seat in ("seat-locksmith-day", "seat-locksmith-night"):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s, %s, %s, "
                    "crypt('meridian-sandbox', gen_salt('bf'))) "
                    "ON CONFLICT DO NOTHING", (T1, seat, seat))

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
                acked=None, acked_by=None, escalated=None):
        # 0122's both-or-neither: an ack time travels with its closer,
        # so a fixture that sets one defaults the other to the row's own
        # seat (the pre-0122 truth). The CHECK's own witness drives the
        # halves apart with a raw INSERT below.
        if acked is not None and acked_by is None:
            acked_by = seat
        with self.conn.cursor() as cur:
            cur.execute(
                f"INSERT INTO {TABLE} (tenant_id, card_id, state, "
                "assignee_ref, assigned_by, assigned_at, ack_deadline, "
                "acknowledged_at, acknowledged_by, escalated_at) VALUES "
                "(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) "
                "RETURNING assignment_id",
                (tenant, card, state, seat, by, at, deadline, acked,
                 acked_by, escalated))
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
        """~~One assignment ever~~ — ONE OPEN PER CARD since 0122 (the
        4AM council's reassignment edge made closed assignments history
        rows): both rows here are `'assigned'`, so the swap from 0049's
        full unique to `assignment_one_open_per_card` still refuses
        exactly this write. The lawful-history positive control is its
        own witness below."""
        card = self._card()
        self._assign(card)
        with self.assertRaises(psycopg.errors.UniqueViolation):
            self._assign(card, seat="seat-locksmith-night")

    def test_a_REASSIGNED_history_row_is_LAWFUL_company_for_an_open_one(
            self):
        """The other half of 0122's unique swap, without which the
        witness above proves the old law still stands: a `'reassigned'`
        terminal row and a live `'assigned'` row coexist on one card —
        that IS a reassignment's shape at rest — while a SECOND open row
        still refuses at the index."""
        card = self._card()
        self._assign(card, state="reassigned")
        self._assign(card, seat="seat-locksmith-night")
        with self.assertRaises(psycopg.errors.UniqueViolation):
            self._assign(card, seat="seat-locksmith-day")

    def test_the_ACK_TIME_and_its_CLOSER_travel_together(self):
        """0122's both-or-neither (`assignment_states_ack_is_named`,
        0115's named-resolution discipline), two-sided like every
        honesty CHECK in this file: a time with no closer and a closer
        with no time each refuse; the pair lands. Driven RAW because
        `_assign` deliberately defaults the pair together."""
        with self.conn.cursor() as cur:
            for acked_at, acked_by in ((NOW, None), (None, "seat-x")):
                with self.subTest(acked_at=acked_at, acked_by=acked_by), \
                        self.assertRaises(psycopg.errors.CheckViolation):
                    cur.execute(
                        f"INSERT INTO {TABLE} (tenant_id, card_id, state, "
                        "assignee_ref, assigned_by, assigned_at, "
                        "ack_deadline, acknowledged_at, acknowledged_by) "
                        "VALUES (%s, %s, %s, %s, 'dispatch.rivera', %s, "
                        "%s, %s, %s)",
                        (T1, self._card(),
                         "assignee_acknowledged" if acked_at else "assigned",
                         "seat-locksmith-day", NOW,
                         NOW + timedelta(minutes=30), acked_at, acked_by))
        self._assign(self._card(), state="assignee_acknowledged",
                     acked=NOW, acked_by="seat-locksmith-day")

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
                if role == "spine_app":
                    # THE RUNTIME ROLE (0116, Q8's ruled succession — the
                    # same exemption test_memberships and
                    # test_criteria_declared carry, closing the four-file
                    # family). §5.4's hazard is a tenant-WIDE roster
                    # reached by reader roles or definer views; the
                    # runtime reads per-campus under RLS (proven live in
                    # the harness), and the assignment writer, when its
                    # lane is built, runs as exactly this identity. Every
                    # OTHER deployment role remains denied, unchanged.
                    continue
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
            if role == "spine_app":
                # the ruled succession (see the sibling test above): the
                # runtime identity reaches the table per-campus under
                # RLS; the definer-view hazard this law binds is a READER
                # role's, and every reader remains denied both.
                continue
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
                aid = assign_card(self.conn, tenant_id=T1, card_id=card,
                                  assignee_ref="seat-locksmith-day",
                                  assigned_by="dispatch.rivera",
                                  ack_deadline=NOW + timedelta(minutes=30),
                                  now=NOW)
                state, seat, by, at, deadline, acked = self._row(card)
                self.assertEqual(
                    (state, seat, by, acked),
                    ("assigned", "seat-locksmith-day", "dispatch.rivera", None))
                acknowledge(self.conn, tenant_id=T1, card_id=card,
                            assignment_id=aid,
                            now=NOW + timedelta(minutes=4))
                state, _, _, _, _, acked = self._row(card)
                self.assertEqual(state, "assignee_acknowledged")
                self.assertIsNotNone(acked, "the work clock never started")

    def test_the_ACK_ADVANCES_THE_CARDS_RESOLVE_AXIS_clocked_and_sealed(self):
        """§5.9's FIRST resolve transition, driven end to end at last
        (G-18 ③; Q-18's unbuilt edge, built): a card ACTIVE at
        `owner_assigned` — exactly the tuple `routing_success` lands —
        acknowledged by the named human, ends with its resolve axis
        `acknowledged`, its protect axis UNTOUCHED, the row's own clock
        run, and exactly the ONE ratified seal (`assign.acknowledged`,
        the human's own name on it): `resolve_ack` is INTERNAL and mints
        no second literal. And the pre-track twin: an ack on a card with
        no open resolve track (lawful — this store assigns on any
        non-terminal base) moves no tuple, because there is nothing
        honest to move."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, "
                "protect) VALUES (%s, 'active', 'owner_assigned', "
                "'impact_assessing') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        aid = assign_card(self.conn, tenant_id=T1, card_id=card,
                          assignee_ref="seat-locksmith-day",
                          assigned_by="dispatch.rivera",
                          ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        acknowledge(self.conn, tenant_id=T1, card_id=card,
                    assignment_id=aid,
                    now=NOW + timedelta(minutes=4))
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve, protect FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual(
                cur.fetchone(),
                ("active", "acknowledged", "impact_assessing"),
                "the acknowledgment landed in the side table and never "
                "moved the card's resolve axis — §5.9's owner_assigned → "
                "acknowledged is the transition this ack IS")
        state, _, _, _, _, acked = self._row(card)
        self.assertEqual(state, "assignee_acknowledged")
        self.assertEqual(acked, NOW + timedelta(minutes=4),
                         "the clock is the row's own, reused not rebuilt")
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal, payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "ORDER BY created_at, staging_id", (T1, card))
            rows = cur.fetchall()
        self.assertEqual([lit for lit, _ in rows],
                         ["assign.assigned", "assign.acknowledged"],
                         "the axis move must ride the ratified seal, "
                         "never mint a word beside it")
        self.assertEqual(rows[1][1]["_actor"],
                         {"type": "human", "ref": "seat-locksmith-day"},
                         "the seal carries the acknowledging human's name")
        # the pre-track twin: `triaged` has no open resolve track
        pre = self._card()
        aid = assign_card(self.conn, tenant_id=T1, card_id=pre,
                          assignee_ref="seat-locksmith-night",
                          assigned_by="dispatch.rivera",
                          ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        acknowledge(self.conn, tenant_id=T1, card_id=pre,
                    assignment_id=aid, now=NOW)
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve, protect FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s", (T1, pre))
            self.assertEqual(cur.fetchone(), ("triaged", "none", "none"),
                             "an ack on a card with no open resolve track "
                             "must leave the tuple honestly alone")

    def test_A_SECOND_DISPATCHER_CANNOT_QUIETLY_WIN_THE_CARD(self):
        """The CAS refuses the quiet win — ~~one upsert; §5.4 has no
        reassignment edge~~ (0122: two legs now, and the RULED
        /reassign edge exists — named, reasoned, sealing the closure) —
        so a bare second assign must still REFUSE rather than overwrite
        whoever was already told to do the work: the edge is the ruled
        act, never a write that wins."""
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
        # the blank card's OWN `unassigned` row, named: an ack aimed at the
        # row that exists must still refuse (a random id would miss it and
        # prove nothing about the state clause).
        with self.conn.cursor() as cur:
            cur.execute(f"SELECT assignment_id FROM {TABLE} WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            blank_row = str(cur.fetchone()[0])
        with self.assertRaises(ValueError):
            acknowledge(self.conn, tenant_id=T1, card_id=card,
                        assignment_id=blank_row, now=NOW)
        with self.assertRaises(ValueError):
            acknowledge(self.conn, tenant_id=T1, card_id=self._card(),
                        assignment_id=str(uuid.uuid4()), now=NOW)
        # …and no second ack: the clock starts once.
        aid = assign_card(self.conn, tenant_id=T1, card_id=card,
                          assignee_ref="seat-locksmith-day",
                          assigned_by="dispatch.rivera",
                          ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        acknowledge(self.conn, tenant_id=T1, card_id=card,
                    assignment_id=aid, now=NOW)
        with self.assertRaises(ValueError):
            acknowledge(self.conn, tenant_id=T1, card_id=card,
                        assignment_id=aid, now=NOW)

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
        aid = assign_card(self.conn, tenant_id=T1, card_id=acked,
                          assignee_ref="seat-locksmith-day",
                          assigned_by="dispatch.rivera",
                          ack_deadline=NOW - timedelta(minutes=1), now=NOW)
        acknowledge(self.conn, tenant_id=T1, card_id=acked,
                    assignment_id=aid, now=NOW)
        never = self._blank()          # a row that was never assigned
        already = self._card()         # past deadline but ALREADY escalated
        self._assign(already, deadline=NOW - timedelta(minutes=1),
                     escalated=NOW)
        found = {s.card_id for s in stale_assignments(
            self.conn, tenant_id=T1, now=NOW)}
        self.assertIn(late, found)
        for not_stale in (early, acked, already, never):
            self.assertNotIn(not_stale, found)

    def test_A_SWEEP_THAT_CANNOT_SEE_ITS_TENANT_REFUSES_INSTEAD_OF_FINDING_NOTHING(self):
        """**THE ONE SITE WHERE "A QUIET VETO" IS LITERALLY TRUE.**

        `tenancy.py` names three readers whose empty result is mistaken
        for good news, and a sweep of the criteria engine found the
        guard unwitnessed in all of them. But at the criteria sites the
        very next line looks a card up and fails closed under the same
        RLS, so the caller still refuses — loudly, with a worse message.
        **Here there is no next line.** `stale_assignments` asserts the
        session tenant and then returns a SET, and nothing downstream
        can tell an empty sweep from a campus where every owner
        acknowledged in time. §5.4's *"delay never becomes a quiet
        veto"* becomes exactly that, on an unset environment variable.

        Measured as a real NOSUPERUSER NOBYPASSRLS role, because a
        superuser bypasses RLS entirely and this suite is otherwise
        structurally blind to the thing it is about."""
        from packages.spine.assign.store import stale_assignments as sweep
        card = self._blank()
        assign_card(self.conn, tenant_id=T1, card_id=card,
                    assignee_ref="seat-locksmith-day",
                    assigned_by="dispatch.rivera",
                    ack_deadline=NOW - timedelta(minutes=1), now=NOW)
        with self.conn.cursor() as cur:
            cur.execute("DROP ROLE IF EXISTS probe_stale_sweep")
            cur.execute("CREATE ROLE probe_stale_sweep LOGIN PASSWORD 'p' "
                        "NOSUPERUSER NOBYPASSRLS")
            cur.execute("GRANT USAGE ON SCHEMA spine TO probe_stale_sweep")
            cur.execute(f"GRANT SELECT ON {TABLE} TO probe_stale_sweep")
        dsn = db_util.DSN.replace("postgres:test@", "probe_stale_sweep:p@")
        try:
            with psycopg.connect(dsn, autocommit=True) as probe:
                with probe.cursor() as cur:
                    cur.execute("SELECT rolsuper FROM pg_roles WHERE "
                                "rolname = current_user")
                    self.assertFalse(cur.fetchone()[0],
                                     "the probe is privileged, so RLS says "
                                     "nothing here and this measures nothing")
                    # THE HARM, DRIVEN: with no session context the sweep's
                    # own query returns EMPTY — there is no lookup after
                    # the guard that could fail closed instead.
                    cur.execute(
                        f"SELECT count(*) FROM {TABLE} WHERE tenant_id = %s "
                        "AND state = 'assigned' AND escalated_at IS NULL "
                        "AND ack_deadline < %s", (T1, NOW))
                    self.assertEqual(
                        cur.fetchone()[0], 0,
                        "RLS did not empty the read, so the silent veto "
                        "this witness is about is not reachable and the "
                        "refusal below proves nothing")
                # …and THAT is what the guard converts into a refusal.
                with self.assertRaises(ValueError) as caught:
                    sweep(probe, tenant_id=T1, now=NOW)
                self.assertIn("no tenant context", str(caught.exception))
                # POSITIVE CONTROL: the same role, the same connection,
                # the context set — the stale assignment IS found. Without
                # this, "refuses always" would pass the line above.
                with probe.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, "
                                "false)", (T1,))
                self.assertIn(card, {s.card_id for s in
                                     sweep(probe, tenant_id=T1, now=NOW)},
                              "the row is invisible to this role even WITH "
                              "a context, so the empty read above was a "
                              "grant problem and not the GUC")
        finally:
            with self.conn.cursor() as cur:
                cur.execute(f"REVOKE ALL ON {TABLE} FROM probe_stale_sweep")
                cur.execute("REVOKE USAGE ON SCHEMA spine FROM "
                            "probe_stale_sweep")
                cur.execute("DROP ROLE IF EXISTS probe_stale_sweep")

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

    def test_THE_WRITE_PATH_SEALS_BOTH_ACTS_and_the_mapping_gap_stays_known(self):
        """**THE SENTINEL'S SECOND FIRING, REWRITTEN AS ITS OWN MESSAGE
        DEMANDED (R-2, 2026-08-28).** This witness was born
        `test_NOTHING_IN_THIS_MODULE_SEALS_ANYTHING_AND_THAT_IS_THE_GAP`
        and asserted the write path staged NOTHING — §5.4's "clocked and
        sealed" half-kept. R-2 built the seals, so the witness now
        DEMANDS them: both acts stage their literals with the human's
        own name under 0002's ratified actor word, in the same
        transaction as the state they record. (First firing: 2026-08-27,
        the M2 gate, when ② mapped `assign_stale` — the history is in
        this block's own prior wording, in git.)"""
        card = self._blank()
        aid = assign_card(self.conn, tenant_id=T1, card_id=card,
                          assignee_ref="seat-locksmith-day",
                          assigned_by="dispatch.rivera",
                          ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        acknowledge(self.conn, tenant_id=T1, card_id=card,
                    assignment_id=aid, now=NOW)
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal, payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "ORDER BY created_at, staging_id", (T1, card))
            rows = cur.fetchall()
        self.assertEqual([lit for lit, _ in rows],
                         ["assign.assigned", "assign.acknowledged"],
                         "§5.4's two acts must seal, in their order — "
                         "the pre-R-2 write path staged NOTHING")
        assigned, acked = rows[0][1], rows[1][1]
        self.assertEqual(assigned["_actor"],
                         {"type": "human", "ref": "dispatch.rivera"},
                         "the dispatcher's act carries the dispatcher")
        self.assertEqual(assigned["assignee"], "seat-locksmith-day")
        self.assertEqual(acked["_actor"],
                         {"type": "human", "ref": "seat-locksmith-day"},
                         "the ack is the ASSIGNEE's own statement")
        # the ruled mapping stands exactly as ② chose it:
        from packages.spine.statespec.model import REFINEMENT
        self.assertEqual(
            REFINEMENT.get("assign_stale"), ("assign.stale_escalated",),
            "Q-18 ②'s ruled carrier is gone or widened — the NEW action "
            "carries exactly this one literal (the one-literal-per-action "
            "invariant the ruling chose over widening stale_escalate)")
        # …while assigned/acknowledged stay UNMAPPED, and that is now the
        # DISCLOSED shape, not a gap: they are sub-machine events of
        # `spine.assignment_states`, and CardState carries NO assignment
        # axis — minting one (guards, terminals interaction, state-space
        # growth) is a FOUNDER-LANE statespec decision, not a build's.
        # The tripwire stays armed for that ruling's day:
        mapped = {lit for lits in REFINEMENT.values() for lit in lits}
        for lit in ("assign.assigned", "assign.acknowledged",
                    "assign.reassigned", "assign.acknowledged_on_behalf"):
            self.assertNotIn(
                lit, mapped,
                f"{lit} is now mapped to an action — the assignment AXIS "
                "was ruled, so rewrite this witness to demand the "
                "mapping's shape")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_literals WHERE "
                        "literal = 'assign.stale_escalated'")
            self.assertEqual(cur.fetchone()[0], 1,
                             "assign.stale_escalated left the closed table")

    def test_the_sealed_acts_REACH_THE_PERMANENT_CHAIN(self):
        """**THE M5a LESSON, APPLIED AT BIRTH: staging is not the record;
        the CHAIN is.** Both acts fold clean under 0002's actor
        vocabulary and land in spine.events with the humans' own names —
        the witness the release arc had to learn by corpse, written here
        before any gate could drive one."""
        from packages.spine.store.fold import fold_staging
        card = self._blank()
        aid = assign_card(self.conn, tenant_id=T1, card_id=card,
                          assignee_ref="seat-locksmith-day",
                          assigned_by="dispatch.rivera",
                          ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        acknowledge(self.conn, tenant_id=T1, card_id=card,
                    assignment_id=aid, now=NOW)
        out = fold_staging(self.conn, tenant_id=T1)
        self.assertEqual(out["quarantined"], 0,
                         "an assignment seal POISONED at the fold — the "
                         "act left no permanent record")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT literal, actor_type, actor_ref FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY seq",
                (T1, card))
            self.assertEqual(cur.fetchall(),
                             [("assign.assigned", "human",
                               "dispatch.rivera"),
                              ("assign.acknowledged", "human",
                               "seat-locksmith-day")])

    def test_AN_ASSIGNMENT_WRITE_CANNOT_CROSS_A_TENANT(self):
        """The write path, not just the schema: `assign_card` takes a
        tenant and a card and must not be able to pair them wrongly.
        BOTH LAYERS — the function refuses by name, and the raw insert
        underneath it is still refused by the composite FK, so the
        function's guard is defence in depth and not a replacement."""
        theirs = self._card(T2)
        with self.assertRaises(ValueError):
            assign_card(self.conn, tenant_id=T1, card_id=theirs,
                        assignee_ref="seat-locksmith-day",
                        assigned_by="dispatch.rivera",
                        ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        with self.assertRaises(psycopg.errors.ForeignKeyViolation):
            self._assign(theirs, tenant=T1)
        with self.assertRaises(ValueError):
            acknowledge(self.conn, tenant_id=T1, card_id=theirs,
                        assignment_id=str(uuid.uuid4()), now=NOW)

    def test_THE_SWEEP_NEVER_RETURNS_ANOTHER_TENANTS_STALE_CARD(self):
        """**A door falsified my own sabotage claim here.** I recorded in
        a permanent commit message that the sweep's tenant filter was
        "caught by name"; it was not, because NO T2 ASSIGNMENT ROW HAD
        EVER BEEN CREATED in this file — the two cross-tenant witnesses
        both assert an exception and leave nothing behind, so a
        tenant-blind sweep had nothing to over-return. My mutant errored
        on a type-inference failure and I read the non-zero exit as a
        catch. **A FAILED SABOTAGE ANCHOR IS EVIDENCE, NOT A PASS** — my
        own standing lesson, violated by not asking WHY it failed. This
        fixture is what makes the clause falsifiable."""
        mine = self._blank()
        assign_card(self.conn, tenant_id=T1, card_id=mine,
                    assignee_ref="seat-locksmith-day",
                    assigned_by="dispatch.rivera",
                    ack_deadline=NOW - timedelta(minutes=5), now=NOW)
        theirs = self._card(T2)
        self._assign(theirs, tenant=T2, deadline=NOW - timedelta(minutes=5))
        found = {s.card_id for s in stale_assignments(
            self.conn, tenant_id=T1, now=NOW)}
        self.assertIn(mine, found)
        self.assertNotIn(theirs, found,
                         "the sweep returned another tenant's stale "
                         "assignment")
        # …and the ANCHOR: that row really is stale by every other
        # clause, so its absence is the TENANT filter and nothing else.
        # The session must CLAIM T2 to ask about T2 — the tenancy guard
        # refuses a sweep whose session tenant differs from the one it
        # is asked about, because RLS applies the SESSION's and the
        # answer would be about a different campus.
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
        try:
            self.assertIn(theirs, {s.card_id for s in stale_assignments(
                self.conn, tenant_id=T2, now=NOW)},
                "the T2 row is not stale at all, so excluding it from the "
                "T1 sweep proves nothing about the tenant filter")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))

    def test_A_TERMINAL_CARD_TAKES_NO_ASSIGNMENT(self):
        """§5.9 confines the sub-machine to `acknowledged → in_progress`.
        A door measured assignments landing on every terminal, and the
        stale sweep then handing back cards the statespec's own
        `stale_escalate` guard forbids escalating — so the escalation, if
        it existed, would page a backup owner and a manager about a card
        that closed. Derived from the ratified `TERMINALS`, so §5.9
        adding one tightens this the same day."""
        from packages.spine.statespec.model import TERMINALS
        self.assertTrue(TERMINALS, "the terminal set is empty")
        # `0003`'s honesty CHECKs bind the tracks together — a
        # `closed_unverified` base demands a `closed_unverified` resolve
        # and `resolved` demands `verified_resolved` + `protect_complete`
        # — so the fixture must build a LAWFUL terminal card or the
        # refusal below could come from the constraint instead of the
        # guard. Read from the constraints, not invented.
        tracks = {"resolved": ("verified_resolved", "protect_complete"),
                  "closed_unverified": ("closed_unverified", "none"),
                  "closed_not_campus": ("none", "none"),
                  "merged": ("none", "none")}
        self.assertEqual(sorted(tracks), sorted(b.value for b in TERMINALS),
                         "a terminal was added or removed in §5.9: give "
                         "it a lawful track pairing here")
        for base in sorted(b.value for b in TERMINALS):
            card = self._card()
            resolve, protect = tracks[base]
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.cards SET base = %s, resolve = %s, "
                            "protect = %s WHERE tenant_id = %s AND card_id = %s",
                            (base, resolve, protect, T1, card))
            with self.subTest(base=base):
                with self.assertRaises(ValueError):
                    assign_card(self.conn, tenant_id=T1, card_id=card,
                                assignee_ref="seat-locksmith-day",
                                assigned_by="dispatch.rivera",
                                ack_deadline=NOW + timedelta(minutes=30),
                                now=NOW)
        # THE ANCHOR: a NON-terminal card takes one, or this witness is
        # measuring a function that refuses everything.
        assign_card(self.conn, tenant_id=T1, card_id=self._card(),
                    assignee_ref="seat-locksmith-day",
                    assigned_by="dispatch.rivera",
                    ack_deadline=NOW + timedelta(minutes=30), now=NOW)

    def test_A_TERMINAL_CARD_TAKES_NO_ACKNOWLEDGMENT_EITHER(self):
        """The sibling. When I cure, I sweep every sibling — the door
        found this class of half-application twice in G-17.

        AND THE REFUSAL LEAVES AN ORPHAN, NAMED (the terminal-orphan
        wedge, 2026-08-29): this row is now stuck `'assigned'` forever —
        ack refused here, never swept (the escalation arm excludes
        terminal bases), reassign refused too (the store's terminal
        guard runs first). Since the 4AM arc it at least VANISHES from
        the dispatch lane (dispatch_read mirrors the arm's exclusion,
        witnessed in test_console_dispatch), but the row itself has no
        honest end until the VOID half of the exit fork exists — the
        reassign edge is the transfer half; void is his next vocabulary
        word, ⚑ on sheets/DISPATCH_LANE.md."""
        card = self._blank()
        aid = assign_card(self.conn, tenant_id=T1, card_id=card,
                          assignee_ref="seat-locksmith-day",
                          assigned_by="dispatch.rivera",
                          ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base = 'merged' WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
        with self.assertRaises(ValueError):
            acknowledge(self.conn, tenant_id=T1, card_id=card,
                        assignment_id=aid, now=NOW)

    def test_EVERY_CLOCK_THIS_MODULE_ACCEPTS_MUST_BE_AN_INSTANT(self):
        """A naive datetime is compared in the SESSION's timezone. A door
        measured a card three hours in the FUTURE reported stale under
        `America/Chicago`, and a genuinely stale one vanishing under
        `Asia/Kolkata`; `now='now'` substituted the database's clock for
        the caller's and `'infinity'` made every row stale. 0049 bounded
        all five clocks ON THE ROW and left the one they are compared
        against unbounded."""
        naive = datetime(2026, 8, 4, 4, 0)
        card = self._blank()
        for bad in (naive, "now", "infinity", None):
            with self.subTest(clock=repr(bad)):
                with self.assertRaises(TypeError):
                    stale_assignments(self.conn, tenant_id=T1, now=bad)
                with self.assertRaises(TypeError):
                    assign_card(self.conn, tenant_id=T1, card_id=card,
                                assignee_ref="seat-locksmith-day",
                                assigned_by="dispatch.rivera",
                                ack_deadline=NOW, now=bad)
                with self.assertRaises(TypeError):
                    acknowledge(self.conn, tenant_id=T1, card_id=card,
                                assignment_id=str(uuid.uuid4()),
                                now=bad)

    def test_THE_DEADLINE_BOUNDARY_IS_PAST_NOT_PRESENT(self):
        """§5.4 escalates a deadline that has PASSED. Exactly-now is not
        past. The door found the direction witnessed and the boundary
        not."""
        card = self._blank()
        assign_card(self.conn, tenant_id=T1, card_id=card,
                    assignee_ref="seat-locksmith-day",
                    assigned_by="dispatch.rivera", ack_deadline=NOW, now=NOW)
        self.assertNotIn(card, {s.card_id for s in stale_assignments(
            self.conn, tenant_id=T1, now=NOW)})
        self.assertIn(card, {s.card_id for s in stale_assignments(
            self.conn, tenant_id=T1, now=NOW + timedelta(microseconds=1))})


if __name__ == "__main__":
    unittest.main()
