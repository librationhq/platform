"""THE LIVE WITNESS OF EVERY ROW-LEVEL-SECURITY POLICY, TABLE BY TABLE.

Every other database test connects as `postgres`, a superuser, and a
superuser bypasses RLS, so until this module no unit test could see a tenant
policy opened to `USING (true)` (investigator 4538's R5, 4539's U6). This
probe runs as `spine_app`, the role 0116 mints for the application to connect
as (`NOSUPERUSER NOBYPASSRLS`, owner of nothing), reached by `SET ROLE` as
0116's header says the probe works, and asks the rows rather than the
catalog's account of them. The tables and policies are read from
`pg_class`/`pg_policies` at run time, so a table is probed the day its
migration lands.

The failure modes it witnesses, written before the code:
  1. `spine_app` gains SUPERUSER or BYPASSRLS: RLS stops binding the app role.
  2. A policy's read rule opens (`USING (true)`, a second permissive policy,
     RLS disabled, an anchor `spine.current_tenant()` that answers other
     than the session's tenant): tenant B, or a session with no tenant,
     reads tenant A's row. The anchor is also asked directly (B's tenant
     under B, NULL under none), since one that falls back to a tenant the
     probe never seeds reads no row of A's (door 4563's T15).
  3. A policy's write rule opens (`WITH CHECK (true)` on the ALL policy or
     on a second policy scoped to INSERT or to UPDATE): tenant B inserts a
     row carrying tenant A's id; or, where UPDATE on `tenant_id` is granted
     (to the table or to that column alone), B relabels its own row to
     tenant A (`UPDATE … SET tenant_id = A`) — each must be refused on row
     security; or B's UPDATE (of any column spine_app may update) or
     DELETE (where granted) reaches A's row.
  4. The probe proves nothing: A cannot read its own row back, so every zero
     is empty; or a table cannot be seeded, or a policy binds a role the
     probe is not. Each is named as not probed, and the test is red. A
     table that admits no UPDATE at all, by grant (spine_app may update
     none of its columns) or by policy (B's UPDATE reaches not even its
     own row), is safe from B's UPDATE only: its INSERT, READ and DELETE
     checks still run and name any leak they find, and only when they find
     none is it named not probed, a red that is false as to UPDATE, so the
     gap is written here rather than skipped (door 4563's A8, A10; door
     4584's A1). A table where B cannot seed its own row loses only the
     relabel the same way: the other checks still run, and the refused
     seed is named not probed only when they find nothing (door 4584's A6).
  5. A table without RLS that is not one of the documented global tables.

Seeding is SQL under `spine_app` holding tenant A's context, never a product
write path. The object under test is the policy: a CHECK, a foreign key or a
trigger decides whether a row may exist, never who may see it. So each
table's checks, foreign keys and triggers are lifted inside the probe's own
transaction, which is always rolled back. The database the rest of the class
sees is the one the migrations built.

ponytail: FORCE ROW LEVEL SECURITY binds only a table's owner. Every owner
today is `postgres`, a superuser who bypasses RLS with or without it, so
the flag on those tables changes nothing spine_app sees; the text lint
(`test_migrations.test_rls_law_every_table`) and db-apply §3 hold it. The
one FORCE state that does change what spine_app sees, a table spine_app
owns without FORCE, is caught live here: the owner is exempt, and B reads
and writes A's row (door 4563's T4). FORCE for any other non-superuser
owner is Q-7's posture change, not probed. An anchor or a policy
expression that widens only for a session that asks it to (a second
setting the probe never sets), or a policy expression that opens only
for rows that do not yet exist when the probe writes (another tenant's
existing rows) or only for a tenant the probe never uses (a fixed fallback
tenant), stays green here; they are held by
db-apply §3b's anchor and expression pins (apply_harness.py:353-382,
416-450). The upgrade for existing rows is the INSERT and the relabel
asked again with A's row present, once the unique-key collisions that
order brings (maker 4567) are handled; a fixed fallback tenant in an
expression is the pins' alone.
The global episodes (`spine.send_freeze_episodes` rows with a NULL
tenant, `global_episodes_visible`) are witnessed in neither direction:
no tenant-NULL row is seeded, so neither every campus reading them nor
the write grant db-apply names is seen, and that policy narrowed to
`false` passes. Views are out of scope as well; db-apply's anti-witness
(§12) reads those.

0136 addendum: the app no longer has broad writes to eight protected
tables. This probe temporarily grants those writes inside its always-
rolled-back administrator fixture so the RLS policy is still exercised
independently of grants. The actual narrow privileges are checked by the
role-boundary module and the generated access matrix. The 0136 event guard
is suspended only during fixture DDL, restored before the app-role probe,
and independently attested after each rollback.
"""
import contextlib
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.fold_guard_util import assert_guard_census  # noqa: E402
from packages.spine.tests.test_migrations import GLOBAL_TABLES  # noqa: E402

A = "00000000-0000-4000-8000-0000000000a1"   # fictional, rowless tenants
B = "00000000-0000-4000-8000-0000000000b2"
ROLE = "spine_app"
PROTECTED = {
    "spine.tenants", "spine.operator_roles", "spine.event_staging",
    "spine.staging_quarantine", "spine.events", "spine.chain_state",
    "spine.card_merkle", "spine.checkpoints",
}

#: A value for each type a NOT NULL column without a default carries today.
#: ponytail: nine types, measured; a new type names its table not probed,
#: which is red, and the cure is one line here.
FILL = {"uuid": "gen_random_uuid()", "text": "'rls-probe'", "jsonb": "'{}'",
        "bytea": "'\\x00'", "timestamp with time zone": "now()",
        "integer": "1", "bigint": "1", "boolean": "false",
        "date": "current_date"}


class NotProbed(Exception):
    pass


@contextlib.contextmanager
def _admin_ddl(cur):
    """Permit the original rollback-only policy/constraint sabotage.

    0136's owner event guard must refuse weakened committed catalogs, so
    only the privileged fixture suspends it while preparing a throwaway
    transaction. Restore the session setting before switching to app role;
    the surrounding transaction always rolls every change back.
    """
    cur.execute("SELECT current_setting('event_triggers')")
    prior = cur.fetchone()[0]
    cur.execute("SELECT set_config('event_triggers', 'off', true)")
    try:
        yield
    finally:
        cur.execute("SELECT set_config('event_triggers', %s, true)", (prior,))


def _tables(cur):
    """{table: has RLS} for every table in every non-system schema."""
    cur.execute(
        "SELECT format('%I.%I', n.nspname, c.relname), c.relrowsecurity"
        " FROM pg_class c"
        " JOIN pg_namespace n ON n.oid = c.relnamespace"
        " WHERE c.relkind IN ('r', 'p')"
        "   AND n.nspname NOT IN ('pg_catalog', 'information_schema')"
        "   AND n.nspname NOT LIKE 'pg\\_%'")
    return dict(cur.fetchall())


def _as(cur, tenant):
    cur.execute("SELECT set_config('app.tenant_id', %s, true)", (tenant,))


def _insert(cur, table):
    """One row's INSERT, tenant_id a parameter, every other NOT NULL column
    without a default filled by its type."""
    cur.execute(
        "SELECT attname, format_type(atttypid, atttypmod) FROM pg_attribute"
        " WHERE attrelid = %s::regclass AND attnum > 0 AND NOT attisdropped"
        "   AND attnotnull AND NOT atthasdef AND attgenerated = ''"
        "   AND attidentity = '' AND attname <> 'tenant_id'", (table,))
    cols = cur.fetchall()
    if unknown := sorted({t for _, t in cols if t not in FILL}):
        raise NotProbed(f"a NOT NULL column of type {unknown} FILL lacks")
    names = ", ".join(f'"{c}"' for c, _ in cols)
    return (f"INSERT INTO {table} (tenant_id{', ' if cols else ''}{names})"
            f" VALUES (%s{''.join(', ' + FILL[t] for _, t in cols)})")


def probe(conn, table):
    """Tenant A's row in `table`, seen and written at by tenant B and by no
    tenant, all as `spine_app`. Returns the defects (empty: it isolates);
    raises NotProbed when the probe cannot reach the question."""
    with conn.transaction(force_rollback=True), conn.cursor() as cur:
        if table in PROTECTED:
            # Grant before the inventory below: it records the reach this
            # policy-only fixture actually drives, including UPDATE.
            with _admin_ddl(cur):
                cur.execute(f"GRANT INSERT, UPDATE ON {table} TO {ROLE}")
        for grant in ("SELECT", "INSERT"):
            cur.execute("SELECT has_table_privilege(%s, %s, %s)",
                        (ROLE, table, grant))
            if not cur.fetchone()[0]:
                raise NotProbed(f"{ROLE} holds no {grant} on it")
        cur.execute("SELECT has_table_privilege(%s, %s, 'DELETE')",
                    (ROLE, table))
        delete = cur.fetchone()[0]
        # UPDATE is asked per column, not of the table: a grant on
        # `tenant_id` alone still lets B relabel (door 4563's A8, its T14).
        # This is has_column_privilege on `tenant_id` (sorted first) and
        # has_any_column_privilege in one query, by column number, so a
        # table without `tenant_id` names no missing column and cannot raise.
        cur.execute("SELECT attname FROM pg_attribute WHERE attrelid ="
                    " %s::regclass AND attnum > 0 AND NOT attisdropped AND"
                    " has_column_privilege(%s, attrelid, attnum, 'UPDATE')"
                    " ORDER BY attname <> 'tenant_id', attnum LIMIT 1",
                    (table, ROLE))
        update = cur.fetchone()
        relabel = update == ("tenant_id",)
        # No UPDATE at all skips only the relabel and the reach; every other
        # check still runs, and the gap is named only if they find nothing
        # (door 4584's A1).
        gap = None if update else f"{ROLE} may UPDATE none of its columns"
        # The reach SETs a constant, never a column's value: reading one
        # adds the SELECT policy's USING and masks an opened UPDATE USING.
        reach = ((f"UPDATE {table} SET tenant_id = %s", (A,)) if relabel
                 else (f'UPDATE {table} SET "{update[0]}" = DEFAULT', ())
                 if update else ("", ()))
        # Foreign keys are DROPPED, not disabled: 0035's event trigger
        # (0047's predicate) puts every internal trigger back to ALWAYS
        # after any DDL, so `DISABLE TRIGGER ALL` does not hold them.
        with _admin_ddl(cur):
            cur.execute(f"ALTER TABLE {table} DISABLE TRIGGER USER")
            cur.execute("SELECT conname FROM pg_constraint WHERE conrelid ="
                        " %s::regclass AND contype IN ('c', 'f')", (table,))
            for (name,) in cur.fetchall():
                cur.execute(f'ALTER TABLE {table} DROP CONSTRAINT "{name}"')
        insert = _insert(cur, table)
        cur.execute(f"SET LOCAL ROLE {ROLE}")
        defects = []
        # B's write goes first, before A's row exists, so a key that
        # tenant_id alone makes unique cannot stand in for the refusal.
        _as(cur, B)
        try:
            with conn.transaction(force_rollback=True):
                cur.execute(insert, (A,))
            defects.append("tenant B WROTE a row carrying tenant A's id")
        except psycopg.Error as e:
            if "row-level security" not in str(e):
                defects.append("tenant B's write carrying tenant A's id "
                               f"failed, but not on row security: {e}")
        if relabel:
            # B relabels ITS OWN row to A: the write an UPDATE-scoped
            # `WITH CHECK (true)` opens and the INSERT above cannot see
            # (door 4563's B1). Rolled back before A's row exists, for the
            # same reason as above and so B's row cannot redden the reach
            # check below. No WHERE: one that reads a column makes the ALL
            # policy's USING check the new row and masks this sabotage.
            with conn.transaction(force_rollback=True):
                try:
                    with conn.transaction():
                        cur.execute(insert, (B,))
                except psycopg.Error as e:
                    # Nothing of B's to relabel: skip only the relabel; the
                    # checks below still run (door 4584's A6).
                    gap = f"tenant B could not seed its own row: {e}"
                else:
                    try:
                        with conn.transaction():
                            cur.execute(
                                f"UPDATE {table} SET tenant_id = %s", (A,))
                            moved = cur.rowcount
                    except psycopg.Error as e:
                        if "row-level security" not in str(e):
                            defects.append(
                                "tenant B's relabel of its own row to tenant"
                                f" A failed, but not on row security: {e}")
                    else:
                        if moved:
                            defects.append("tenant B RELABELLED a row to "
                                           f"tenant A ({moved})")
                        else:
                            gap = ("tenant B's UPDATE reached not even its "
                                   "own row, so its refusal would be empty")
        _as(cur, A)
        try:
            with conn.transaction():
                cur.execute(insert, (A,))
        except psycopg.Error as e:
            raise NotProbed(f"tenant A could not seed its row: {e}") from e

        def seen():
            cur.execute(f"SELECT count(*) FROM {table} WHERE tenant_id = %s",
                        (A,))
            return cur.fetchone()[0]

        if seen() != 1:
            raise NotProbed("tenant A cannot read its own row back, so "
                            "every zero below would be empty")
        for label, tenant in (("tenant B", B), ("no tenant context", "")):
            _as(cur, tenant)
            if seen():
                defects.append(f"{label} READS tenant A's row")
        _as(cur, B)
        for verb, stmt, args, granted in (
                ("UPDATE", *reach, update),
                ("DELETE", f"DELETE FROM {table}", (), delete)):
            if not granted:
                continue
            try:
                with conn.transaction(force_rollback=True):
                    cur.execute(stmt, args)
                    reached = cur.rowcount
            except psycopg.Error as e:
                reached = e
            if reached:
                defects.append(f"tenant B's {verb} REACHED rows not its "
                               f"own ({reached})")
        if gap and not defects:
            raise NotProbed(gap)
        return defects


class RowLevelSecurityProbe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cls.tables = _tables(cur)
        cls.rls = sorted(t for t, on in cls.tables.items() if on)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def tearDown(self):
        # A committed weakening, disabled event trigger or changed trusted
        # body must not survive the rollback-only probe.
        assert_guard_census(self.conn)

    def test_the_TABLES_WITHOUT_RLS_are_exactly_the_DOCUMENTED_GLOBALS(self):
        self.assertEqual(
            {t for t, on in self.tables.items() if not on}, GLOBAL_TABLES,
            "a table without row-level security that is not a documented "
            "global table (test_migrations.GLOBAL_TABLES) is readable by "
            "every tenant; a documented global that is missing means this "
            "enumeration is blind")

    def test_EVERY_POLICY_hides_tenant_As_row_from_B_and_REFUSES_Bs_write(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT rolsuper, rolbypassrls FROM pg_roles"
                        " WHERE rolname = %s", (ROLE,))
            self.assertEqual(cur.fetchone(), (False, False),
                             f"{ROLE} is a superuser or BYPASSRLS, so no "
                             "policy binds the application role (0116)")
            cur.execute("SELECT format('%I.%I', schemaname, tablename),"
                        " policyname, roles::text[] FROM pg_policies")
            policies = cur.fetchall()
        not_probed = {f"{t} policy {p}": f"it binds {roles}, not {ROLE}"
                      for t, p, roles in policies
                      if not {"public", ROLE} & set(roles)}
        not_probed.update({f"{t} policy {p}": "its table has no RLS"
                           for t, p, _ in policies if t not in self.rls})
        leaks = {}
        # The anchor every policy resolves through, asked once: B's tenant
        # under B, NULL under none (door 4563's T15; door 4584's A3).
        with self.conn.transaction(force_rollback=True), \
                self.conn.cursor() as cur:
            cur.execute(f"SET LOCAL ROLE {ROLE}")
            for label, tenant in (("tenant B", B), ("no tenant context", "")):
                _as(cur, tenant)
                cur.execute("SELECT spine.current_tenant()::text")
                if (anchor := cur.fetchone()[0]) != (tenant or None):
                    leaks.setdefault("spine.current_tenant()", []).append(
                        f"{label}: it answers {anchor}")
        for table in self.rls:
            try:
                if defects := probe(self.conn, table):
                    leaks[table] = defects
            except NotProbed as e:
                not_probed[table] = str(e)
        self.assertEqual(leaks, {}, "row-level security does not isolate "
                         f"tenants for {ROLE}: {leaks}")
        self.assertEqual(not_probed, {}, "not probed, so not witnessed: "
                         "teach the probe, or document the gap here with "
                         f"its reason: {not_probed}")

    def test_the_probe_BITES_on_a_policy_opened_to_USING_true(self):
        """The guard's own proof of teeth (PR-17): one policy opened in a
        rolled-back transaction must be named, read and write."""
        with self.conn.transaction(force_rollback=True), \
                self.conn.cursor() as cur:
            cur.execute("SELECT format('%I.%I', schemaname, tablename),"
                        " policyname FROM pg_policies WHERE cmd = 'ALL'"
                        " ORDER BY 1, 2 LIMIT 1")
            table, policy = cur.fetchone()
            self.assertEqual(probe(self.conn, table), [],
                             f"{table} leaks before the sabotage")
            with _admin_ddl(cur):
                cur.execute(f'ALTER POLICY "{policy}" ON {table}'
                            " USING (true) WITH CHECK (true)")
            defects = probe(self.conn, table)
        self.assertIn("tenant B READS tenant A's row", defects, table)
        self.assertIn("tenant B WROTE a row carrying tenant A's id",
                      defects, table)

    def test_the_probe_BITES_on_an_UPDATE_policy_that_lets_B_relabel(self):
        """Door 4563's B1 as the probe's own control: a second policy
        scoped to UPDATE with `WITH CHECK (true)` lets tenant B move its own
        row into tenant A while every read and every INSERT stays refused,
        so the relabel must be the one defect named."""
        table = self.rls[0]
        with self.conn.transaction(force_rollback=True), \
                self.conn.cursor() as cur:
            with _admin_ddl(cur):
                cur.execute(f"CREATE POLICY rls_probe_relabel ON {table} FOR"
                            " UPDATE USING (tenant_id = spine.current_tenant())"
                            " WITH CHECK (true)")
            defects = probe(self.conn, table)
        self.assertEqual(
            defects, ["tenant B RELABELLED a row to tenant A (1)"], table)

    def test_the_probe_BITES_on_a_read_leak_where_B_cannot_seed(self):
        """Door 4584's A6 as the probe's own control: a policy that refuses
        tenant B's own INSERT while admitting A's, beside a read opened to
        `USING (true)`, must be named by its reads, not hidden behind the
        refused seed as not probed."""
        table = self.rls[0]
        with self.conn.transaction(force_rollback=True), \
                self.conn.cursor() as cur:
            with _admin_ddl(cur):
                cur.execute(f"CREATE POLICY rls_probe_seed ON {table} AS"
                            " RESTRICTIVE FOR INSERT"
                            f" WITH CHECK (tenant_id = '{A}')")
                cur.execute(f"CREATE POLICY rls_probe_read ON {table} FOR"
                            " SELECT USING (true)")
            defects = probe(self.conn, table)
        self.assertEqual(defects, ["tenant B READS tenant A's row",
                                   "no tenant context READS tenant A's row"],
                         table)


if __name__ == "__main__":
    unittest.main()
