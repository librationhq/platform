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

    def test_ANY_FK_ON_card_id_CARRIES_TENANCY_AND_TENANCY_IS_NOT_NULL(self):
        """**TWO ESCAPES A RIDER EXPLOITED LIVE, both outside the
        previous law's reach.**

        ① *Transitive.* `leaf.card_id → hub.card_id`, where `hub`
        carries the composite key. The leaf holds a `card_id`, an FK on
        it, and no `tenant_id` — so it references nothing named
        `cards` and neither branch of the governed set saw it. The
        cross-tenant attach succeeded. **And renaming that column to
        `parent_card` escaped even the law written for it** — a third
        rider did exactly that and attached a T1 row to a T2 card with
        all four of these tests green. The governed set is now REACHED
        from `spine.cards` by recursive closure, so no name and no
        depth matters.

        ② *Nullable tenancy.* A textbook composite
        `FOREIGN KEY (tenant_id, card_id) REFERENCES spine.cards`, with
        `tenant_id` NULLABLE. The column list matches, so the previous
        law blessed it — and MATCH SIMPLE switches the whole constraint
        OFF when any column is NULL. The attach succeeded.

        Both dissolve under one law stated at the right level: **any
        foreign key that constrains a `card_id` must constrain a
        `tenant_id` beside it, and that column must be NOT NULL.** It
        does not care what the FK points at, so a hub, a leaf, or a
        table invented next year is covered the same way — and a
        composite key whose tenancy can go NULL is not a composite key,
        it is a single-column key with extra ceremony.

        **THE LAW IS ABOUT TENANCY, NOT ABOUT EVERY KEY COLUMN — and
        running it is what taught me the difference.** My first
        statement demanded NOT NULL on the whole key and immediately
        indicted three existing tables, `spine.dek_registry` among
        them. Its `card_id` is nullable BY DESIGN (0007's NULL-card
        slice: a key envelope can exist before any card does), and a
        NULL `card_id` is not a hole — it means the row is attached to
        no card, so there is nothing to attach across a tenant. A NULL
        `tenant_id` beside a REAL `card_id` is the hole, because that
        is the one MATCH SIMPLE switches off while a card is genuinely
        referenced. A guard that indicts a lawful design is a guard
        that will be loosened by whoever meets it next."""
        offenders = []
        with self.conn.cursor() as cur:
            # **THE GOVERNED SET IS REACHED FROM `spine.cards`, NOT
            # MATCHED BY A COLUMN NAME.** The previous law selected FKs
            # whose key contained a column CALLED `card_id`; a rider
            # renamed it to `parent_card`, planted a lawful hub, and
            # attached a T1 row to a T2 card while all four tests
            # stayed green. Its docstring had claimed the law "does not
            # care what the FK points at" — it cared entirely what the
            # column was called. **The alphabet was narrowed and the
            # class was not**, which is this slice's own sentence,
            # turned on its own guard.
            #
            # So: a recursive closure. `spine.cards.card_id` is
            # card-identifying; any column with a foreign key into a
            # card-identifying column becomes card-identifying too.
            # Names are irrelevant, depth is irrelevant, and a table
            # invented next year is covered by construction.
            cur.execute(
                "WITH RECURSIVE identifying(relid, attnum) AS ( "
                "  SELECT c.oid, a.attnum FROM pg_class c "
                "    JOIN pg_namespace n ON n.oid = c.relnamespace "
                "    JOIN pg_attribute a ON a.attrelid = c.oid "
                "  WHERE n.nspname = 'spine' AND c.relname = 'cards' "
                "    AND a.attname = 'card_id' "
                "  UNION "
                "  SELECT con.conrelid, k.att "
                "  FROM pg_constraint con "
                "  JOIN unnest(con.conkey) WITH ORDINALITY k(att, ord) "
                "    ON true "
                "  JOIN unnest(con.confkey) WITH ORDINALITY f(att, ord) "
                "    ON f.ord = k.ord "
                "  JOIN identifying i ON i.relid = con.confrelid "
                "                    AND i.attnum = f.att "
                "  WHERE con.contype = 'f') "
                "SELECT n.nspname, c.relname, con.conname, "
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
                "WHERE con.contype = 'f' "
                "AND n.nspname NOT LIKE 'pg\\_%' "
                "AND n.nspname <> 'information_schema' "
                "AND EXISTS (SELECT 1 FROM identifying i "
                "  JOIN unnest(con.confkey) f(att) ON f.att = i.attnum "
                "  WHERE i.relid = con.confrelid)")
            for schema, table, conname, cols, tenancy_notnull in cur.fetchall():
                if "tenant_id" not in cols:
                    offenders.append(
                        (f"{schema}.{table}", conname, cols,
                         "no tenancy in the key"))
                elif not tenancy_notnull:
                    offenders.append(
                        (f"{schema}.{table}", conname, cols,
                         "tenancy in the key is NULLABLE — MATCH SIMPLE "
                         "disables the constraint on NULL"))
        self.assertEqual(
            offenders, [],
            "a foreign key constrains a card_id without NOT-NULL "
            f"tenancy beside it: {offenders}. RI checks bypass RLS by "
            "design, so these admit a cross-tenant attach — whether the "
            "key points at spine.cards or at something that does.")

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
