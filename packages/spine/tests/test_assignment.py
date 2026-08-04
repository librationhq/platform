# G-18 piece 1 · THE ASSIGNMENT, AND THE RESTRAINT. RED-FIRST.
#
# §5.4's fourth law is not about machinery, it is about people: per-worker
# timing is purpose-bound IN SCHEMA, and **cross-card per-worker
# aggregation is a missing capability, not a setting — no query surface,
# no export contains it.**
#
# The witnesses that matter, and why each is shaped the way it is:
#
#   * `test_NO_ROLE_ANYWHERE_CAN_SELECT_THE_WORKER_COLUMN` asks the
#     PRIVILEGE SYSTEM over EVERY role the cluster has, derived from
#     `pg_roles` — not a list of the roles I happened to think of.
#   * `test_NO_QUERY_SURFACE_ANYWHERE_DEPENDS_ON_THE_WORKER_COLUMN` asks
#     `pg_depend` for every view/rule that depends on that column. A text
#     scan for the column NAME would miss `SELECT assignee_ref AS who`;
#     a rewrite dependency cannot be aliased away.
#   * the tenancy leg is TWO-SIDED — the lawful insert must land, or the
#     refusal proves nothing but a broken fixture.
#   * the reduced session proves it is reduced by failing a KNOWN-DENIED
#     probe first (`0017` revoked ALL on `spine.reports` from the reader).
#     A negative from an un-reduced session is not a negative.
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
NOW = datetime(2026, 8, 4, 4, 0, tzinfo=timezone.utc)

# The one column §5.4 restrains. Named once; every witness derives from it.
WORKER_COLUMN = "assignee_ref"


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

    def _assign(self, card, *, tenant=T1, seat="seat-locksmith-day",
                by="dispatch.rivera", state="assigned",
                deadline=NOW + timedelta(minutes=30), acked=None):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.assignments (tenant_id, card_id, state, "
                "assignee_ref, assigned_by, assigned_at, ack_deadline, "
                "acknowledged_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s) "
                "RETURNING assignment_id",
                (tenant, card, state, seat, by, NOW, deadline, acked))
            return str(cur.fetchone()[0])

    # ── the sub-machine (§5.4, via §5.9's canonical machine) ──────────
    def test_the_SUBMACHINE_ADMITS_ONLY_ITS_TWO_STATES(self):
        """`unassigned → assigned → assignee_acknowledged`, and
        `unassigned` is the ABSENCE of a row — so a row saying
        'unassigned' is a third meaning for a state, which is
        presumed-versus-confirmed in a state machine's clothes."""
        card = self._card()
        self._assign(card)  # the lawful one lands, or nothing below counts
        for bad in ("unassigned", "acknowledged", "in_progress", ""):
            with self.subTest(state=bad), self.assertRaises(
                    psycopg.errors.CheckViolation):
                self._assign(self._card(), state=bad)

    def test_AN_ACK_STATE_WITHOUT_AN_ACK_TIME_IS_REFUSED_AND_SO_IS_ITS_TWIN(self):
        """Both directions. `0042` shipped two CHECKs and `0044` shipped
        one; this is that lesson, spent in advance."""
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._assign(self._card(), state="assignee_acknowledged",
                         acked=None)
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._assign(self._card(), state="assigned", acked=NOW)
        # …and the lawful pairing of each side lands.
        self._assign(self._card(), state="assignee_acknowledged", acked=NOW)
        self._assign(self._card(), state="assigned", acked=None)

    def test_A_DEADLINE_ALREADY_PAST_AT_ASSIGNMENT_TIME_IS_LAWFUL(self):
        """The route seals `ack_deadline` when it ROUTES; a dispatcher may
        assign after it has passed, and that assignment is stale the
        moment it exists. A CHECK demanding `ack_deadline > assigned_at`
        would indict a lawful design — and a guard that indicts a lawful
        design gets loosened later, by me, under deadline."""
        self._assign(self._card(), deadline=NOW - timedelta(hours=2))

    def test_ONE_LIVE_ASSIGNMENT_PER_CARD(self):
        card = self._card()
        self._assign(card)
        with self.assertRaises(psycopg.errors.UniqueViolation):
            self._assign(card, seat="seat-locksmith-night")

    # ── tenancy: the shape a G-17 rider exploited ─────────────────────
    def test_AN_ASSIGNMENT_CANNOT_BE_ATTACHED_TO_ANOTHER_TENANTS_CARD(self):
        """TWO-SIDED. The composite FK is the whole point: `card_id` alone
        is a surrogate PK, and a rider used exactly that shape to put a T1
        row on a T2 card."""
        mine = self._card(T1)
        theirs = self._card(T2)
        self._assign(mine)  # the lawful side, first
        with self.assertRaises(psycopg.errors.ForeignKeyViolation):
            self._assign(theirs, tenant=T1)

    # ── THE RESTRAINT (§5.4 / Goal §11) ───────────────────────────────
    def test_NO_ROLE_ANYWHERE_CAN_SELECT_THE_WORKER_COLUMN(self):
        """DERIVED OVER EVERY ROLE THE CLUSTER HAS. A list of the roles I
        thought of is a hand-maintained list wearing a law's clothes —
        this campaign has paid for that sentence six times."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT rolname FROM pg_roles WHERE NOT rolsuper "
                "AND rolname NOT LIKE 'pg\\_%' "
                "AND rolname <> (SELECT relowner::regrole::text "
                "                FROM pg_class "
                "                WHERE oid = 'spine.assignments'::regclass)")
            roles = [r[0] for r in cur.fetchall()]
            self.assertTrue(roles, "no unprivileged role exists, so this "
                                   "witness cannot fail")
            exposed = []
            for role in roles:
                cur.execute("SELECT has_column_privilege(%s, "
                            "'spine.assignments', %s, 'SELECT')",
                            (role, WORKER_COLUMN))
                if cur.fetchone()[0]:
                    exposed.append(role)
            self.assertEqual(
                [], exposed,
                f"{WORKER_COLUMN} is §5.4's restrained column: individual "
                f"timing exists solely inside a live card's context, so no "
                f"role reads it from the table")
            # THE ANCHOR: the same question about a column that IS granted
            # must answer YES, or this witness is measuring nothing. Asked
            # of the OWNER, because `0017`'s law is that the reader holds
            # nothing on a base table — it reads `console.*` only.
            cur.execute("SELECT has_column_privilege('spine_console_owner', "
                        "'spine.assignments', 'state', 'SELECT')")
            self.assertTrue(cur.fetchone()[0],
                            "the owner cannot see the assignment at all, so "
                            "the negative above proves nothing")
            # …and the restrained column is withheld from the OWNER TOO,
            # which is what makes it unreachable THROUGH a definer view
            # rather than merely unselected BY one (`0028`'s lesson on
            # `ai_runs.input_refs`, applied in advance).
            cur.execute("SELECT has_column_privilege('spine_console_owner', "
                        "'spine.assignments', %s, 'SELECT')", (WORKER_COLUMN,))
            self.assertFalse(cur.fetchone()[0],
                             "the console OWNER holds the restrained column, "
                             "so a definer view can project it at any time")

    def test_NO_QUERY_SURFACE_ANYWHERE_DEPENDS_ON_THE_WORKER_COLUMN(self):
        """§5.4: *no query surface, no export contains it*. Asked of
        `pg_depend`, which records a view's rewrite dependency per COLUMN —
        so `SELECT assignee_ref AS who` is caught and a name scan would
        not be. Any schema, any name, any time."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT DISTINCT dependent.relname "
                "FROM pg_depend d "
                "JOIN pg_rewrite rw ON rw.oid = d.objid "
                "JOIN pg_class dependent ON dependent.oid = rw.ev_class "
                "JOIN pg_attribute a ON a.attrelid = d.refobjid "
                "                   AND a.attnum = d.refobjsubid "
                "WHERE d.refobjid = 'spine.assignments'::regclass "
                "  AND d.classid = 'pg_rewrite'::regclass "
                "  AND a.attname = %s", (WORKER_COLUMN,))
            self.assertEqual(
                [], [r[0] for r in cur.fetchall()],
                "a view depends on the restrained column — cross-card "
                "per-worker aggregation is a MISSING CAPABILITY, not a "
                "setting, and a view is a capability")

    def test_THE_RESTRAINT_HOLDS_IN_A_GENUINELY_REDUCED_SESSION(self):
        """The privilege catalog can be read wrong; this reads the ERROR.
        The session proves it is reduced by failing a KNOWN-DENIED probe
        first — `0017` revoked ALL on `spine.reports` from the reader —
        because a negative from an un-reduced session is not a negative."""
        card = self._card()
        self._assign(card, seat="seat-locksmith-day")
        with self.conn.cursor() as cur:
            cur.execute("DROP ROLE IF EXISTS probe_restraint")
            cur.execute("CREATE ROLE probe_restraint LOGIN PASSWORD 'probe' "
                        "NOSUPERUSER NOBYPASSRLS")
            cur.execute("GRANT spine_console_reader TO probe_restraint")
        try:
            dsn = db_util.DSN.replace("postgres:test@", "probe_restraint:probe@")
            with psycopg.connect(dsn, autocommit=True) as other:
                with other.cursor() as cur:
                    cur.execute("SET ROLE spine_console_reader")
                    cur.execute("SELECT rolsuper FROM pg_roles WHERE "
                                "rolname = current_user")
                    self.assertFalse(cur.fetchone()[0],
                                     "the probe session is privileged, so "
                                     "this witness cannot fail")
                    with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                        cur.execute("SELECT report_id FROM spine.reports")
                with other.cursor() as cur:
                    with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                        cur.execute(f"SELECT {WORKER_COLUMN} FROM "
                                    "spine.assignments")
                with other.cursor() as cur:
                    # …and an aggregate is refused for the same reason, which
                    # is the sentence §5.4 actually wrote.
                    with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                        cur.execute(f"SELECT {WORKER_COLUMN}, count(*) FROM "
                                    f"spine.assignments GROUP BY 1")
                with other.cursor() as cur:
                    # THE DISCRIMINATOR — through the reader's OWN
                    # projection, which is the only surface `0017` leaves
                    # it. Without this the refusals above would be equally
                    # true of a console that cannot do its job.
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                                (T1,))
                    cur.execute("SELECT state, assigned_by, ack_deadline "
                                "FROM console.card_assignment")
                    self.assertTrue(
                        cur.fetchall(),
                        "the reader sees no assignment at all, so the "
                        "refusals above are about the TABLE, not the COLUMN")
                with other.cursor() as cur:
                    # …and the restrained column is not reachable through
                    # the projection either — asked as a COLUMN error,
                    # since a column absent from a view is not a privilege
                    # refusal (4c's empty-witness trap, avoided by naming
                    # the expected error rather than assuming one).
                    with self.assertRaises(psycopg.errors.UndefinedColumn):
                        cur.execute(f"SELECT {WORKER_COLUMN} FROM "
                                    "console.card_assignment")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("REVOKE spine_console_reader FROM probe_restraint")
                cur.execute("DROP ROLE IF EXISTS probe_restraint")


if __name__ == "__main__":
    unittest.main()
