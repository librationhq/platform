# G-15 piece 1 · THE OPERATOR READ PATH. RED-FIRST.
#
# The witness to protect is
# `test_a_FOREIGN_tenants_cards_are_absent_AND_a_superuser_sees_them`.
# Every other test here could pass against a system with no isolation at
# all, because a query that returns only your own rows looks identical to
# a query that would return everyone's if anyone else existed. That test
# asserts BOTH halves — the reader sees no foreign card, and a superuser
# running the SAME query on the SAME data sees them all. Without the
# second half it is not a tenancy test; it is a test that the fixture has
# one tenant in it.
#
# That trap has bitten this slice repeatedly: three times a witness
# passed because it could not reach the condition it named. Here it would
# have been the fourth, and the shape is nastier than usual because the
# false version reads like a real security test.
from datetime import timedelta
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console.queue import (  # noqa: E402
    READER_ROLE, QueueRow, read_evidence, read_queue)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.order import triage_order  # noqa: E402

T1 = db_util.TENANT


class ConsoleReadPathTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.T2 = str(uuid.uuid4())
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, %s, %s, true)",
                        (cls.T2, "second-campus", "Second Campus"))
        cls.own = cls._seed(cls, T1, "the elevator is out in Aspen Hall",
                            priority="normal",
                            reporter="j.okonkwo@example.edu")
        cls.urgent = cls._seed(cls, T1, "smell of gas near the loading dock",
                               priority="tripwire_lexicon")
        cls.shielded = cls._seed(
            cls, T1, "I am the only night custodian on 3rd shift and my "
            "supervisor has been telling me to skip the inspections",
            priority="normal", shield="elevated")
        cls.foreign = cls._seed(cls, cls.T2, "a different campus entirely",
                                priority="normal")
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _seed(self, tenant, text, *, priority, shield="default",
              reporter=None, card_id=None, created_at=None):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant,))
            cols, vals = ["tenant_id"], [tenant]
            if card_id is not None:
                cols.append("card_id")
                vals.append(card_id)
            if created_at is not None:
                cols.append("created_at")
                vals.append(created_at)
            placeholders = ", ".join("%s" for _ in vals)
            cur.execute(
                f"INSERT INTO spine.cards ({', '.join(cols)}) "
                f"VALUES ({placeholders}) RETURNING card_id",
                vals)
            card = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "shield_level, content_text, provenance, intake_priority) "
                "VALUES (%s, %s, 'member_web', %s, 'unverified', %s, %s, "
                "'{}', %s)",
                (tenant, card, reporter, shield, text, priority))
        return str(card)

    def _as_reader(self, sql, tenant=T1, seat=None):
        """Run one statement under the reduced role, returning rows or the
        exception class name. `seat` claims a reader seat for 0038's
        existence-scoping predicate — a CLAIM, like the tenant GUC, and
        LOCAL so it dies with the transaction."""
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute(f"SET LOCAL ROLE {READER_ROLE}")
                cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                            (tenant,))
                if seat is not None:
                    cur.execute("SELECT set_config('app.reader_seat', %s, "
                                "true)", (seat,))
                try:
                    cur.execute(sql)
                    return cur.fetchall()
                except psycopg.errors.InsufficientPrivilege:
                    return "DENIED"

    # ── the shield ────────────────────────────────────────────────────
    def test_the_reader_is_SEALED_OUT_of_the_base_table_yet_still_works(self):
        """THE DISCRIMINATOR, re-aimed after 0017 moved the shield.

        Under 0015 the reader held COLUMN-level grants on
        `spine.reports`, so the discriminator was "reporter_ref denied,
        content_text readable" — proving the grant was column-shaped
        rather than absent. A door then showed those same grants let the
        reader walk around the view's elevated-content CASE:

            SET ROLE spine_console_reader;
            SELECT content_text FROM spine.reports
             WHERE shield_level = 'elevated';   -- returned the content

        0017 makes the view a DEFINER view owned by an unprivileged role
        and revokes the reader from the base tables entirely. So the
        discriminator moves: the reader must be sealed out of
        `spine.reports` COMPLETELY, and must still get real content
        through the projection — because "denied everything" is equally
        true of a role that cannot do its job at all."""
        for reach in ("SELECT reporter_ref FROM spine.reports",
                      "SELECT content_text FROM spine.reports",
                      "SELECT * FROM spine.reports",
                      "SELECT card_id FROM spine.cards"):
            with self.subTest(reach=reach):
                self.assertEqual(
                    self._as_reader(reach), "DENIED",
                    "the reader can reach the base table — so the view's "
                    "withholding is a habit, not a grant")
        rows = read_queue(self.conn, tenant_id=T1).rows
        self.assertTrue(rows, "the reader is sealed out of everything, "
                              "including its own projection — this witness "
                              "would pass against a console that cannot work")
        self.assertTrue(any(r.content_text for r in rows),
                        "no row carries content an operator could act on")

    def test_read_queue_REFUSES_a_connection_already_in_a_transaction(self):
        """A door measured the leak: inside an open transaction psycopg
        opens a SAVEPOINT, and `RELEASE SAVEPOINT` does not undo
        `SET LOCAL`. The connection stayed reduced, the caller's tenant
        context was silently replaced, and a later write failed with
        `permission denied for table cards` — far from the cause.

        The shield held throughout, so no person-data escaped. What
        escaped was the truth about the connection."""
        with psycopg.connect(db_util.DSN, autocommit=True) as other:
            with other.transaction():
                with self.assertRaises(RuntimeError):
                    read_queue(other, tenant_id=T1)
            # …and having refused, it left nothing behind.
            with other.cursor() as cur:
                cur.execute("SELECT current_user")
                self.assertNotEqual(cur.fetchone()[0], READER_ROLE)

    def test_a_role_that_cannot_assume_the_reader_fails_BY_NAME(self):
        """P1-4. 0015 grants the reader `TO CURRENT_USER` — whoever
        APPLIED the migration. Under a superuser that grant is a NO-OP
        (a superuser may assume any role), so nothing exercises it, and
        the day migrations run as a role the application is not — Q-7
        rec 1, the RECOMMENDED posture — `SET LOCAL ROLE` raises in front
        of an operator from a line that reads like boilerplate.

        Naming the grantee means the schema must create the app's role,
        and which role that is belongs to the founder (Q-12, parked). So
        this does not decide it. It asserts the failure NAMES ITS OWN
        CAUSE instead of arriving as an unreadable 500."""
        # IT HAS TO BE A REAL CONNECTION. The first version did
        # `SET ROLE probe` on the existing superuser connection and no
        # error came: PostgreSQL checks role membership against the
        # SESSION user, not the current one, so a superuser session can
        # still `SET ROLE` to anything after reducing itself. The witness
        # could not reach its own condition — the same trap, again — so
        # the probe role LOGS IN.
        with self.conn.cursor() as cur:
            cur.execute("DROP ROLE IF EXISTS probe_no_membership")
            cur.execute("CREATE ROLE probe_no_membership LOGIN PASSWORD "
                        "'probe' NOSUPERUSER NOBYPASSRLS")
        try:
            dsn = db_util.DSN.replace("postgres:test@", "probe_no_membership:probe@")
            with psycopg.connect(dsn, autocommit=True) as other:
                with other.cursor() as cur:
                    cur.execute("SELECT rolsuper FROM pg_roles WHERE "
                                "rolname = session_user")
                    self.assertFalse(cur.fetchone()[0],
                                     "the probe session is privileged, so "
                                     "this witness cannot fail")
                with self.assertRaises(RuntimeError) as caught:
                    read_queue(other, tenant_id=T1)
            self.assertIn(READER_ROLE, str(caught.exception))
            self.assertIn("Q-12", str(caught.exception),
                          "the error does not point at the decision that "
                          "would fix it")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("DROP ROLE IF EXISTS probe_no_membership")

    def test_the_readers_membership_is_COUPLED_to_whoever_applied_0015(self):
        """CHARGE 7, and the door graded me half right: parking the
        grantee is correct, but *"acting on it would be a campaign P0"*
        was true of NAMING it and NOT of WITNESSING the coupling. That
        work was available and I had not taken it.

        0015 says `GRANT spine_console_reader TO CURRENT_USER`. Under a
        superuser applier the grant is a NO-OP — a superuser may assume
        any role — so the membership row it creates is the only evidence
        the coupling exists at all, and nothing looked at it. This asserts
        the shape: the reader is assumable by exactly the role that
        applied the migration, and by nobody else. The day migrations run
        as a role the application is not (Q-7 rec 1, the RECOMMENDED
        posture), that is the row that will be pointing at the wrong
        name."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT pg_get_userbyid(m.member), m.admin_option, "
                "       m.inherit_option, m.set_option "
                "FROM pg_auth_members m "
                "JOIN pg_roles r ON r.oid = m.roleid "
                "WHERE r.rolname = 'spine_console_reader' "
                "ORDER BY 1")
            rows = cur.fetchall()
            cur.execute("SELECT current_user")
            applier = cur.fetchone()[0]
        members = [r[0] for r in rows]
        self.assertEqual(
            members, sorted([applier, "spine_app"]),
            "the reader is assumable by someone other than the migration "
            "applier (0015) and spine_app (0158, #464), or missing one of "
            "them")
        app_rows = [r for r in rows if r[0] == "spine_app"]
        self.assertEqual(
            app_rows, [("spine_app", False, False, True)],
            "spine_app's membership in spine_console_reader must carry "
            "ADMIN FALSE, INHERIT FALSE, SET TRUE (0158)")
        # …and the OWNER is assumable by nobody at all. A definer view's
        # owner that anyone can become is not a boundary.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM pg_auth_members m "
                "JOIN pg_roles r ON r.oid = m.roleid "
                "WHERE r.rolname = 'spine_console_owner'")
            self.assertEqual(cur.fetchone()[0], 0,
                             "spine_console_owner is assumable — the "
                             "definer boundary is not a boundary")

    def test_BOTH_console_roles_are_unprivileged(self):
        """A DEFINER view's entire risk is a privileged owner: the view
        executes as `spine_console_owner`, so if that role ever carried
        SUPERUSER or BYPASSRLS the projection would read every campus's
        rows and RLS would have nothing to say about it. `CREATE ROLE` is
        flagged by the migration lint for exactly this attribute, and a
        text lint cannot see it — only the catalogue can."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT rolname, rolsuper, rolbypassrls FROM "
                        "pg_roles WHERE rolname LIKE 'spine_console%' "
                        "ORDER BY rolname")
            rows = cur.fetchall()
        self.assertEqual([r[0] for r in rows],
                         ["spine_console_owner", "spine_console_reader"],
                         "a console role is missing or an unexpected one "
                         "exists")
        for name, sup, bypass in rows:
            with self.subTest(role=name):
                self.assertFalse(sup, f"{name} is SUPERUSER")
                self.assertFalse(bypass, f"{name} has BYPASSRLS")

    def test_EVERY_console_view_is_owned_by_the_unprivileged_role(self):
        """M22, which survived 0/2. 0018's header calls this "the whole
        safety of the pattern" — a definer view executes as its OWNER, so
        a superuser owner reads every campus's rows and RLS has nothing
        to say. The door mutated `spine.card_triage_signals` to
        `OWNER TO postgres` and measured **26,013 cross-tenant rows**
        against 0, with all 284 tests green.

        `console.queue` stayed belted by its join, so that mutant was
        defence-in-depth rather than a live leak — which is exactly why
        nothing caught it, and exactly why it needs a pin: the next view
        may have no second line.

        This is a CATALOGUE pin and cannot be behavioural. The owner is
        NOLOGIN and granted to nobody, so there is no session that can
        read as it; asking `pg_class.relowner` is the only way to ask."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT n.nspname || '.' || c.relname, "
                "       pg_get_userbyid(c.relowner) "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE c.relkind = 'v' "
                "  AND n.nspname IN ('console', 'spine') ORDER BY 1")
            owners = cur.fetchall()
        self.assertEqual(
            owners,
            [("console.card_evidence", "spine_console_owner"),
             ("console.intake_backlog", "spine_console_owner"),
             ("console.queue", "spine_console_owner"),
             ("spine.card_triage_signals", "spine_console_owner")],
            "a console-path view is owned by someone else — if that owner "
            "is privileged, the view reads every campus's rows")

    def test_the_BACKLOG_belt_holds_without_RLS_too(self):
        """M02, which survived 0/2. `console.queue`'s belt has a witness;
        its sibling did not. The door confirmed the belt IS there and DOES
        bind — only the witness was missing, which is the shape that lets
        a later hand delete it believing it is decoration.

        A FRESH connection, for the reason the queue's belt test learned:
        psycopg auto-prepares, and a prepared plan has row-security baked
        in, so a warm connection never sees the ALTER."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.intake_overflow (tenant_id, "
                        "payload, priority) VALUES (%s, '{}', 'normal')",
                        (self.T2,))
            cur.execute("ALTER ROLE spine_console_owner BYPASSRLS")
        try:
            with psycopg.connect(db_util.DSN, autocommit=True) as fresh:
                page = read_queue(fresh, tenant_id=T1)
            self.assertEqual(
                page.backlog.waiting, 0,
                "with RLS bypassed for the view's owner, another campus's "
                "queued submissions entered this operator's backlog count")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("ALTER ROLE spine_console_owner NOBYPASSRLS")
                cur.execute("DELETE FROM spine.intake_overflow WHERE "
                            "tenant_id = %s", (self.T2,))

    def test_the_BACKLOG_clock_reports_the_OLDEST_wait(self):
        """M31, which survived 0/2 — `min(enqueued_at)` → `max`. The old
        witness only asserted the clock was not None, so the number that
        answers "how long has anyone been waiting" could be inverted to
        "how recently did someone arrive" in silence. Under a flood those
        differ by the whole length of the flood."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.intake_overflow (tenant_id, "
                        "payload, priority, enqueued_at) VALUES "
                        "(%s, '{}', 'normal', now() - interval '3 hours')",
                        (T1,))
            cur.execute("INSERT INTO spine.intake_overflow (tenant_id, "
                        "payload, priority) VALUES (%s, '{}', 'normal')",
                        (T1,))
            cur.execute("SELECT min(enqueued_at), max(enqueued_at) FROM "
                        "spine.intake_overflow WHERE tenant_id = %s", (T1,))
            oldest, newest = cur.fetchone()
        try:
            self.assertNotEqual(oldest, newest, "the two rows landed in "
                                                "the same instant")
            got = read_queue(self.conn, tenant_id=T1).backlog
            self.assertEqual(got.waiting, 2)
            self.assertEqual(got.oldest_enqueued_at, oldest,
                             "the backlog clock reports the most RECENT "
                             "arrival as the wait")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("DELETE FROM spine.intake_overflow WHERE "
                            "tenant_id = %s", (T1,))

    def test_the_views_OWN_tenant_predicate_holds_without_RLS(self):
        """THE BELT, proven rather than asserted. RLS binds the owner
        today because it is NOBYPASSRLS — so the view's own
        `WHERE tenant_id = spine.current_tenant()` is dead weight until
        the day someone grants that attribute, which is precisely the
        day it matters. Grant it here and watch tenancy hold anyway."""
        # A FRESH CONNECTION, and the reason is worth the line: psycopg
        # auto-prepares a statement after repeated use, and a prepared
        # plan has row-security baked in — so on `self.conn`, which has
        # run this query many times by now, `ALTER ROLE … BYPASSRLS`
        # never reaches the plan and this test PASSES WITH THE BELT
        # REMOVED. It caught the sabotage when run alone and missed it in
        # the suite: an order-dependent witness, which is the flaky
        # witness in a new coat. A new session has no cached plan.
        with self.conn.cursor() as cur:
            cur.execute("ALTER ROLE spine_console_owner BYPASSRLS")
        try:
            with psycopg.connect(db_util.DSN, autocommit=True) as fresh:
                cards = {r.card_id for r in read_queue(fresh, tenant_id=T1).rows}
            self.assertIn(self.own, cards, "the belt broke the queue")
            self.assertNotIn(
                self.foreign, cards,
                "with RLS bypassed for the view's owner, the projection "
                "served another campus's card — the belt is not there")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("ALTER ROLE spine_console_owner NOBYPASSRLS")

    def test_the_projection_type_carries_no_reporter_field(self):
        """The second line of defence, asserted as such. If this were the
        only test here, a future hand could add the field and only this
        one line would object."""
        fields = set(QueueRow.model_fields)
        for banned in ("reporter_ref", "reporter", "reporter_id",
                       "reported_by", "contact", "email", "phone"):
            self.assertNotIn(banned, fields)
        self.assertEqual(QueueRow.model_config.get("extra"), "forbid")

    def test_the_reader_reaches_NOTHING_ELSE_in_the_whole_database(self):
        """THE THIRD VERSION OF THIS GUARD, and the first that asks the
        privilege system instead of inferring from a query's shape.

        v1 probed `SELECT * … LIMIT 0` per relation. A door showed
        `SELECT *` is exactly what a COLUMN-level grant denies, so a
        future `GRANT SELECT (person_ref) ON …` read as "not readable"
        and the guard PASSED while the reader could read it.

        v2 added a catalogue query — `WHERE grantee =
        'spine_console_reader'`. A SECOND door planted one line,
        `GRANT SELECT (person_ref) ON spine.dek_registry TO PUBLIC`,
        and ALL 284 TESTS STAYED GREEN while the reader read reporter
        identity: a PUBLIC grant is recorded with `grantee = 'PUBLIC'`,
        so the catalogue half never saw it, and the behavioural half
        still read `SELECT *`'s denial as absence. Both halves blind to
        the same line — and `1b0dce6` had already written in its own
        commit message that a PUBLIC grant is a grant to this very
        reader.

        v3 asks `has_column_privilege` PER COLUMN. That function is the
        privilege system's own answer: it accounts for PUBLIC, for role
        membership, and for column- and table-level grants alike. There
        is no shape of grant it can be asked the wrong way about.
        """
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT c.table_schema || '.' || c.table_name || '.' || "
                "       c.column_name "
                "FROM information_schema.columns c "
                "WHERE c.table_schema NOT IN "
                "      ('pg_catalog', 'information_schema') "
                "  AND has_column_privilege('spine_console_reader', "
                "        (quote_ident(c.table_schema) || '.' || "
                "         quote_ident(c.table_name))::regclass, "
                "        c.column_name, 'SELECT') "
                "ORDER BY 1")
            readable = [r[0] for r in cur.fetchall()]
        self.assertTrue(readable, "the reader can read NOTHING — this "
                                  "witness would pass against a console "
                                  "that cannot work")
        rels = sorted({col.rsplit(".", 1)[0] for col in readable})
        self.assertEqual(rels, ["console.card_evidence",
                                "console.intake_backlog", "console.queue"],
                         "the console reader can read a column of "
                         "something other than its own projections")
        # 0048 briefly added `console.card_assignment` here and 0049
        # withdrew it: it carried `assigned_by` — a NAMED HUMAN —
        # tenant-wide, which is the cross-card worker roll-up Goal §11
        # forbids. §5.4's assignment has NO console surface by
        # declaration (AC-7 debt), and test_assignment holds the law any
        # future one must satisfy.
        # …and no readable column is reporter-identifying, by name. The
        # relation check above is the class guard; this is the instance
        # that matters most, kept because the two fail differently.
        for col in readable:
            name = col.rsplit(".", 1)[1]
            self.assertNotIn(name, ("reporter_ref", "person_ref",
                                    "device_meta", "content_ref"))

    # ── tenancy ───────────────────────────────────────────────────────
    def test_READ_QUEUE_ITSELF_reduces_the_role(self):
        """THE ONE THE FIRST VERSION MISSED, and it is the whole piece.

        Every shield and tenancy witness below runs its SQL through this
        file's own `_as_reader`, which issues its OWN `SET LOCAL ROLE`.
        So they proved the ROLE is shielded and proved NOTHING about the
        production function. A door deleted
        `cur.execute(f"SET LOCAL ROLE {READER_ROLE}")` from `read_queue`
        and all 269 tests stayed green while the function returned 198
        FOREIGN-tenant cards to one tenant's operator, with reporter
        identity reachable on the same connection.

        §IX.10 in one sentence: assert the property OF THE PRODUCTION
        ARTIFACT, never of a copy that happens to agree. The test helper
        was the copy. This test calls `read_queue` and nothing else.

        The connection it is handed is `postgres` — rolsuper,
        rolbypassrls — so WITHOUT the reduction it sees every tenant.
        That is what makes this discriminate rather than describe.
        """
        with self.conn.cursor() as cur:
            cur.execute("SELECT rolsuper, rolbypassrls FROM pg_roles "
                        "WHERE rolname = current_user")
            supers = cur.fetchone()
        self.assertEqual(tuple(supers), (True, True),
                         "the connection under test is NOT privileged, so "
                         "this witness cannot discriminate — it would pass "
                         "against a function that does no reduction at all")

        cards = {r.card_id for r in read_queue(self.conn, tenant_id=T1).rows}
        self.assertIn(self.own, cards)
        self.assertNotIn(
            self.foreign, cards,
            "read_queue returned another campus's card. The function is "
            "not running under the reduced role — whatever the tests "
            "around it prove about that role")

    def test_READ_QUEUE_does_not_leak_the_tenant_context_it_sets(self):
        """`set_config(..., is_local=true)` — the second half of the
        docstring's safety sentence, and a door's mutant flipped it to
        `false` with all 269 green. A caller working as one tenant that
        calls `read_queue` for another must not silently inherit the
        second tenant's context for everything it does next."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (self.T2,))
        read_queue(self.conn, tenant_id=T1).rows
        with self.conn.cursor() as cur:
            cur.execute("SELECT current_setting('app.tenant_id', true)")
            after = cur.fetchone()[0]
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self.assertEqual(after, self.T2,
                         "read_queue replaced the caller's tenant context "
                         "and left it replaced")

    def test_a_FOREIGN_tenants_cards_are_absent_AND_a_superuser_sees_them(
            self):
        """THE ONE. The first half alone is not a tenancy test — with one
        tenant in the fixture it passes against a system with no
        isolation whatsoever. The second half is what makes it
        discriminate: the SAME query, the SAME data, run as the role the
        application actually connects as (`postgres`, rolsuper,
        rolbypassrls) returns the foreign card. So this measures the
        ROLE, which is the thing 0015 changed — not a policy that would
        bind anyone."""
        mine = [str(r[0]) for r in
                self._as_reader("SELECT card_id FROM console.queue", T1)]
        self.assertIn(self.own, mine)
        self.assertNotIn(self.foreign, mine,
                         "a foreign campus's card is in this operator's "
                         "queue")

        theirs = [str(r[0]) for r in
                  self._as_reader("SELECT card_id FROM console.queue",
                                  self.T2)]
        self.assertIn(self.foreign, theirs)
        self.assertNotIn(self.own, theirs)

        # …and the discriminator: unreduced, isolation does not hold.
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (self.T2,))
            cur.execute("SELECT count(*) FROM spine.reports WHERE card_id = %s",
                        (self.own,))
            leaked = cur.fetchone()[0]
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self.assertEqual(
            leaked, 1,
            "the superuser path did NOT see across tenants — then this "
            "test is not measuring the reduced role, and its green means "
            "nothing")

    def test_NO_tenant_context_returns_NOTHING(self):
        """Fail-closed. An unset context must not mean 'everything'."""
        self.assertEqual(self._as_reader("SELECT card_id FROM console.queue",
                                         ""), [])

    # ── the shield's content half ─────────────────────────────────────
    def test_ELEVATED_content_is_withheld_but_the_card_still_APPEARS(self):
        """W4-P2a: content re-identifies, so elevated content renders
        only to shield-cleared roles — and none exists yet. The row stays
        visible on purpose: a card nobody can see aging is an
        operational harm the shield was never meant to cause. Argued in
        0015's header, and owed an existence-scoping pass the moment
        routing can say who is implicated."""
        rows = read_queue(self.conn, tenant_id=T1).rows
        by_card = {r.card_id: r for r in rows}
        self.assertIn(self.shielded, by_card, "an elevated card vanished "
                                              "from the queue entirely")
        self.assertTrue(by_card[self.shielded].content_withheld)
        self.assertIsNone(by_card[self.shielded].content_text)
        # …and the unshielded card is NOT withheld, or the flag would be
        # a constant and the assertion above vacuous.
        self.assertFalse(by_card[self.own].content_withheld)
        self.assertIsNotNone(by_card[self.own].content_text)

    def test_an_ELEVATED_cards_EXISTENCE_is_scoped_from_the_implicated_seat(self):
        """**W6-3 / 0038, the read half.** 0015 withheld CONTENT and
        showed the ROW, and declared existence-scoping owed the moment
        routing could name the implicated chain. Routing now names it
        (`spine.cards.implicated_refs`, recorded by the elevated
        refusal — witnessed in `test_route.py`; this test sets the
        column directly because it is the VIEW's unit, not the path's).

        Three readers, three answers, all asserted:
        the implicated seat does not learn the card EXISTS; an
        unimplicated seat sees the shielded row; a reader claiming no
        seat sees it too, because 0015's aging-harm judgment stands and
        Q-13 owns making seat identity real."""
        card = self._seed(T1, "a matter under shield", priority="normal",
                          shield="elevated")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET implicated_refs = "
                        "ARRAY['seat-facilities-lead'] WHERE tenant_id = %s "
                        "AND card_id = %s", (T1, card))
        q = f"SELECT card_id::text FROM console.queue"
        implicated = [r[0] for r in self._as_reader(q, seat="seat-facilities-lead")]
        self.assertNotIn(card, implicated,
                         "the implicated seat can see that the card EXISTS "
                         "— the retaliation window W6-3 names is open")
        bystander = [r[0] for r in self._as_reader(q, seat="seat-grounds-night")]
        self.assertIn(card, bystander,
                      "an UNIMPLICATED seat lost the row — that is the "
                      "aging harm the shield was never meant to cause")
        # **THE NO-CLAIM LEG NEEDS A CONNECTION WHERE THE GUC HAS
        # NEVER EXISTED.** On this class's shared connection an earlier
        # `set_config(..., LOCAL)` DEFINES `app.reader_seat` for the
        # session; after that transaction it reads as the empty string,
        # not NULL — so a leg run here is an EMPTY-CLAIM reader, and the
        # COALESCE's real fail direction (NULL poisoning the predicate
        # and hiding the row from everyone) is unreachable. A sabotage
        # run proved it: dropping the COALESCE survived this test until
        # this leg moved to a fresh connection.
        empty_claim = [r[0] for r in self._as_reader(q)]
        self.assertIn(card, empty_claim,
                      "a reader claiming the EMPTY seat lost the row")
        with psycopg.connect(db_util.DSN, autocommit=True) as fresh:
            with fresh.transaction():
                with fresh.cursor() as cur:
                    cur.execute(f"SET LOCAL ROLE {READER_ROLE}")
                    cur.execute("SELECT set_config('app.tenant_id', %s, "
                                "true)", (T1,))
                    cur.execute("SELECT card_id::text FROM console.queue")
                    no_claim = [r[0] for r in cur.fetchall()]
        self.assertIn(card, no_claim,
                      "with NO seat context the row vanished for everyone "
                      "— the predicate's fail direction inverted, and the "
                      "aging harm 0015 refused is back")
        # …and the surviving row is the SHIELDED shape, not a leak.
        rows = self._as_reader(
            "SELECT card_id::text, content_withheld, content_text "
            "FROM console.queue", seat="seat-grounds-night")
        mine = [r for r in rows if r[0] == card]
        self.assertTrue(mine and mine[0][1] and mine[0][2] is None)

    def test_the_scoping_demands_ELEVATION_not_just_a_recorded_scope(self):
        """The belt's witness. `implicated_refs` is only ever written on
        the elevated branch — but the VIEW must not lean on that
        application invariant, and it re-checks elevation itself. A
        default-shield card with a scope somehow recorded still shows:
        hiding ordinary cards from their handling chain would break the
        queue for exactly the people it exists to serve."""
        card = self._seed(T1, "an ordinary matter", priority="normal")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET implicated_refs = "
                        "ARRAY['seat-facilities-lead'] WHERE tenant_id = %s "
                        "AND card_id = %s", (T1, card))
        rows = [r[0] for r in self._as_reader(
            "SELECT card_id::text FROM console.queue",
            seat="seat-facilities-lead")]
        self.assertIn(card, rows,
                      "a DEFAULT card was hidden — the predicate is keyed "
                      "on the scope alone, and anything that writes "
                      "implicated_refs can now hide ordinary work")

    def test_WITHHELD_is_CARD_scoped_not_representative_scoped(self):
        """0016 promoted `received_at`, `intake_priority` and
        `report_count` to card scope and LEFT THIS BEHIND at report
        scope — the same mixed-scope defect 0016 was written to cure.

        A door built the case: a card whose representative is an ordinary
        tripwire report, carrying a SECOND report that is elevated. The
        row said `content_withheld = false` — not an omission but an
        AFFIRMATIVE FALSE CLAIM that nothing on this card is withheld,
        made to the one person deciding what to do about it.
        """
        card = self._seed(T1, "BLOCKED FIRE DOOR, smell of gas",
                          priority="tripwire_lexicon")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, verification_tier, shield_level, "
                "content_text, provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'unverified', 'elevated', %s, "
                "'{}', 'normal')",
                (T1, card, "my supervisor props that door open every night"))
        row = next(r for r in read_queue(self.conn, tenant_id=T1).rows
                   if r.card_id == card)
        self.assertEqual(row.report_count, 2)
        self.assertEqual(row.intake_priority, "tripwire_lexicon",
                         "the representative should be the urgent report — "
                         "otherwise this case is not the one the door built")
        self.assertTrue(
            row.content_withheld,
            "the card carries an elevated report and the row says nothing "
            "is withheld")
        # …and the representative's own content still shows, because IT
        # is not the shielded one. Withheld means "something on this card
        # is not being shown to you", which is what an operator needs to
        # know; it does not mean this text was censored.
        self.assertIsNotNone(row.content_text)

    def test_the_REPRESENTATIVE_is_stable_under_an_unrelated_update(self):
        """P2-1: `ORDER BY card_id, tier, received_at` is not a TOTAL
        order. With two reports tied on both, a door flipped which one
        represented the card using an UPDATE that touched only
        `occurred_at` — a column not in the ORDER BY — and watched
        `content_withheld` flip with it. The tiebreaker is `report_id`."""
        # (The ids deliberately avoid a run of exactly ten digits in the
        # SOURCE TEXT. The first version padded a shorter tail, which put
        # ten literal zeroes next to a non-hex character, and the
        # fictional-register guard read that as a bare telephone number —
        # correctly, because that is exactly the shape it hunts. The
        # guard was right and the fixture was wrong, which is the only
        # acceptable direction for that argument to resolve. The comment
        # that first explained this QUOTED the offending literal and was
        # caught in its turn, which is the guard scanning every byte,
        # including the ones apologising to it.)
        # TEN tied reports, with EXPLICIT ids inserted in DESCENDING
        # order so the rule's winner (the lowest id) is the LAST row
        # written. Two rows were not enough: with an arbitrary pick among
        # two, a mutant that drops the tiebreaker is right by luck half
        # the time, and the measured catch rate was 4/5. Detection is
        # probabilistic against an arbitrary order — the honest fix is to
        # make coincidence unlikely and to say so, not to pretend a
        # 2-row tie proves a total order.
        card = self._seed(T1, "tie 9", priority="normal")
        with self.conn.cursor() as cur:
            cur.execute("SELECT received_at FROM spine.reports WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            ts = cur.fetchone()[0]
            cur.execute("UPDATE spine.reports SET report_id = %s WHERE "
                        "tenant_id = %s AND card_id = %s",
                        (f"00000000-0000-4000-8000-00000000{9:04d}",
                         T1, card))
            for n in range(8, -1, -1):
                cur.execute(
                    "INSERT INTO spine.reports (report_id, tenant_id, "
                    "card_id, source_channel, verification_tier, "
                    "content_text, provenance, intake_priority, "
                    "received_at) VALUES (%s, %s, %s, 'member_web', "
                    "'unverified', %s, '{}', 'normal', %s)",
                    (f"00000000-0000-4000-8000-00000000{n:04d}", T1, card,
                     f"tie {n}", ts))
        # THE FIRST VERSION OF THIS WITNESS DID NOT DISCRIMINATE: it
        # re-read after an UPDATE and compared, which depends on physical
        # row order and therefore passed by luck — a mutant that dropped
        # the tiebreaker SURVIVED it. A flaky-by-luck witness is worse
        # than none. Assert the ENFORCED rule instead: with tier and
        # arrival tied, the tiebreaker names the representative, and the
        # answer is the same on every read of every heap layout.
        with self.conn.cursor() as cur:
            cur.execute("SELECT report_id FROM spine.reports WHERE "
                        "tenant_id = %s AND card_id = %s ORDER BY report_id",
                        (T1, card))
            ids = [str(r[0]) for r in cur.fetchall()]
        self.assertEqual(len(ids), 10, "the tie was not set up")
        row = next(r for r in read_queue(self.conn, tenant_id=T1).rows
                   if r.card_id == card)
        self.assertEqual(
            row.report_id, ids[0],
            "with tier and arrival tied the ORDER BY is not a total order, "
            "so which report represents the card — and with it the "
            "withholding flag — is whatever the heap happens to yield")

    # ── ONE ORDER ─────────────────────────────────────────────────────
    def test_the_CONSOLE_and_the_FLOOR_agree_on_every_card(self):
        """THE P1-5 WITNESS. A door ran both on the same cards:

            console.queue :  1. B LEP, model healthy   2. A english (FIRST)
            triage_order  :  1. A english              2. B LEP

            console.queue : ['A ordinary (first)', 'B MODEL REFUSED']
            triage_order  : ['B MODEL REFUSED', 'A ordinary (first)']

        Two rankings, one system, and the console's was the one an
        operator sees. It hoisted every LEP card unconditionally, which
        `order.py`'s own paragraph refuses by name, and had no notion of
        a model REFUSAL at all — so a refused card sorted `normal`,
        into the quiet inbox §5.1a(iii) exists to prevent.

        This asserts they agree, on a fixture built to make them
        DISAGREE under the old rule: a healthy LEP card that U1 has read
        (must NOT be hoisted), a refused ordinary card (MUST be), and a
        degraded LEP card (must be).
        """
        import json
        healthy_lep = self._seed(T1, "una puerta rota en el ala norte",
                                 priority="lep_low_confidence")
        refused = self._seed(T1, "an ordinary-looking report",
                             priority="normal")
        degraded_lep = self._seed(T1, "otra puerta rota, por favor",
                                  priority="lep_low_confidence")
        plain = self._seed(T1, "a plain english report", priority="normal")
        staged = (healthy_lep, refused, degraded_lep, plain)
        with self.conn.cursor() as cur:
            for card in staged:
                cur.execute("UPDATE spine.cards SET base = 'triage_review' "
                            "WHERE tenant_id = %s AND card_id = %s",
                            (T1, card))
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, "
                "'understand.step_completed', %s)",
                (T1, healthy_lep, json.dumps({"step": "u1"})))
            for card, cause in ((refused, "refusal"),
                                (degraded_lep, "breaker_open")):
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, "
                    "'understand.pipeline_degraded', %s)",
                    (T1, card, json.dumps(
                        {"cause": [cause],
                         "steps_degraded": [f"u{i}" for i in range(1, 5)],
                         "gated_at_u1": False,
                         "_actor": {"type": "system_job",
                                    "ref": "understand.pipeline"}})))

        floor = [c["card_id"] for c in triage_order(self.conn, tenant_id=T1)
                 if c["card_id"] in staged]
        console = [r.card_id for r in read_queue(self.conn, tenant_id=T1).rows
                   if r.card_id in staged]
        self.assertEqual(len(floor), 4, "the floor did not see the cards")
        self.assertEqual(
            console, floor,
            "the console and the §5.1a floor disagree about which card "
            "matters most, and the console is the one an operator sees")
        # …and the fixture really does discriminate: under the OLD rule
        # the healthy LEP card was hoisted to rank 1 and the refused card
        # sat at `normal`. Assert the law's outcome directly, so this
        # cannot pass by both sides being wrong in the same way.
        rank = {r.card_id: r.intake_rank
                for r in read_queue(self.conn, tenant_id=T1).rows}
        self.assertEqual(rank[refused], 1,
                         "a model REFUSAL did not rank tripwire-first — "
                         "§5.1a(iii) is unconditioned and says why")
        self.assertEqual(rank[healthy_lep], 3,
                         "a non-degraded LEP card was hoisted, which is "
                         "exactly the invention order.py refuses")
        self.assertEqual(rank[degraded_lep], 2,
                         "a degraded LEP card was not floored")

    def test_the_queue_says_WHY_a_card_was_floored(self):
        """`order.py`: "a queue that reorders itself without saying why
        is not something a person can trust at 2 AM." The console is the
        2 AM surface, so it is where that has to cash out."""
        # SEEDS ITS OWN STATE. A door found this test could not run
        # ALONE — it depended on cards floored by a test that precedes it
        # only by alphabetical accident, and failed closed with "nothing
        # is floored". A witness that needs a neighbour is a witness that
        # will one day be moved.
        import json
        card = self._seed(T1, "the model refused this one", priority="normal")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, "
                "'understand.pipeline_degraded', %s)",
                (T1, card, json.dumps(
                    {"cause": ["refusal"], "steps_degraded": ["u1"],
                     "gated_at_u1": False,
                     "_actor": {"type": "system_job",
                                "ref": "understand.pipeline"}})))
        rows = {r.card_id: r for r in read_queue(self.conn, tenant_id=T1).rows}
        self.assertTrue(rows[card].floored,
                        "a refused card is not marked floored")
        self.assertFalse(rows[self.own].floored,
                         "everything is floored — `floored` is a constant")

    def test_the_OWNER_holds_exactly_the_columns_it_needs(self):
        """P2-4. The class guard checks the READER; the definer view runs
        as the OWNER, whose reach is what the reader's shield ultimately
        rests on. L6 compares a list of TOKENS — it sees no grantee, no
        table, no column — so a GRANT that widened the owner would pass
        it. This pins the owner's base-table columns BY NAME, from the
        catalogue, so widening the definer is a reviewed act."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT table_schema || '.' || table_name, column_name "
                "FROM information_schema.column_privileges "
                "WHERE grantee = 'spine_console_owner' "
                "AND privilege_type = 'SELECT' "
                "AND table_schema = 'spine' AND table_name NOT LIKE '%%_signals'")
            got = {}
            for rel, col in cur.fetchall():
                got.setdefault(rel, set()).add(col)
        self.assertEqual(got, {
            "spine.reports": {
                "report_id", "tenant_id", "card_id", "source_channel",
                "verification_tier", "shield_level", "content_text",
                "occurred_at", "received_at", "intake_priority"},
            # `implicated_refs` joined in 0038: the owner reads it
            # inside the queue's existence-scoping predicate. It is
            # enforcement, not display — the view never projects it.
            "spine.cards": {
                "card_id", "tenant_id", "base", "resolve", "protect",
                "overlay", "stale_pending", "created_at",
                "implicated_refs"},
            # `payload` IS here and 0018 says why: the degraded/refused
            # signals are derived from it and nothing of it reaches the
            # projection's output.
            "spine.event_staging": {
                "tenant_id", "card_id", "literal", "payload"},
            # `payload` is NOT here, and that is the point: counting a
            # backlog never requires reading what a member wrote while
            # they waited.
            "spine.intake_overflow": {
                "tenant_id", "priority", "enqueued_at", "drained_at",
                "not_before"},
            # 0021. `person_ref` is NOT here and must never be: it is
            # `reporter_ref or 'anonymous'` — reporter identity by
            # another name, on the one table whose whole purpose is
            # per-person key material. Three columns are enough to know
            # THAT a shred happened without knowing WHOSE.
            "spine.dek_registry": {"tenant_id", "card_id", "shredded_at"},
            # 0028 (piece 3). `input_refs` is NOT here and must never be:
            # it can name a report the viewer may not see. `output` and
            # `prompt_hash` ARE here because the view withholds them
            # together at read time; the owner holding a column is not
            # the projection rendering it.
            "spine.ai_runs": {
                "run_id", "tenant_id", "card_id", "step", "model_id",
                "model_version", "prompt_hash", "output", "confidence",
                "latency_ms", "source_refs", "created_at"},
            # 0124, the shreddable home for a model's paraphrase. NEITHER
            # `person_ref` NOR `card_id` is here: the first is reporter
            # identity under another name (`spine.dek_registry`'s rule,
            # two entries up) and the second can name a card the viewer
            # may not see (`spine.ai_runs.input_refs`'s rule, one entry
            # up). `prose` IS here, joined on `run_id`, because the view
            # withholds it with the claim it belongs to at read time —
            # the owner holding a column is not the projection rendering
            # it, and an operator who cannot be shown a step's rationale
            # was the interim cure's stated cost.
            "spine.ai_prose": {"run_id", "tenant_id", "prose"},
        }, "the definer's reach changed — widening it is a covenant edit")
        self.assertNotIn("reporter_ref", got["spine.reports"])
        self.assertNotIn("payload", got["spine.intake_overflow"])
        self.assertNotIn("person_ref", got["spine.dek_registry"])
        self.assertNotIn("person_ref", got["spine.ai_prose"])

    def test_the_EXISTENCE_SCOPING_debt_has_a_tripwire(self):
        """P2-5. 0015 argued that an elevated card's ROW stays visible
        (content withheld) because a card nobody can see aging is a harm
        the shield was never meant to cause — and declared that
        existence-scoping for the IMPLICATED CHAIN is owed the moment
        routing can say who that is. W6-3 is explicit that even the
        existence signal is scoped for elevated material.

        A debt recorded only in prose is a debt nothing collects. This
        fails the day a production path writes a routing record, which
        is the day the console must learn who is implicated.
        """
        root = pathlib.Path(__file__).resolve().parents[3]
        writers = []
        for path in (root / "packages").rglob("*.py"):
            if "tests" in path.parts or "__pycache__" in path.parts:
                continue
            text = path.read_text()
            if ("INSERT INTO spine.routing_records" in text
                    or "UPDATE spine.routing_records" in text):
                writers.append(path.relative_to(root).as_posix())
        self.assertEqual(
            writers, [],
            "ROUTING NOW EXISTS, so the existence-scoping debt is due: "
            "`console.queue` shows every card's row to every operator, "
            "and W6-3 requires an elevated card's EXISTENCE to be scoped "
            "away from the implicated chain. 0015's header promised this "
            f"the moment routing could name that chain. Writers: {writers}")

    def test_the_FLOOR_refuses_a_mismatched_tenant_context(self):
        """P1-3, and it is a regression 0018 introduced silently.

        Before the extraction `triage_order` read `spine.cards` as the
        application role — superuser, RLS bypassed — so the PARAMETER
        alone chose the set. It now reads a definer view owned by a
        NOBYPASSRLS role, so the session GUC filters too. A door
        measured a mismatched context returning 0 cards where 3 had
        stood.

        On the §5.1a triage queue an empty result is the dangerous
        failure: it reads as a quiet morning at exactly the hour the
        floor exists for. The nineteen witnesses in `test_triage.py`
        cannot see it — they set the GUC to the tenant they pass — so
        the check lives in the function.
        """
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (self.T2,))
        try:
            # The refusal is unchanged; its TYPE and its wording moved
            # when `triage/order.py` stopped keeping a private copy of
            # the tenancy law. A door found that copy emitting "the
            # session context is None" — the message
            # `packages/spine/tenancy.py` exists to replace, because a
            # message about a tenant called None does not tell an
            # operator which SETTING to fix. What must stay true is that
            # a mismatch REFUSES rather than answering with an empty
            # queue that reads as a quiet morning.
            with self.assertRaises(ValueError) as caught:
                triage_order(self.conn, tenant_id=T1)
            self.assertIn("different campus", str(caught.exception))
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
        # …and the matching case still works, or "refuses everything"
        # would pass this.
        self.assertIsInstance(triage_order(self.conn, tenant_id=T1), list)

    # ── the queue must not lie about its own size or its content ──────
    def test_the_BACKLOG_behind_the_queue_is_VISIBLE(self):
        """P2-3. `damper.py`'s own law is "overflow VISIBLY queued, never
        dropped" — and nothing WAS dropped. But the only read path shows
        cards, and an overflowed submission is not a card until the drain
        worker runs, so under the exact flood §5.0 step 4 exists to
        absorb the operator saw a queue of N with no way to learn that M
        more waited behind it. "Visibly" only cashes out on a surface."""
        page = read_queue(self.conn, tenant_id=T1)
        self.assertEqual(page.backlog.waiting, 0,
                         "the fixture already has a backlog — this "
                         "witness cannot show the transition")
        self.assertIsNone(page.backlog.oldest_enqueued_at)
        with self.conn.cursor() as cur:
            for pri in ("normal", "normal", "tripwire_lexicon"):
                cur.execute(
                    "INSERT INTO spine.intake_overflow (tenant_id, payload, "
                    "priority) VALUES (%s, '{}', %s)", (T1, pri))
        page = read_queue(self.conn, tenant_id=T1)
        self.assertEqual(page.backlog.waiting, 3)
        self.assertEqual(page.backlog.waiting_tripwire, 1,
                         "the operator cannot tell whether a gas-leak "
                         "report is in the backlog")
        self.assertIsNotNone(page.backlog.oldest_enqueued_at)
        # …and a DRAINED row is not still waiting. ~~The first version of
        # this leg did `UPDATE … SET drained_at = now()` — a state the
        # system NEVER PRODUCES: `drain_overflow` DELETEs the row, and
        # `grep drained_at` finds no production writer at all. It was
        # asserting a property about something the production artifact
        # does not do, which is the same class as the P0 this slice
        # started with. Drainage is a DELETE, so the witness deletes.~~
        # — 2026-11-22, founder ruling 160 (#510): the runtime cannot
        # delete, so drainage is now exactly that mark. `drain_overflow`
        # sets `drained_at` and cuts the payload to its channel word
        # (`damper._FINISH_SQL`) and the row stays. The witness marks the
        # rows by hand, as the owner, with the product's own SET (each
        # payload here is `{}`, which names no channel, so it stays `{}`),
        # then removes them as the fixture, as its siblings do.
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.intake_overflow SET drained_at = now(), "
                    "payload = CASE WHEN source_channel IS NULL THEN "
                    "'{}'::jsonb ELSE jsonb_build_object('source_channel', "
                    "source_channel) END WHERE tenant_id = %s "
                    "AND drained_at IS NULL", (T1,))
            self.assertEqual(
                read_queue(self.conn, tenant_id=T1).backlog.waiting, 0)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("DELETE FROM spine.intake_overflow WHERE "
                            "tenant_id = %s", (T1,))

    def test_the_page_is_read_at_ONE_snapshot(self):
        """P2-1. `read_queue` runs TWO statements and its docstring
        claimed the backlog "existed when the queue they are looking at
        was read". Under READ COMMITTED every statement takes its own
        snapshot, and a door measured the gap: the queue saw 6 rows, a
        concurrent commit landed a card AND an overflow row, and the
        backlog statement in the same transaction returned `waiting=1`.
        A drain landing between them gives the inverse — `truncated=
        False, backlog=0` on a page already short.

        **THIS PINS THE MECHANISM, NOT THE OUTCOME, and says so.** The
        outcome needs a commit to land BETWEEN two statements of another
        transaction, which no test can schedule deterministically. What
        can be asserted is that the read runs at an isolation level where
        the two statements share a snapshot — and that is the property
        the docstring's claim actually rests on."""
        # THE FIRST VERSION OF THIS PIN MATCHED ITS OWN COMMENT. It
        # searched `read_queue`'s source for "REPEATABLE READ" — and the
        # paragraph explaining WHY the line exists contains that phrase,
        # so deleting the executable statement left the pin green
        # (measured: 0/2). A pin on prose. Parse the code instead.
        import ast
        import inspect
        from packages.spine.console import queue as qmod
        tree = ast.parse(inspect.getsource(qmod.read_queue))
        executed = [
            ast.literal_eval(node) if isinstance(node, ast.Constant) else ""
            for call in ast.walk(tree)
            if isinstance(call, ast.Call)
            and getattr(call.func, "attr", None) == "execute"
            for node in ast.walk(call)
            if isinstance(node, ast.Constant) and isinstance(node.value, str)]
        self.assertTrue(
            any("REPEATABLE READ" in stmt for stmt in executed),
            "read_queue no longer EXECUTES an isolation pin, so its two "
            "statements can describe different moments — and the page's "
            "own docstring promises they cannot")
        # …and that the level is what the server actually reports for it.
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute("SET LOCAL TRANSACTION ISOLATION LEVEL "
                            "REPEATABLE READ")
                cur.execute("SHOW transaction_isolation")
                self.assertEqual(cur.fetchone()[0], "repeatable read")

    def test_the_backlog_SAYS_which_part_the_damper_is_holding(self):
        """P2-8. A door seeded one burst-DEFERRED row (`enqueued_at`
        3h ago, `not_before` 1h ahead) beside one genuine and read
        `waiting: 2 · oldest: 3 hours ago` — an operator told of a
        three-hour backlog the drain is FORBIDDEN to touch for another
        hour, with no way to tell which part is which.

        Both facts stay true: the member really has waited three hours,
        and part of the queue is deliberately held. Reporting only the
        drainable count would be the other lie."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.intake_overflow (tenant_id, "
                        "payload, priority, enqueued_at, not_before) VALUES "
                        "(%s, '{}', 'normal', now() - interval '3 hours', "
                        "now() + interval '1 hour')", (T1,))
            cur.execute("INSERT INTO spine.intake_overflow (tenant_id, "
                        "payload, priority) VALUES (%s, '{}', 'normal')",
                        (T1,))
        try:
            b = read_queue(self.conn, tenant_id=T1).backlog
            self.assertEqual(b.waiting, 2,
                             "a held submission is still a person waiting")
            self.assertEqual(b.waiting_deferred, 1,
                             "the operator cannot tell 'the drain is "
                             "behind' from 'the damper is holding'")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("DELETE FROM spine.intake_overflow WHERE "
                            "tenant_id = %s", (T1,))


    def test_a_ZERO_limit_is_refused_rather_than_reporting_a_false_total(self):
        """A door measured `limit=0` → `total=0, truncated=False` with
        seven cards present. `total` is read off the first row, and a
        rowless page has none. Unreachable from the API today; the first
        `?limit=` handler inherits it."""
        with self.assertRaises(ValueError):
            read_queue(self.conn, tenant_id=T1, limit=0)

    def test_the_cursor_REACHES_what_truncated_only_named(self):
        """The next page starts after the last card seen, even when a
        higher-priority card arrives ahead of the cursor, preserves
        `(intake_rank, card_created_at, card_id)` ordering across page
        boundaries, and excludes foreign tenants' cards that sort after
        the cursor."""
        tenant = str(uuid.uuid4())
        other_tenant = str(uuid.uuid4())
        # Sorted random UUIDs: u1, u2, u3 share t_early (testing tied
        # card_created_at broken by card_id across page 1 -> page 2), while
        # u0 carries a strictly later card_created_at (t_late > t_early)
        # with a lower card_id (u0 < u1 < u2 < u3) so a keyset that drops
        # card_created_at silently loses u0 after page 1.
        u0, u1, u2, u3 = sorted(str(uuid.uuid4()) for _ in range(4))
        # _seed sets the session tenant. Keep this fixture's writes on its
        # own connection so the class connection keeps its tenant.
        self.conn = self.enterContext(psycopg.connect(db_util.DSN, autocommit=True))
        with self.conn.transaction(), self.conn.cursor() as cur:
            cur.execute("SELECT now()")
            t_foreign = cur.fetchone()[0]
            t_early = t_foreign - timedelta(minutes=2)
            t_late = t_foreign - timedelta(minutes=1)
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, %s, %s, true)",
                        (tenant, f"cursor-{tenant}", "Cursor Campus"))
            urgent = self._seed(tenant, "Loading dock alarm",
                                priority="tripwire_lexicon",
                                created_at=t_early)
            tied = [
                self._seed(tenant, f"Clock repair {n}", priority="normal",
                           card_id=cid, created_at=t_early)
                for n, cid in enumerate((u1, u2, u3))
            ]
            later = self._seed(tenant, "Later clock repair", priority="normal",
                               card_id=u0, created_at=t_late)

        # Seed a second fresh tenant in its own transaction (deferred hold
        # validation checks app.tenant_id at commit) with a card sorting
        # strictly AFTER every cursor in `tenant` so a cursor page that leaks
        # another tenant's rows cannot slip past.
        with self.conn.transaction(), self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, %s, %s, true)",
                        (other_tenant, f"other-cursor-{other_tenant}",
                         "Other Cursor Campus"))
            self._seed(other_tenant, "Other campus clock repair",
                       priority="normal", created_at=t_foreign)

        expected = [urgent, *tied, later]
        whole = read_queue(self.conn, tenant_id=tenant)
        self.assertEqual([r.card_id for r in whole.rows], expected)

        after = None
        for start in range(0, len(expected), 2):
            page = read_queue(self.conn, tenant_id=tenant, limit=2, after=after)
            self.assertEqual([r.card_id for r in page.rows], expected[start:start + 2])
            self.assertEqual(page.total, len(expected) - start)
            self.assertEqual(page.truncated, start + 2 < len(expected))
            after = page.rows[-1]
            if start == 0:
                self._seed(tenant, "A second alarm", priority="tripwire_lexicon")

    def test_waiting_tripwire_is_a_LOWER_bound_and_only_ever_grows(self):
        """The backlog reports the tier a submission carried at ENQUEUE,
        and `intake_report` re-checks the tripwire at admission. A door
        called that "stale by design". It is stale in ONE DIRECTION ONLY,
        and the direction is the safe one:

            if hit and intake_priority != "tripwire_lexicon":
                intake_priority = "tripwire_lexicon"

        It floors UPWARD and never downgrades, so a lexicon that grew
        since enqueue can only turn a `normal` row into a tripwire one.
        "1 waiting" means AT LEAST 1. This witnesses the direction,
        because the console's claim rests on it."""
        from packages.spine.intake.intake import intake_report
        out = intake_report(
            self.conn, tenant_id=T1, source_channel="member_web",
            reporter_ref="w@example.edu", verification_tier="unverified",
            content_text="there is a smell of gas near the loading dock",
            occurred_at=None, provenance={"source": "member_web",
                                          "chain": "direct", "time": "t"},
            intake_priority="normal")
        with self.conn.cursor() as cur:
            cur.execute("SELECT intake_priority FROM spine.reports WHERE "
                        "tenant_id = %s AND report_id = %s",
                        (T1, out["report_id"]))
            landed = cur.fetchone()[0]
        self.assertEqual(
            landed, "tripwire_lexicon",
            "intake did NOT floor a tripwire-tripping report upward — the "
            "backlog's `waiting_tripwire` is documented as a lower bound "
            "on exactly this behaviour")

    def test_the_queue_SAYS_when_it_truncated(self):
        """A door capped the fixture at 200 and watched a NEW report fall
        off the operator's page with no signal — no count, no cursor, no
        "more". Under the flood §5.0 step 4 exists to absorb, which is
        exactly when the queue matters, the console told a shorter truth
        than it had and looked complete doing it."""
        page = read_queue(self.conn, tenant_id=T1, limit=2)
        self.assertEqual(len(page.rows), 2)
        self.assertGreater(page.total, 2,
                           "the fixture has too few cards for this to "
                           "discriminate")
        self.assertTrue(page.truncated)
        full = read_queue(self.conn, tenant_id=T1)
        self.assertFalse(full.truncated)
        self.assertEqual(full.total, len(full.rows))

    def test_TERMINAL_cards_are_not_in_the_operators_work_queue(self):
        """A door seeded 150 `closed_not_campus` and 55 `merged` cards
        and they filled all 200 rows. A work queue is not a history —
        and `merged` is the damper's own designed output, so this stops
        being latent the moment anything transitions a card."""
        # ALL FOUR, because only `closed_not_campus` was exercised and a
        # mutant that dropped just `merged` from the list survived 0/2 —
        # `merged` being the one this file's own comment calls "the
        # damper's designed output".
        for state in ("resolved", "closed_unverified", "closed_not_campus",
                      "merged"):
            with self.subTest(state=state):
                gone = self._seed(T1, f"this one went {state}",
                                  priority="normal")
                before = {r.card_id for r in read_queue(self.conn,
                                                        tenant_id=T1).rows}
                self.assertIn(gone, before, "the card is not in the queue "
                                            "to begin with — nothing to "
                                            "witness")
                with self.conn.cursor() as cur:
                    if state in ("resolved", "closed_unverified"):
                        # I3/I4: the schema refuses these states unless the
                        # tracks agree, so the fixture must be lawful.
                        cur.execute(
                            "UPDATE spine.cards SET base = %s, resolve = %s, "
                            "protect = %s WHERE tenant_id = %s AND "
                            "card_id = %s",
                            (state,
                             "verified_resolved" if state == "resolved"
                             else "closed_unverified",
                             "protect_complete" if state == "resolved"
                             else "none", T1, gone))
                    else:
                        cur.execute("UPDATE spine.cards SET base = %s WHERE "
                                    "tenant_id = %s AND card_id = %s",
                                    (state, T1, gone))
                after = read_queue(self.conn, tenant_id=T1)
                self.assertNotIn(gone, {r.card_id for r in after.rows})
                self.assertEqual(
                    after.total, len(before) - 1,
                    "the total still counts the terminal card, so the "
                    "operator is told the queue is longer than the work "
                    "in it")

    def test_a_SHREDDED_card_is_not_an_EMPTY_one(self):
        """THE REAL SHRED, on a MULTI-REPORTER card — because the first
        version of this witness used a hand-written `UPDATE … SET
        content_text = ''` on a single-reporter card, which is the one
        shape where a report-scoped flag and a card-scoped one agree.

        A door ran the production `shred_envelope` instead. Its scrub is
        scoped BY REPORTER, so a genuine shred empties ONE report of
        several — and the console, reading the REPRESENTATIVE's column,
        answered `content_shredded: False`. That is `d6f3acf`'s own P1-6
        re-created two commits after it was cured, on the same view,
        beside the expression that cures it.

        The flag now reads `dek_registry.shredded_at` — the record a
        shred leaves, and only a shred leaves."""
        from packages.spine.store.envelope import ensure_envelope, shred_envelope
        card = self._seed(T1, "I would like this removed please",
                          priority="normal", reporter="k.diallo@example.edu")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, reporter_ref, verification_tier, "
                "content_text, provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'm.reyes@example.edu', "
                "'unverified', %s, '{}', 'normal')",
                (T1, card, "I saw the supervisor push him"))
        dek_id, _salt = ensure_envelope(
            self.conn, tenant_id=T1, person_ref="k.diallo@example.edu",
            data_class="report_content", card_id=card)
        shred_envelope(self.conn, tenant_id=T1, dek_id=dek_id)
        row = next(r for r in read_queue(self.conn, tenant_id=T1).rows
                   if r.card_id == card)
        self.assertEqual(row.report_count, 2,
                         "the multi-reporter case is not set up — a "
                         "single-reporter card cannot tell a card-scoped "
                         "flag from a report-scoped one")
        self.assertTrue(
            row.content_shredded,
            "a member exercised a right and the console denies it happened")
        # …an ordinary card is NOT marked shredded, or the flag is a
        # constant and the assertion above proves nothing.
        other = next(r for r in read_queue(self.conn, tenant_id=T1).rows
                     if r.card_id == self.own)
        self.assertFalse(other.content_shredded)

    def test_an_EMPTY_report_nobody_shredded_is_not_called_shredded(self):
        """The inference's other direction. 0019 claimed an empty
        `content_text` was "unreachable by any live write path" because
        the API sets `min_length=1`. That guarantee lives in ONE caller:
        there is no CHECK on the column, and a door drove an empty
        report through `intake_report` — which is typed `str | None` and
        already branches on falsy content — and watched the console
        report that a member had erased their words. The first
        media-only report would have done the same."""
        card = self._seed(T1, "not empty yet", priority="normal")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET content_text = '' "
                        "WHERE tenant_id = %s AND card_id = %s", (T1, card))
        row = next(r for r in read_queue(self.conn, tenant_id=T1).rows
                   if r.card_id == card)
        self.assertEqual(row.content_text, "")
        self.assertFalse(
            row.content_shredded,
            "an empty report NOBODY shredded is being reported as a "
            "member exercising a right")

    def test_the_queue_sorts_by_the_LAWS_secondary_key(self):
        """M19, which survived 0/2. `1b0dce6` claimed the console "sorts
        by the LAW'S secondary key now … rather than by something that
        merely agrees with it most of the time" — and reverting it to
        `received_at` kept all 284 green, because in every existing
        fixture the two agree. A claim whose only evidence is that
        nothing contradicts it is not evidence.

        Here they DISAGREE: card A is born first but its report arrives
        later; card B is born second and its report arrives earlier."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, created_at) "
                        "VALUES (%s, now() - interval '2 hours') "
                        "RETURNING card_id", (T1,))
            a = str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.cards (tenant_id, created_at) "
                        "VALUES (%s, now() - interval '1 hour') "
                        "RETURNING card_id", (T1,))
            b = str(cur.fetchone()[0])
            for card, recv in ((a, "now() - interval '10 minutes'"),
                               (b, "now() - interval '90 minutes'")):
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, verification_tier, content_text, "
                    "provenance, intake_priority, received_at) VALUES "
                    f"(%s, %s, 'member_web', 'unverified', 'k', '{{}}', "
                    f"'normal', {recv})", (T1, card))
        order = [r.card_id for r in read_queue(self.conn, tenant_id=T1).rows
                 if r.card_id in (a, b)]
        self.assertEqual(
            order, [a, b],
            "the queue sorted by report arrival, not by when the CARD "
            "started waiting — which is the key `order.py` sorts by, and "
            "the two only agree when nothing has been merged or backdated")

    def test_an_ELEVATED_and_SHREDDED_card_says_BOTH(self):
        """P2-9. Before 0021 this read as `withheld: True · shredded:
        False` — the console telling the operator content is being
        PROTECTED when it had been DESTROYED. Presumed is not confirmed,
        on the one card class the shield exists for."""
        from packages.spine.store.envelope import ensure_envelope, shred_envelope
        card = self._seed(T1, "my supervisor has been skipping inspections",
                          priority="normal", shield="elevated",
                          reporter="n.custodian@example.edu")
        dek_id, _ = ensure_envelope(
            self.conn, tenant_id=T1, person_ref="n.custodian@example.edu",
            data_class="report_content", card_id=card)
        shred_envelope(self.conn, tenant_id=T1, dek_id=dek_id)
        row = next(r for r in read_queue(self.conn, tenant_id=T1).rows
                   if r.card_id == card)
        self.assertTrue(row.content_withheld)
        self.assertTrue(row.content_shredded,
                        "the console says the content is withheld when it "
                        "has been destroyed — an operator waiting for "
                        "clearance will wait forever")

    def test_a_card_with_NO_REPORTS_is_a_phantom_in_NEITHER(self):
        """P2-6. The floor read `spine.cards`; the console INNER JOINs
        `spine.reports`. A door measured `floor len: 4 · console len: 3`
        — `triage_order` handing an operator a card the one surface they
        work from cannot display, and with a surviving mutant it would
        have ranked TRIPWIRE-FIRST. A card with no reports carries no
        member's words: there is nothing to triage."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triage_review') RETURNING card_id", (T1,))
            phantom = str(cur.fetchone()[0])
        floor = {c["card_id"] for c in triage_order(self.conn, tenant_id=T1)}
        console = {r.card_id for r in read_queue(self.conn, tenant_id=T1).rows}
        self.assertNotIn(phantom, console)
        self.assertNotIn(phantom, floor,
                         "the floor ranks a card the console cannot show")
        # …and both still see the real ones, or "excludes everything"
        # would pass this.
        self.assertIn(self.own, console)

    # ── piece 3 · the evidence, and X-2's READ-TIME shield ────────────
    def _seal_run(self, tenant, card, *, source_refs, step="u1"):
        """One `ai_runs` row with a chosen ancestry. A FIXTURE — the
        artifact under test is the VIEW, and the refs are built by the
        production `report_ref`, never typed here."""
        import json
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant,))
            cur.execute(
                "INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
                "model_id, model_version, prompt_hash, input_refs, output, "
                "source_refs, confidence) VALUES (%s, %s, %s, "
                "'claude-haiku-4-5', '20251001', %s, %s, %s, %s, 0.8) "
                "RETURNING run_id",
                (tenant, card, step, b"\x01" * 32, json.dumps(source_refs),
                 json.dumps({"rationale": "because", "confidence": 0.8}),
                 json.dumps(source_refs)))
            return str(cur.fetchone()[0])

    def _report_of(self, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT report_id FROM spine.reports WHERE "
                        "card_id = %s", (card,))
            return str(cur.fetchone()[0])

    def _evidence(self, tenant, card):
        """Read the evidence THROUGH THE PRODUCTION VIEW, under the
        reduced role — never a hand-written join. A test that
        reimplements the resolution is the copy §IX.10 forbids, and that
        exact shape has failed twice in this goal."""
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute(f"SET LOCAL ROLE {READER_ROLE}")
                cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                            (tenant,))
                cur.execute(
                    "SELECT step, evidence_withheld, claim, prompt_hash "
                    "FROM console.card_evidence WHERE card_id = %s "
                    "ORDER BY step", (card,))
                return cur.fetchall()

    def test_X2_the_shield_resolves_at_READ_TIME_from_the_ancestors_CURRENT_level(self):
        """**THE PIECE'S CENTRE OF GRAVITY.** ARCHITECTURE, verbatim: the
        shield "RESOLVES AT READ TIME from every ancestor's CURRENT
        level (cures X-2 — the foreign lineage's temporal-aliasing P0:
        stamp-at-copy-time let pre-route copies escape route-time
        retro-elevation)", and "an AC-16 leg forces a pre-route
        `ai_runs` copy to go invisible after route-time elevation".

        So: seal a run while the report is `default`, read it (visible),
        elevate the report, read again (**withheld — with the run row
        untouched**). If the row had to be rewritten this would be
        stamp-at-copy-time wearing a different hat, and `ai_runs` is
        immutable-at-rest anyway (0007's R4 trigger).

        **THE ROW STAYS, COUNTED.** A vanished row reads as "no
        evidence" where the truth is "evidence you may not see" — the
        same presumed-as-confirmed lie this whole slice refuses.

        **AND `prompt_hash` GOES WITH THE CLAIM.** It is a digest over a
        prompt containing the withheld content, and `runs.prompt_hash`'s
        own docstring says what that means: "an adversary with read
        access and a candidate report can confirm it here." AC-16's
        negative test is that content side channels are sealed.
        """
        from packages.spine.understand.runs import report_ref
        card = self._seed(T1, "the lift is stuck between floors",
                          priority="normal")
        report = self._report_of(card)
        self._seal_run(T1, card, source_refs=[report_ref(report)])

        before = self._evidence(T1, card)
        self.assertEqual(len(before), 1, "the run is not visible at all, so "
                                         "the elevation half proves nothing")
        step, withheld, claim, phash = before[0]
        self.assertFalse(withheld)
        self.assertIsNotNone(claim, "a run whose only ancestor is `default` "
                                    "is being withheld from the operator")
        self.assertIsNotNone(phash)

        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET shield_level = 'elevated' "
                        "WHERE report_id = %s", (report,))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        after = self._evidence(T1, card)
        self.assertEqual(
            len(after), 1,
            "the row VANISHED on elevation — an operator is now told this "
            "card has no evidence, when the truth is evidence they may not "
            "see; absent is never shown as none")
        step2, withheld2, claim2, phash2 = after[0]
        self.assertTrue(
            withheld2,
            "the report is ELEVATED and its derived run still renders — "
            "stamp-at-copy-time is exactly the X-2 defect")
        self.assertIsNone(claim2, "the model's paraphrase of elevated "
                                  "content is still readable")
        self.assertIsNone(
            phash2,
            "`prompt_hash` survives the withholding — a digest over the "
            "withheld content is a confirmation oracle, which is what "
            "AC-16 means by a sealed content side channel")

    def test_a_SHREDDED_card_withholds_its_evidence_and_its_DIGEST(self):
        """**THE SEVENTH RE-CREATION, and the gravest.** `0028` withheld
        on one condition — an ancestor is `elevated`. **A SHREDDED
        ancestor is not elevated**, so a door measured `console.queue`
        correctly reporting `content_shredded=true` while
        `console.card_evidence` handed out the claim AND `prompt_hash`.

        A member exercises erasure; the shred reports success; and this
        surface serves the model's paraphrase of her words plus **an
        unsalted sha256 over the prompt that contained them verbatim**.
        `runs.prompt_hash`'s own docstring is the indictment: "an
        adversary with read access and a candidate report can confirm it
        here." `ai_runs` is immutable-at-rest, so that digest **can never
        be scrubbed** — which makes withholding the weaker remedy, and
        the only one available.

        This is the class `0021` cured on `console.queue`. `0028` made
        the residue readable and did not carry the shred signal across.
        """
        from packages.spine.understand.runs import report_ref
        card = self._seed(T1, "words a member later asked us to erase",
                          priority="normal",
                          reporter="m.erasure@example.edu")
        report = self._report_of(card)
        self._seal_run(T1, card, source_refs=[report_ref(report)])
        self.assertFalse(self._evidence(T1, card)[0][1],
                         "the fixture is withheld BEFORE the shred, so "
                         "the shred proves nothing")

        # THE REAL SHRED, through the production function — not my
        # reconstruction of its SQL. A fixture that reimplements the
        # step under test is the copy §IX.10 forbids.
        from packages.spine.store.envelope import shred_envelope
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.dek_registry (tenant_id, person_ref, "
                "data_class, card_id, wrapped_dek, salt_commitment) VALUES "
                "(%s, 'm.erasure@example.edu', 'report_content', %s, "
                "'\\x01', '\\x02') RETURNING dek_id", (T1, card))
            dek = str(cur.fetchone()[0])
        shred_envelope(self.conn, tenant_id=T1, dek_id=dek)

        rows = self._evidence(T1, card)
        self.assertEqual(len(rows), 1, "the row vanished instead of being "
                                       "withheld — absent is not none")
        _step, withheld, claim, phash = rows[0]
        self.assertTrue(
            withheld,
            "the member's words were CRYPTO-SHREDDED and this surface "
            "still renders the model's paraphrase of them")
        self.assertIsNone(claim)
        self.assertIsNone(
            phash,
            "an UNSALTED DIGEST of the shredded prompt is still readable, "
            "in a table that forbids repair — the erasure is undone by a "
            "confirmation oracle nobody can delete")

    def test_a_shredded_ancestor_on_ANOTHER_CARD_still_withholds(self):
        """**THE EIGHTH RE-CREATION, inside the cure for the seventh.**

        `0029` taught the shield about shredding and asked the wrong
        card: its arm tested `d.card_id = a.card_id` — the RUN's card —
        while every other arm walks `source_refs` to the ancestor
        REPORTS. A door measured a run on card A whose ancestry is a
        report living on card B, with B shredded: `withheld=false`,
        the paraphrase and the digest both served, HTTP 200 from the
        endpoint.

        **The previous witness could not see it**: it used
        `self._report_of(card)`, so the run's card and its ancestor's
        card were always the same one. A fixture that cannot separate two
        questions cannot tell you which one you answered.
        """
        from packages.spine.understand.runs import report_ref
        from packages.spine.store.envelope import shred_envelope

        # Card B holds the words. Card A holds the RUN that derived from
        # them — a shape a merge produces, and one nothing forbids.
        card_b = self._seed(T1, "words a member later asked us to erase",
                            priority="normal",
                            reporter="m.crosscard@example.edu")
        report_b = self._report_of(card_b)
        card_a = self._seed(T1, "a different card entirely",
                            priority="normal")
        self._seal_run(T1, card_a, source_refs=[report_ref(report_b)])
        self.assertFalse(self._evidence(T1, card_a)[0][1],
                         "the fixture is withheld BEFORE the shred, so "
                         "the shred proves nothing")

        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.dek_registry (tenant_id, person_ref, "
                "data_class, card_id, wrapped_dek, salt_commitment) VALUES "
                "(%s, 'm.crosscard@example.edu', 'report_content', %s, "
                "'\\x01', '\\x02') RETURNING dek_id", (T1, card_b))
            dek = str(cur.fetchone()[0])
        shred_envelope(self.conn, tenant_id=T1, dek_id=dek)

        rows = self._evidence(T1, card_a)
        self.assertEqual(len(rows), 1, "the row vanished instead of being "
                                       "withheld")
        _step, withheld, claim, phash = rows[0]
        self.assertTrue(
            withheld,
            "the ANCESTOR's card was crypto-shredded and this run — on a "
            "different card — still renders the model's paraphrase of "
            "the erased words")
        self.assertIsNone(claim)
        self.assertIsNone(phash, "an unsalted digest of the shredded "
                                 "prompt is still readable across cards")

    def test_a_MERGE_that_REPOINTS_a_report_LAUNDERS_the_shred_TRIPWIRE(self):
        """**THIS ASSERTS A DEFECT ON PURPOSE. It is a TRIPWIRE, and it
        must go RED the day the merge slice lands.**

        `0030`'s shred arm joins the DEK envelope on the ancestor
        report's **current** `card_id`. A door measured what a merge
        re-point does to that: with card B shredded and a run on card A
        citing B's report, the shield withholds correctly — then
        `UPDATE spine.reports SET card_id = A` (exactly what re-pointing
        a report into a merged card means) moves the report off B while
        the DEK row stays on B, the join misses, and **the model's
        paraphrase of the erased words is served again.**

        `0030`'s own header says "any merge that re-points reports walks
        into it". **That sentence under-discloses and I wrote it**: a
        reader takes "walks into it" as "is covered by it", and the
        measured truth is that the cure FAILS for a re-pointed report.
        The migration has applied and is never edited (§ the forward-only
        law), so the correction lives here, in the record, and in the
        docket — where it can actually be read by whoever builds merge.

        **WHY THIS IS A TRIPWIRE AND NOT A CURE.** Two fixes exist and
        choosing between them is the merge slice's decision, not mine:
        either the merge re-points `dek_registry.card_id` with the
        report, or the shield re-keys off `report_id`. There is a real
        argument for the second — the ciphertext does not move when the
        pointer does, so the DEK that protects these bytes stays where it
        was — but **inventing merge semantics from a test file is exactly
        the thing this campaign forbids.** So: assert the current
        behaviour, name both options, and fail loudly the moment merge
        makes it reachable.

        **REACHABILITY, honestly:** doubly latent today. `contracts.py`
        records "Merge is operator-ratified in v1 … nothing here merges";
        **no PRODUCTION `UPDATE spine.reports SET card_id` exists** —
        the word matters, because a door pointed out that the only such
        statement in the tree is the one thirty lines below, so the
        sentence as written was falsified by its own test; and there is
        a production caller of `run_pipeline` since the worker beat (the deployed worker calls it every beat (worker.py organ 1 → walk.understand_and_route → run_pipeline)). This costs nothing
        now and prevents a silent covenant breach later.

        **IT OWNS ITS TENANT, and the obvious cleanup DOES NOT WORK.**
        The class connection is `autocommit=True`, so this commits a
        report-less `card_b` (the exact "phantom card" shape a sibling
        test is about), a double-reported `card_a` and a shredded DEK
        into a database every alphabetically-later test in the class
        reads — green today, a trap for the next sibling that asserts a
        queue-wide count. A door proposed DELETEs in a `finally`; **I
        measured that and the store refuses it**: `INSERT-only at rest
        (the immutable-at-rest class: corrections and changes are new
        rows — releases, events, seals — never edits)`. The covenant that
        makes this system trustworthy is the same one that forbids the
        tidy-up — the right trade, and worth knowing before proposing it
        again.
        So this borrows the pattern the banner pin already uses: **a
        tenant of its own, created here and used nowhere else.** The
        debris still exists and is now invisible to every sibling,
        because every sibling query is tenant-scoped.
        """
        from packages.spine.understand.runs import report_ref
        from packages.spine.store.envelope import shred_envelope

        tenant = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, %s, %s, true)",
                        (tenant, "repoint-campus", "Repoint Campus"))

        card_b = self._seed(tenant, "words erased, then the report moved",
                            priority="normal",
                            reporter="m.repoint@example.edu")
        report_b = self._report_of(card_b)
        card_a = self._seed(tenant, "the card the report is merged INTO",
                            priority="normal")
        self._seal_run(tenant, card_a, source_refs=[report_ref(report_b)])

        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.dek_registry (tenant_id, person_ref, "
                "data_class, card_id, wrapped_dek, salt_commitment) VALUES "
                "(%s, 'm.repoint@example.edu', 'report_content', %s, "
                "'\\x01', '\\x02') RETURNING dek_id", (tenant, card_b))
            dek = str(cur.fetchone()[0])
        shred_envelope(self.conn, tenant_id=tenant, dek_id=dek)
        self.assertTrue(
            self._evidence(tenant, card_a)[0][1],
            "the shield must withhold BEFORE the re-point, or this "
            "tripwire is measuring nothing")

        # THE MERGE RE-POINT. The DEK row stays on card B; only the
        # report's pointer moves.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.reports SET card_id = %s WHERE "
                        "tenant_id = %s AND report_id = %s",
                        (card_a, tenant, report_b))

        _step, withheld, claim, phash = self._evidence(tenant, card_a)[0]
        self.assertFalse(
            withheld,
            "THE TRIPWIRE HAS FIRED, AND THAT IS GOOD NEWS: a re-pointed "
            "report no longer launders the shred. Delete this test, cure "
            "the class for real (re-point the DEK with the report, or "
            "re-key the shield off report_id), and put a WITNESS here "
            "that asserts the shred survives a merge.")
        self.assertIsNotNone(
            claim,
            "the tripwire's own premise changed: the row is not withheld "
            "and yet the claim is gone. Re-derive before trusting either "
            "half of this test")

    def test_a_NON_ARRAY_source_refs_withholds_instead_of_KILLING_the_view(self):
        """The fourth fail-closed shape, and it was fatal. `source_refs`
        is `NOT NULL DEFAULT '[]'` with no `CHECK (jsonb_typeof =
        'array')`, so a non-array is insertable — and
        `jsonb_array_length` RAISES on it. Because `ai_runs` is
        insert-only (0007 R4), the row cannot be removed: **one bad row
        denied the whole tenant this projection, permanently.**

        The migration's own doctrine is that an unestablishable lineage
        WITHHOLDS. It must not explode."""
        card = self._seed(T1, "a card whose refs are an object",
                          priority="normal")
        other = self._seed(T1, "an ordinary neighbour", priority="normal")
        from packages.spine.understand.runs import report_ref
        self._seal_run(T1, other,
                       source_refs=[report_ref(self._report_of(other))])
        import json
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
                "model_id, model_version, prompt_hash, input_refs, output, "
                "source_refs) VALUES (%s, %s, 'u1', 'm', 'v', %s, '[]', "
                "%s, %s)",
                (T1, card, b"\x01" * 32,
                 json.dumps({"rationale": "r"}),
                 json.dumps({"report": "not-an-array"})))

        rows = self._evidence(T1, card)          # must not raise
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0][1], "a non-array ancestry rendered")
        # …and the neighbour is still readable: the bad row must not
        # take the tenant's whole projection down with it.
        self.assertTrue(self._evidence(T1, other),
                        "one malformed row killed the projection for "
                        "every other card in the tenant")

    def test_the_tenant_BELT_holds_even_when_RLS_DOES_NOT(self):
        """**A BELT TESTED ONLY WHILE RLS WORKS IS NOT TESTED AT ALL.**
        `0017`'s header promises "if some future hand grants the owner
        BYPASSRLS … the predicate still holds." A door measured that it
        did not: `card_evidence` was the only console view that FLATTENS
        (no `DISTINCT ON`, no window, no aggregate), so a caller's cheap
        leaky qual joined the belt in one cost-ordered filter list and
        printed another tenant's row. Its `D2-tenant-BELT-removed`
        mutant SURVIVED 2/2 — nothing witnessed the belt, because RLS
        was quietly doing the work.

        The cure is `security_barrier = true` — the mechanism PostgreSQL
        provides for exactly this, rather than another accident of
        shape. This witness reproduces the door's attack: RLS disabled
        for the owner, a deliberately cheap leaky function, and the
        question is whether a foreign row is ever passed to it."""
        from packages.spine.understand.runs import report_ref
        foreign_card = self._seed(self.T2, "another campus entirely",
                                  priority="normal")
        self._seal_run(self.T2, foreign_card,
                       source_refs=[report_ref(self._report_of(foreign_card))])
        # AND ONE OF OUR OWN, so the leaky qual has something lawful to
        # run on even when this test runs alone. The first version relied
        # on sibling tests having seeded T1 — a witness that needs a
        # NEIGHBOUR will one day be moved, and this one was already
        # unable to reach its condition in isolation.
        own = self._seed(T1, "our own campus, for the qual to chew on",
                         priority="normal")
        self._seal_run(T1, own,
                       source_refs=[report_ref(self._report_of(own))])
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("ALTER ROLE spine_console_owner BYPASSRLS")
        try:
            # **A FRESH CONNECTION, and the first version of this witness
            # did not use one — so it SURVIVED both the belt's deletion
            # and the barrier's, 0/2 each.** psycopg auto-prepares, so a
            # warm connection never sees an `ALTER ROLE`: the attack
            # could not reach its own condition, and a test that cannot
            # reach its condition reports the opposite of what it means.
            # This repo learned that in piece 1 and I wrote it down; the
            # lesson had to arrive twice.
            attacker = psycopg.connect(db_util.DSN, autocommit=True)
            notices = []

            def _note(diag):
                notices.append(diag.message_primary)

            attacker.add_notice_handler(_note)
            try:
                with attacker.cursor() as cur:
                    cur.execute(
                        "CREATE FUNCTION pg_temp.leak(t text) RETURNS boolean "
                        "LANGUAGE plpgsql COST 0.0000001 AS "
                        "$$ BEGIN RAISE NOTICE 'LEAKED:%', t; RETURN true; "
                        "END $$")
                with attacker.transaction():
                    with attacker.cursor() as cur:
                        cur.execute(f"SET LOCAL ROLE {READER_ROLE}")
                        cur.execute("SELECT set_config('app.tenant_id', %s, "
                                    "true)", (T1,))
                        cur.execute("SELECT card_id FROM console.card_evidence "
                                    "WHERE pg_temp.leak(card_id::text)")
                        cur.fetchall()
            finally:
                attacker.close()
        finally:
            with self.conn.cursor() as cur:
                cur.execute("ALTER ROLE spine_console_owner NOBYPASSRLS")
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))

        self.assertTrue(notices, "the leaky qual never ran at all, so this "
                                 "witness cannot see a leak either way")
        self.assertNotIn(
            f"LEAKED:{foreign_card}", notices,
            "a FOREIGN tenant's row reached a caller-supplied function "
            "below the tenant belt — the belt is the layer that must "
            "survive when RLS does not, and here it did not")

    def test_the_shield_walks_EVERY_ancestor_not_just_the_first(self):
        """"the shield RESOLVES AT READ TIME from **every** ancestor's
        CURRENT level" — so one elevated ancestor among several withholds
        the row. A resolution that stopped at the first ref would pass
        the leg above and leak here."""
        from packages.spine.understand.runs import report_ref
        card = self._seed(T1, "two reports about the same stairwell",
                          priority="normal")
        first = self._report_of(card)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, verification_tier, shield_level, "
                "content_text, provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'unverified', 'elevated', %s, "
                "'{}', 'normal') RETURNING report_id",
                (T1, card, "the same stairwell, told by someone at risk"))
            second = str(cur.fetchone()[0])
        # FIRST ref is the safe one, so a first-ref-only resolution reads
        # `default` and renders.
        self._seal_run(T1, card,
                       source_refs=[report_ref(first), report_ref(second)])
        rows = self._evidence(T1, card)
        self.assertEqual(len(rows), 1)
        self.assertTrue(
            rows[0][1],
            "an ancestor is ELEVATED and the row still renders — the walk "
            "stopped at the first ref, which is 'highest shield of inputs' "
            "wearing the read-time cure's clothes")
        self.assertIsNone(rows[0][2])

    def test_an_ANCESTRY_THAT_CANNOT_BE_RESOLVED_fails_CLOSED(self):
        """**Failing open here is a shield bypass by malformed input.**
        Three shapes, each reachable without touching a report:

        - a ref that does not parse — seal `source_refs:
          ["reportX:whatever"]` and, under a fail-open resolution, the
          evidence renders to a non-cleared viewer;
        - a ref that parses but names nothing;
        - **an EMPTY ancestry**, which the column makes reachable by
          plain omission (`NOT NULL DEFAULT '[]'`). A row whose lineage
          cannot be established is not a row known to be safe, and
          calling it "not elevated" is presuming.
        """
        import uuid as _uuid
        cases = {
            "unparseable": ["reportX:whatever"],
            "not-a-uuid": ["report:1"],
            "resolves-to-nothing": [f"report:{_uuid.uuid4()}"],
            "empty-ancestry": [],
        }
        for name, refs in cases.items():
            with self.subTest(ancestry=name):
                card = self._seed(T1, f"a card with {name} ancestry",
                                  priority="normal")
                self._seal_run(T1, card, source_refs=refs)
                rows = self._evidence(T1, card)
                self.assertEqual(len(rows), 1, "the row vanished instead of "
                                               "being withheld")
                self.assertTrue(
                    rows[0][1],
                    f"ancestry {name!r} could not be resolved and the "
                    "evidence rendered anyway — the shield is bypassable "
                    "by writing a ref nobody can follow")
                self.assertIsNone(rows[0][2])
                self.assertIsNone(rows[0][3])

    def test_the_CLEARED_VIEWER_branch_is_OWED_and_this_is_its_tripwire(self):
        """ARCHITECTURE withholds evidence "from **non-cleared**
        viewers", which presumes a cleared role to render TO. **None
        exists.** `spine_console_reader` is the only reader and the read
        path is unauthenticated (Q-13), so `0028` withholds from
        everyone — the safe direction, and what `console.queue` already
        does with `content_text`.

        A debt in prose is a debt nothing collects, so this FAILS the
        day a third console role appears: that is the day the
        unconditional withholding stops being honest and the cleared
        branch has to be built or the law re-read."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT rolname FROM pg_roles WHERE rolname LIKE "
                        "'spine_console%' ORDER BY 1")
            roles = [r[0] for r in cur.fetchall()]
        self.assertEqual(
            roles, ["spine_console_owner", "spine_console_reader"],
            "a new console role exists. If it is shield-CLEARED, "
            "`console.card_evidence` withholds from it too — which is now "
            "wrong, not merely conservative. Build the cleared branch or "
            "say why the role is not cleared (Q-13).")

    def test_the_banner_fires_on_RAW_DEGRADED_ALONE_not_on_every_non_understood(self):
        """**THE NARROWING IS CORRECT AND NOTHING HELD IT.** §5.8's row is
        "Model API slow/down → U-steps time out", so the banner means the
        model was ASKED and could not answer. A model that DECLINED is
        working correctly; a model never asked is not degraded. A door
        reverted the predicate to `assist_state <> 'understood'` and the
        mutant **SURVIVED 0/2** — and because every card in production
        today is `not_run`, that revert would paint a PERMANENT "AI
        assist degraded" across the operator console. A safety banner
        that is always on is a safety banner nobody reads.

        **THIS TEST OWNS ITS TENANT.** The banner is a QUEUE-WIDE signal,
        and this class shares T1/T2 across forty-odd tests that seed
        degraded cards on purpose. An earlier attempt of mine asserted a
        banner on a shared tenant and was really asserting the run order;
        it was removed. A third tenant, created here and used nowhere
        else, is what makes the assertion mean what it says.

        Two-sided on purpose: the banner must be neither always-off nor
        always-on, so this pins silence on `not_run` + `declined` AND
        the fire on `raw_degraded` in the same tenant, one after the
        other."""
        import json

        from packages.spine.console.queue import ASSIST_DEGRADED_BANNER
        t3 = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, %s, %s, true)",
                        (t3, "banner-campus", "Banner Campus"))

        untouched = self._seed(t3, "nobody has looked at this",
                               priority="normal")
        declined = self._seed(t3, "the model handed this back",
                              priority="normal")
        actor = {"_actor": {"type": "system_job", "ref": "understand.pipeline"}}
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, "
                "'understand.pipeline_completed', %s)",
                (t3, declined, json.dumps({"needs_operator": True, **actor})))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        page = read_queue(self.conn, tenant_id=t3)
        states = {r.card_id: r.assist_state for r in page.rows}
        # THE CONDITION MUST BE REACHABLE. If the fixture did not actually
        # produce both states, a silent banner proves nothing at all.
        self.assertEqual(states.get(untouched), "not_run")
        self.assertEqual(states.get(declined), "declined",
                         "the fixture did not produce a DECLINED card, so "
                         "the non-degraded half of this pin is untested")
        self.assertIsNone(
            page.assist_banner,
            "§5.8's degraded banner is flying over a queue where the model "
            "was never asked and where it answered and declined — neither "
            "is 'Model API slow/down', and on today's data (every card "
            "`not_run`) this banner would never switch off")

        # …AND IT IS NOT SIMPLY ALWAYS-OFF.
        degraded = self._seed(t3, "the model could not answer",
                              priority="normal")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, "
                "'understand.pipeline_degraded', %s)",
                (t3, degraded, json.dumps(
                    {"cause": ["hard_timeout"], "steps_degraded": ["u1"],
                     "gated_at_u1": False, **actor})))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self.assertEqual(
            read_queue(self.conn, tenant_id=t3).assist_banner,
            ASSIST_DEGRADED_BANNER,
            "one raw card is waiting and the page says nothing")

    def test_the_views_COMMENT_names_every_state_it_can_RETURN(self):
        """**PROSE ABOUT A COLUMN DRIFTS FROM THE COLUMN SILENTLY.**
        `0026` added a fourth `assist_state` and re-issued the view with
        `CREATE OR REPLACE VIEW` — which **PRESERVES** the existing
        comment rather than clearing it — and never issued its own
        `COMMENT ON VIEW`. So `\\d+ console.queue` went on telling every
        DBA "understood / raw_degraded / not_run": four states, three
        named, in the migration whose header argues that collapsing
        states is the lie this slice exists to refuse. `0027` corrects
        it forward; an applied migration is a fact about what ran and is
        never edited.

        The check asks the INSTALLED objects both times — the states
        come from the live view definition, not a list I keep here, so a
        fifth state added without a comment fails instead of
        misinforming. A list would just be the same drift one file
        along."""
        import re
        with self.conn.cursor() as cur:
            cur.execute("SELECT pg_get_viewdef('console.queue'::regclass,"
                        " true)")
            viewdef = cur.fetchone()[0]
            cur.execute("SELECT obj_description('console.queue'::regclass)")
            comment = cur.fetchone()[0]

        self.assertTrue(comment, "the view lost its COMMENT entirely")
        head = viewdef[:viewdef.index("AS assist_state")]
        case = head[head.rindex("CASE"):]
        # ONLY the branch RESULTS. The first version matched every
        # literal in the CASE and picked up `'true'` from the
        # `needs_operator = 'true'` comparison — a guard that demands
        # the comment document a value the column can never hold. It
        # failed loudly rather than passing, which is the only reason
        # this is a footnote and not a finding.
        states = set(re.findall(r"(?:THEN|ELSE)\s+'([a-z_]+)'::text", case))
        self.assertGreaterEqual(
            len(states), 4,
            f"only {states} found — the extraction stopped matching the "
            "view's shape, so this guard is measuring nothing")
        for state in sorted(states):
            with self.subTest(state=state):
                self.assertIn(
                    state, comment,
                    f"`{state}` is a value this view RETURNS and its own "
                    "documentation does not mention it — the next person "
                    "to read the catalog is told a vocabulary that is "
                    "missing a state")

    def test_RAW_is_never_rendered_as_UNDERSTOOD(self):
        """§5.8's degraded row demands the console SAY when triage is
        raw, and `floored` was not that fact — it says the §5.1a floor
        LIFTED a card. A card the model never touched and one it read
        and classified rendered identically, which is presumed shown as
        confirmed: the exact lie this slice exists to refuse.

        FOUR states since `0026` added `declined` — this test exercises
        three of them, and `not_run` is the common case TODAY: there is
        a beat-driven production caller of `run_pipeline` now; in THIS test harness nothing drives it, so every card
        admitted through the member surface is `not_run`. (The docstring
        said "Three" for two migrations after that stopped being true.
        The view's own COMMENT said it too, to any DBA who looked —
        `0027` and the guard below are what that cost.)"""
        import json
        untouched = self._seed(T1, "nobody has looked at this",
                               priority="normal")
        degraded = self._seed(T1, "the model could not answer",
                              priority="normal")
        understood = self._seed(T1, "the model read this one",
                                priority="normal")
        with self.conn.cursor() as cur:
            for card, literal in (
                    (degraded, "understand.pipeline_degraded"),
                    (understood, "understand.pipeline_completed")):
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, %s, %s)",
                    (T1, card, literal, json.dumps(
                        {"steps_degraded": [], "gated_at_u1": False,
                         "_actor": {"type": "system_job",
                                    "ref": "understand.pipeline"}})))
        by = {r.card_id: r for r in read_queue(self.conn, tenant_id=T1).rows}
        self.assertEqual(by[untouched].assist_state, "not_run",
                         "a card no model has touched is being rendered "
                         "as though one had")
        self.assertEqual(by[degraded].assist_state, "raw_degraded")
        self.assertEqual(by[understood].assist_state, "understood")

    def test_the_page_carries_5_8s_NAMED_banner(self):
        """§5.8: "Console banner 'AI assist degraded — raw triage';
        nothing waits silently." The words are the law's, so they are a
        CONSTANT — the surface and the record say the same thing and a
        door can grep for one of them.

        Derived from the RECORD, not from live breaker health, for
        `order.py`'s reason: breaker state is transient and a signal
        computed from it evaporates at exactly the moment the queue
        still holds every card the outage produced."""
        from packages.spine.console.queue import ASSIST_DEGRADED_BANNER
        self.assertEqual(ASSIST_DEGRADED_BANNER,
                         "AI assist degraded — raw triage")
        # SEEDS ITS OWN DEGRADED CARD. The first version relied on one a
        # neighbouring test had inserted, which is the dependence a door
        # already caught once in this file.
        # **AND ON ITS OWN TENANT (2026-10-12, STAGING-1, maker 5100).** The
        # degraded card was seeded on the shared T1 and its staged row
        # DELETED at the end; 0131 keeps every staged event, the owner's
        # DELETE included, so the card now lives on a campus this test
        # owns — `test_the_banner_fires_on_RAW_DEGRADED_ALONE`'s shape —
        # and nothing needs withdrawing. `ahead` is the tripwire card that
        # puts the degraded one off page one (T1's `urgent` did that).
        import json
        own = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, %s, %s, true)",
                        (own, "named-banner-campus", "Named Banner Campus"))
        self._seed(own, "smell of gas behind the boiler room",
                   priority="tripwire_lexicon")
        degraded = self._seed(own, "the model could not answer this",
                              priority="normal")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, "
                "'understand.pipeline_degraded', %s)",
                (own, degraded, json.dumps(
                    # `cause` IS PRESENT because the real pipeline always
                    # writes one — `_seal_pipeline` adds it whenever
                    # anything degraded, and §5.1a(iv) reads it. A door
                    # found this fixture omitting it while the commit
                    # claimed every witness was driven through the real
                    # pipeline: a payload the production path could never
                    # produce is a fixture that tests a shape nothing
                    # will ever send.
                    {"cause": ["hard_timeout"],
                     "steps_degraded": ["u1"], "gated_at_u1": False,
                     "_actor": {"type": "system_job",
                                "ref": "understand.pipeline"}})))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        page = read_queue(self.conn, tenant_id=own)
        self.assertEqual(
            page.assist_banner, ASSIST_DEGRADED_BANNER,
            "a card reached the operator with a DEGRADED U-pass and the "
            "page says nothing")

        # …AND OVER THE WHOLE QUEUE, NOT THE PAGE. A door seeded 201
        # cards with the degraded one ranking last and watched page 1 say
        # NOTHING while a raw card waited — under exactly the >200-card
        # flood that produces degradation. `total` already takes its
        # pre-limit truth from `count(*) OVER ()`; the banner costs the
        # same.
        one = read_queue(self.conn, tenant_id=own, limit=1)
        self.assertTrue(one.truncated, "the fixture fits in one row, so "
                                       "paging cannot discriminate")
        self.assertNotIn(degraded, [r.card_id for r in one.rows],
                         "the degraded card is ON page one, so this leg "
                         "proves nothing")
        self.assertEqual(
            one.assist_banner, ASSIST_DEGRADED_BANNER,
            "page one is silent while a raw card waits further down the "
            "queue — the operator's default view says all is well")
        # …and it is NOT a constant. The second campus gets ONE card
        # with a completed pass and nothing else — a card that already
        # carries a degraded event stays `raw_degraded` no matter what
        # lands after it, and rightly so: the operator is looking at a
        # card whose understanding is in doubt, and the doubt is the
        # fact that governs.
        import json
        self._seed(self.T2, "the model read this one", priority="normal")
        with self.conn.cursor() as cur:
            # EVERY card on that campus, not just the new one — the
            # second campus already carries `self.foreign` from setUp,
            # and a page is only clean when nothing on it is raw.
            cur.execute("SELECT card_id FROM spine.cards WHERE "
                        "tenant_id = %s", (self.T2,))
            for (card,) in cur.fetchall():
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) VALUES (%s, %s, "
                    "'understand.pipeline_completed', %s)",
                    (self.T2, card, json.dumps(
                        {"_actor": {"type": "system_job",
                                    "ref": "understand.pipeline"}})))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        clean = read_queue(self.conn, tenant_id=self.T2)
        self.assertTrue(clean.rows, "the second campus has no cards, so "
                                    "this leg proves nothing")
        self.assertEqual({r.assist_state for r in clean.rows}, {"understood"},
                         "the second campus's fixture is not clean")
        self.assertIsNone(
            clean.assist_banner,
            "the banner is a constant — it cries degraded on a queue the "
            "model understood completely")

    # ── reach + order ─────────────────────────────────────────────────
    def test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports(self):
        """The card is the unit of work (§5.9: the card state machine is
        the orchestrator's single truth) and reports MERGE into cards —
        so a card with three reports is one thing to do, not three.

        The first version of this view joined reports to cards and
        emitted one row per REPORT. Three people reporting the same
        elevator produced three queue rows for one elevator, and under
        the flood the damper exists to absorb, a single card could push
        real cards off the operator's page — an availability harm on a
        safety queue. Worse, it was not cosmetic: when a LATER report on
        the same card carried a more urgent tier, the card appeared at
        TWO priorities at once, and neither was wrong on its own terms.
        A card's claim on attention is the most urgent thing said about
        it and the longest anyone has waited.
        """
        card = self._seed(T1, "the ramp is blocked again", priority="normal")
        with self.conn.cursor() as cur:
            for text, pri in (("still blocked, second report", "normal"),
                              ("now there is a gas smell too",
                               "tripwire_lexicon")):
                cur.execute(
                    "INSERT INTO spine.reports (tenant_id, card_id, "
                    "source_channel, verification_tier, content_text, "
                    "provenance, intake_priority) VALUES (%s, %s, "
                    "'member_web', 'unverified', %s, '{}', %s)",
                    (T1, card, text, pri))
        rows = [r for r in read_queue(self.conn, tenant_id=T1).rows
                if r.card_id == card]
        self.assertEqual(len(rows), 1,
                         f"one card, three reports, {len(rows)} queue rows")
        self.assertEqual(rows[0].report_count, 3,
                         "the row does not say how many reports it stands "
                         "for — the operator cannot tell a lone report from "
                         "a pattern")
        self.assertEqual(rows[0].intake_priority, "tripwire_lexicon",
                         "the card kept the tier of its FIRST report while "
                         "a later one said gas — the queue must carry the "
                         "most urgent thing said about a card")
        # …and the OTHER half of "most urgent thing said, longest anyone
        # has waited". The representative report here is the LAST one
        # filed (it carries the urgent tier), so a row that simply took
        # its representative's timestamp would report this card as
        # newly-arrived and sort it behind cards that have waited less.
        with self.conn.cursor() as cur:
            cur.execute("SELECT min(received_at), max(received_at) FROM "
                        "spine.reports WHERE tenant_id = %s AND card_id = %s",
                        (T1, card))
            earliest, latest = cur.fetchone()
        self.assertNotEqual(earliest, latest,
                            "the three reports landed in the same instant — "
                            "this assertion cannot discriminate")
        self.assertEqual(rows[0].received_at, earliest,
                         "the row reports when the REPRESENTATIVE arrived, "
                         "not when the card started waiting")

    def test_the_MODEL_FREE_tier_sorts_ahead_of_arrival_order(self):
        """The gas-leak card was seeded LAST and must come FIRST. §5.1a's
        whole point is that the tripwire is one of two signals that can
        order a queue when the model is gone."""
        rows = read_queue(self.conn, tenant_id=T1).rows
        self.assertEqual(rows[0].card_id, self.urgent)
        self.assertEqual(rows[0].intake_priority, "tripwire_lexicon")
        self.assertEqual(rows[0].intake_rank, 1,
                         "rank 1 is what the law calls tripwire-FIRST")

    # ═══ THE SECOND VACUOUS-WITNESS SWEEP (2026-08-14) ════════════════════
    # 29 hunts against this family — the view's tenant belt, every leg of
    # W6-3's existence-scoping, the DEFINER flag, the shred flags, the
    # assist-state ladder, the keyset cursor, the pre-limit total — and 28
    # came back RED. This is the strongest family the sweep met. ONE claim
    # had no witness, and it is the shared one.

    def test_read_evidence_REFUSES_a_connection_already_in_a_transaction(
            self):
        """**`_refuse_a_busy_connection` had no witness — and it is the
        SHARED copy of the precondition.** `read_queue` carries its own
        INLINE `transaction_status != IDLE` check, and
        `test_read_queue_REFUSES_a_connection_already_in_a_transaction`
        above drives it. The helper whose docstring says *"the IDLE
        precondition, shared by every console read"* has exactly ONE
        caller — `read_evidence` — and nothing drove it: every evidence
        witness in this file reads `console.card_evidence` through
        `_evidence`, which is raw SQL under the reduced role, and
        `test_api` reaches `read_evidence` only through the endpoint,
        which hands it an autocommit connection. Replacing the check with
        `if False:` left this module GREEN.

        **WHAT IT COSTS — CORRECTED, BECAUSE THE FIRST VERSION OF THIS
        PARAGRAPH BORROWED ITS TWIN'S CONSEQUENCE AND THE DOOR MEASURED
        IT FALSE.** It claimed the leaked shape the helper's docstring
        records for `read_queue`: reduced role and tenant context
        surviving the call. That does not happen HERE. `read_evidence`
        opens with `SET LOCAL TRANSACTION ISOLATION LEVEL REPEATABLE
        READ`, and Postgres REFUSES that inside a subtransaction — so
        with the precondition deleted the call raises
        `ActiveSqlTransaction` at `queue.py:431`, BEFORE `_assume_reader`
        and before any `set_config`. The mechanism is real and the
        leak is unreachable on this path.

        The TRUE cost is the one this module keeps paying attention to:
        an operator meets an opaque psycopg error about subtransactions,
        raised three frames inside a console read, instead of the named
        `RuntimeError` that says WHICH call needs an idle connection.
        That is the module's own loud-and-NAMED ratio — the same reason
        `read_queue` carries the identical sentence rather than letting
        the isolation-level statement speak for it.

        RED-first (2026-08-14): with `_refuse_a_busy_connection`'s
        condition replaced by `if False:` the call raises
        `psycopg.errors.ActiveSqlTransaction` and `assertRaises(
        RuntimeError)` fails.
        """
        from packages.spine.understand.runs import report_ref
        card = self._seed(T1, "A card whose evidence an operator opens.",
                          priority="normal")
        self._seal_run(T1, card, source_refs=[report_ref(self._report_of(
            card))])
        other = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            with other.transaction():
                with self.assertRaises(RuntimeError) as caught:
                    read_evidence(other, tenant_id=self.T2, card_id=card)
                self.assertIn("read_evidence", str(caught.exception),
                              "the refusal does not name the read that "
                              "made it — the shared helper's `who` is "
                              "what tells an operator which call to fix")
                # **THESE TWO ARE COVERAGE, NOT TEETH, AND THE DOOR IS
                # WHY THEY SAY SO.** They were introduced as "the whole
                # claim"; they are unreachable under any single-line
                # mutation of this path, because the isolation-level
                # statement above `_assume_reader` fails first and
                # neither `SET LOCAL ROLE` nor `set_config` ever runs.
                # Kept because they are the property an operator
                # actually depends on and a future reordering of
                # `read_evidence` could break it — but they cannot go
                # red for THIS guard, and a reader must not mistake
                # them for what holds it. The teeth are the
                # `assertRaises` and the `"read_evidence"` naming above.
                with other.cursor() as cur:
                    cur.execute("SELECT current_user, current_setting("
                                "'app.tenant_id', true)")
                    who, ctx = cur.fetchone()
                self.assertNotEqual(
                    who, READER_ROLE,
                    "the reduced role survived the call and replaced the "
                    "caller's own — every later statement on this "
                    "connection runs as the console reader")
                self.assertNotEqual(
                    ctx, self.T2,
                    "the caller's connection inherited the tenant context "
                    "the read was made under: a request working for one "
                    "campus is now pointed at another")
            # THE POSITIVE CONTROL, and it exercises the same guard's
            # PASSING leg: on an IDLE connection the identical call
            # succeeds, returns real evidence, and still leaves nothing
            # behind — so the refusal above is the precondition and not a
            # function that cannot work.
            rows = read_evidence(other, tenant_id=T1, card_id=card)
            self.assertTrue(rows, "the control read no evidence — this "
                                  "witness would pass against a console "
                                  "that cannot open a card at all")
            with other.cursor() as cur:
                cur.execute("SELECT current_user, current_setting("
                            "'app.tenant_id', true)")
                who, ctx = cur.fetchone()
            self.assertNotEqual(who, READER_ROLE,
                                "a SUCCESSFUL read left the connection "
                                "reduced")
            self.assertNotEqual(ctx, T1,
                                "a SUCCESSFUL read left its tenant context "
                                "on the caller's connection")
        finally:
            other.close()


if __name__ == "__main__":
    unittest.main()
