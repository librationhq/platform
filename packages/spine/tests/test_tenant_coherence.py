# THE COHERENCE-IN-THE-KEY LAW, DERIVED FROM THE CATALOG.
#
# `0004` (G5S3-1) cured it and slice-4's door F-1 raised it to a class
# law: **a cross-row edge must carry tenancy IN THE KEY**, because RI
# checks bypass RLS by design — a single-column `REFERENCES
# spine.cards (card_id)` lets a session in one tenant attach rows to
# another tenant's card.
#
# **G-17's first door found the law walked back in.** `0040` shipped
# `spine.work_orders` with the single-column FK — the exact shape `0004`
# was written to destroy — and NO GUARD IN THE SUITE COULD SEE IT. The
# law had been witnessed per edge, BY NAME, in the apply harness:
# audiences, reports, pauses. **A guard that enumerates the tables it
# knows cannot see a table it has never heard of.** That is a
# hand-maintained list wearing a law's clothes, and it is the failure
# mode this campaign keeps paying for.
#
# So this file asks the CATALOG instead. It derives the governed set —
# every `spine` table carrying BOTH `tenant_id` and `card_id` — and
# requires each one's reference to `spine.cards` to be composite. A
# table added next year is covered the day it exists, whether or not
# anyone remembers the law. Coverage is total by construction; the
# per-edge harness probes stay, because a catalog shape and a live
# refusal are different proofs and neither substitutes for the other.
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
#: A second tenant, created by this file, to prove the law LIVE rather
#: than only in the catalog's shape.
T2 = "00000000-0000-4000-8000-0000000000c2"


class TenantCoherenceTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _governed_tables(self):
        """Every table in ANY non-system schema that references
        `spine.cards` — plus every one carrying both `tenant_id` and
        `card_id`, whether it references cards yet or not.

        **THE FIRST VERSION TRADED A TABLE LIST FOR A SCHEMA LIST, and
        a rider proved it.** It read `nspname = 'spine'` and
        `relkind = 'r'`, so three shapes walked straight through: a
        card edge in the `graph` schema (which passed the ENTIRE apply
        harness green, RLS-less, and was even counted in its relation
        census), a PARTITIONED edge whose parent is `relkind = 'p'`,
        and a table carrying `card_id` with no `tenant_id` at all —
        which is the single-column FK's purest form. **Enumerating
        schemas is the same defect as enumerating tables, one level
        up**, and it is the defect this whole file exists to end.
        So: every non-system schema, every table-ish relkind, and the
        governed set is the UNION of "carries both columns" and
        "references cards" — because a table that references cards
        WITHOUT a tenant column cannot possibly carry tenancy in the
        key, and must be caught by name rather than skipped for
        lacking the column that would have made it visible."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT n.nspname, c.relname FROM pg_class c "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname NOT LIKE 'pg\\_%' "
                "AND n.nspname <> 'information_schema' "
                "AND c.relkind IN ('r', 'p') "
                "AND NOT (n.nspname = 'spine' AND c.relname = 'cards') "
                "AND ( "
                "  (EXISTS (SELECT 1 FROM pg_attribute a WHERE "
                "     a.attrelid = c.oid AND a.attname = 'tenant_id' "
                "     AND NOT a.attisdropped) "
                "   AND EXISTS (SELECT 1 FROM pg_attribute a WHERE "
                "     a.attrelid = c.oid AND a.attname = 'card_id' "
                "     AND NOT a.attisdropped)) "
                "  OR EXISTS (SELECT 1 FROM pg_constraint con "
                "     JOIN pg_class f ON f.oid = con.confrelid "
                "     JOIN pg_namespace fn ON fn.oid = f.relnamespace "
                "     WHERE con.conrelid = c.oid AND con.contype = 'f' "
                "     AND fn.nspname = 'spine' AND f.relname = 'cards') "
                ") ORDER BY n.nspname, c.relname")
            return [(s, r) for s, r in cur.fetchall()]

    def test_the_governed_set_is_NOT_VACUOUS(self):
        """A law computed over an empty set passes every check below.
        The floor is a real fraction of the schema, not merely
        non-zero: a guard that only forbids zero asks the wrong
        question."""
        tables = self._governed_tables()
        self.assertGreaterEqual(
            len(tables), 8,
            f"only {len(tables)} tenant+card tables found ({tables}) — "
            "the catalog query is not finding the governed set, and "
            "every assertion below is vacuous")

    def test_EVERY_card_edge_carries_TENANCY_IN_THE_KEY(self):
        """The class law, over the derived set, in one place.

        A table may reference `spine.cards` compositely, or not at all
        (some carry `card_id` as a nullable scope hint with no FK —
        `event_staging`, `events`). What it may NOT do is reference
        `cards` by `card_id` alone: that is the shape RI-bypasses-RLS
        turns into a cross-tenant attach."""
        offenders = []
        with self.conn.cursor() as cur:
            for schema, table in self._governed_tables():
                cur.execute(
                    "SELECT con.conname, "
                    "  (SELECT array_agg(a.attname ORDER BY k.ord) "
                    "   FROM unnest(con.conkey) WITH ORDINALITY k(att, ord) "
                    "   JOIN pg_attribute a ON a.attrelid = con.conrelid "
                    "                     AND a.attnum = k.att) "
                    "FROM pg_constraint con "
                    "JOIN pg_class c ON c.oid = con.conrelid "
                    "JOIN pg_namespace n ON n.oid = c.relnamespace "
                    "JOIN pg_class f ON f.oid = con.confrelid "
                    "JOIN pg_namespace fn ON fn.oid = f.relnamespace "
                    "WHERE n.nspname = %s AND c.relname = %s "
                    "AND con.contype = 'f' AND fn.nspname = 'spine' "
                    "AND f.relname = 'cards'",
                    (schema, table))
                for conname, cols in cur.fetchall():
                    if sorted(cols) != ["card_id", "tenant_id"]:
                        offenders.append((f"{schema}.{table}", conname, cols))
        self.assertEqual(
            offenders, [],
            "a card edge references spine.cards WITHOUT tenancy in the "
            f"key: {offenders}. RI checks bypass RLS by design, so a "
            "session in one tenant can attach these rows to another "
            "tenant's card. 0004 cured this class; slice-4's door F-1 "
            "made it a law. Use FOREIGN KEY (tenant_id, card_id) "
            "REFERENCES spine.cards (tenant_id, card_id).")

    def test_EVERY_FK_INTO_A_TENANT_SCOPED_TABLE_CARRIES_TENANCY(self):
        """**THE LAW WAS ABOUT CARDS AND THE HARM IS ABOUT TENANTS.**

        Three riders escaped three successive statements of this law:
        by a transitive hop, by renaming the column, and finally — a
        fourth — through a SURROGATE PRIMARY KEY. `spine.work_orders`
        has `wo_id uuid PRIMARY KEY`, which is not card-identifying, so
        a table referencing `work_orders(wo_id)` was invisible to a
        closure seeded at `spine.cards`. The rider planted exactly that
        and landed a T1 row on T2's work order, which is itself bound
        to T2's card. **And that is the shape G-17's own remaining
        scope produces**: notes, conflicts, status history all hang off
        `wo_id`.

        Each previous statement chased the instance. The general fact
        is simpler: **RI checks bypass RLS, so any foreign key into a
        TENANT-SCOPED table must carry tenancy in the key.** Not cards,
        not card-identifying columns, not any name — every table that
        has a `tenant_id` is a table whose rows belong to someone, and
        an edge into it that does not name the tenant is an edge across
        tenants waiting to be written.

        `spine.tenants` is the one exception and it is not a carve-out:
        it IS the tenant registry, so `tenant_id REFERENCES
        spine.tenants (tenant_id)` is the law being obeyed, not
        escaped."""
        offenders = []
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT n.nspname, c.relname, con.conname, "
                "  fn.nspname, f.relname, "
                "  (SELECT array_agg(a.attname ORDER BY k.ord) "
                "   FROM unnest(con.conkey) WITH ORDINALITY k(att, ord) "
                "   JOIN pg_attribute a ON a.attrelid = con.conrelid "
                "                     AND a.attnum = k.att) AS cols, "
                "  (SELECT bool_and(a.attnotnull) "
                "   FROM unnest(con.conkey) k(att) "
                "   JOIN pg_attribute a ON a.attrelid = con.conrelid "
                "                     AND a.attnum = k.att "
                "   WHERE a.attname = 'tenant_id') AS tenancy_notnull "
                "FROM pg_constraint con "
                "JOIN pg_class c ON c.oid = con.conrelid "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "JOIN pg_class f ON f.oid = con.confrelid "
                "JOIN pg_namespace fn ON fn.oid = f.relnamespace "
                "WHERE con.contype = 'f' "
                "AND n.nspname NOT LIKE 'pg\\_%' "
                "AND n.nspname <> 'information_schema' "
                # the REFERENCED table is tenant-scoped …
                "AND EXISTS (SELECT 1 FROM pg_attribute a "
                "  WHERE a.attrelid = f.oid AND a.attname = 'tenant_id' "
                "  AND NOT a.attisdropped) "
                # … and is not the tenant registry itself
                "AND NOT (fn.nspname = 'spine' AND f.relname = 'tenants')")
            for (schema, table, conname, fschema, ftable, cols,
                 tenancy_notnull) in cur.fetchall():
                where = f"{schema}.{table}.{conname} -> {fschema}.{ftable}"
                if "tenant_id" not in cols:
                    offenders.append((where, cols, "no tenancy in the key"))
                elif not tenancy_notnull:
                    offenders.append(
                        (where, cols, "tenancy in the key is NULLABLE — "
                                      "MATCH SIMPLE disables the "
                                      "constraint on NULL"))
        self.assertEqual(
            offenders, [],
            "a foreign key reaches into a TENANT-SCOPED table without "
            f"NOT-NULL tenancy in its key: {offenders}. RI checks bypass "
            "RLS by design, so each of these admits a row in one tenant "
            "pointing at another tenant's row.")

    def test_the_TENANCY_LAW_is_NOT_VACUOUS(self):
        """**THE CLOSURE HAD NO FLOOR AND A RIDER EMPTIED IT.** Seeding
        the previous law's recursive query with a column name matching
        nothing made it return zero rows — and all four tests stayed
        green. This file's FIRST test exists because "a law computed
        over an empty set passes every check below", and it guarded the
        other query only.

        The floor is measured, not guessed: the schema carries this
        many governed edges today, and a change that halves them is a
        derivation that broke, not a schema that shrank."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM pg_constraint con "
                "JOIN pg_class c ON c.oid = con.conrelid "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "JOIN pg_class f ON f.oid = con.confrelid "
                "JOIN pg_namespace fn ON fn.oid = f.relnamespace "
                "WHERE con.contype = 'f' "
                "AND n.nspname NOT LIKE 'pg\\_%' "
                "AND n.nspname <> 'information_schema' "
                "AND EXISTS (SELECT 1 FROM pg_attribute a "
                "  WHERE a.attrelid = f.oid AND a.attname = 'tenant_id' "
                "  AND NOT a.attisdropped) "
                "AND NOT (fn.nspname = 'spine' AND f.relname = 'tenants')")
            governed = cur.fetchone()[0]
        self.assertGreaterEqual(
            governed, 12,
            f"only {governed} foreign keys reach a tenant-scoped table — "
            "the derivation is not finding the governed set, and the law "
            "above is passing over an empty room")

    def test_EVERY_TENANT_SCOPED_TABLES_RI_SURVIVES_REPLICA_MODE(self):
        """**THE LAW WAS DERIVED AND THE WITNESS WAS NOT.**

        `0035` hardened internal RI triggers to `ENABLE ALWAYS` so a
        composite key survives `session_replication_role = replica` —
        and named three tables. `0046` derives that set instead. But my
        own sabotage of `0046` SURVIVED: re-naming the tables and
        un-hardening `spine.work_orders` left the whole suite green,
        because the only replica-mode witness enumerates graph tables.
        **A derived law guarded by an enumerated witness is a law
        nobody checks**, which is the same sentence one level over.

        So this walks the catalog: every tenant-scoped table's internal
        RI triggers must read `tgenabled = 'A'`. And then it proves the
        consequence live, in replica mode, on the table that was
        actually open — because a catalog flag and a refused write are
        different facts."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT c.relname, tg.tgname, tg.tgenabled "
                "FROM pg_trigger tg "
                "JOIN pg_class c ON c.oid = tg.tgrelid "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'spine' AND tg.tgisinternal "
                "AND EXISTS (SELECT 1 FROM pg_attribute a "
                "  WHERE a.attrelid = c.oid AND a.attname = 'tenant_id' "
                "  AND NOT a.attisdropped) ORDER BY 1, 2")
            triggers = cur.fetchall()
        soft = [(t_, g) for t_, g, e in triggers if e != "A"]
        self.assertEqual(
            soft, [],
            f"internal RI triggers on tenant-scoped tables are not "
            f"ENABLE ALWAYS: {soft}. `session_replication_role = "
            "replica` switches them off, and a composite key that is "
            "off is not a key.")
        self.assertGreaterEqual(
            len(triggers), 20,
            f"only {len(triggers)} internal RI triggers found on "
            "tenant-scoped tables — the derivation is not finding them "
            "and this assertion is passing over an empty room")

        # …and live, on the table the enumerated law had left open.
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'replica-probe', 'Replica probe', "
                "true) ON CONFLICT DO NOTHING", (T2,))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T2,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triaged') RETURNING card_id", (T2,))
            foreign_card = str(cur.fetchone()[0])
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
        with self.assertRaises(
                psycopg.errors.ForeignKeyViolation,
                msg="in REPLICA mode a T1 work order attached itself to "
                    "another tenant's card — the composite key was "
                    "switched off"):
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute("SET LOCAL session_replication_role = "
                                "'replica'")
                    cur.execute(
                        "INSERT INTO spine.work_orders (tenant_id, "
                        "card_id, idempotency_key, packet_sha256) VALUES "
                        "(%s, %s, 'replica-probe', 'sha')",
                        (T1, foreign_card))

    def test_the_law_REFUSES_a_cross_tenant_attach_LIVE(self):
        """The catalog shape and a live refusal are different proofs.

        **THE SPLIT IS STATED, because my first version of this test was
        an EMPTY WITNESS.** It looped every governed table inserting
        `(tenant_id, card_id)` alone and expected a FK violation — but a
        bare two-column insert dies on some other column's NOT NULL
        first, so a table could have been refused for a reason having
        nothing to do with tenancy and counted as proof. That is exactly
        the failure the apply harness's `named=` guard exists to
        prevent, rebuilt by hand.

        So the halves are honest about their reach: the CATALOG half
        above is TOTAL by construction (every governed table, forever);
        this live half is REPRESENTATIVE, on `spine.work_orders` — the
        table that actually regressed and that the door exploited live —
        with a fully-formed row, so the only thing that can refuse it is
        the coherence key. Two-sided: the same row against its OWN
        tenant's card is admitted."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'coherence-probe', 'Coherence "
                "probe campus', true) ON CONFLICT DO NOTHING", (T2,))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T2,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triaged') RETURNING card_id", (T2,))
            foreign_card = str(cur.fetchone()[0])
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triaged') RETURNING card_id", (T1,))
            own_card = str(cur.fetchone()[0])

        insert = ("INSERT INTO spine.work_orders (tenant_id, card_id, "
                  "idempotency_key, packet_sha256) VALUES (%s, %s, %s, %s)")
        with self.assertRaises(
                psycopg.errors.ForeignKeyViolation,
                msg="a work order in T1 ATTACHED ITSELF to another "
                    "tenant's card — RI checks bypass RLS, and this is "
                    "the attach 0004 cured and 0040 re-created"):
            with self.conn.transaction():
                with self.conn.cursor() as w:
                    w.execute(insert, (T1, foreign_card,
                                       "coherence-probe:foreign", "sha"))
        # …and the same shape against its OWN card is ADMITTED, or the
        # refusal above proves nothing about tenancy.
        with self.conn.transaction():
            with self.conn.cursor() as w:
                w.execute(insert, (T1, own_card, "coherence-probe:own",
                                   "sha"))
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.work_orders WHERE "
                        "idempotency_key LIKE 'coherence-probe:%%'")
            self.assertEqual(cur.fetchone()[0], 1,
                             "exactly the OWN-tenant row should exist")
            cur.execute("DELETE FROM spine.work_orders WHERE "
                        "idempotency_key LIKE 'coherence-probe:%%'")


if __name__ == "__main__":
    unittest.main()
