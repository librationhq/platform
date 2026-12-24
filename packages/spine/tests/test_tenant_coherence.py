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

    def test_the_CARD_EDGE_COROLLARY_holds_through_the_MAPPING(self):
        """The card-edge case, which is where this law started —
        restated through the mapping so it is TRUE.

        **THIS TEST WAS THE SUPERSEDED NAME-KEYED LAW, AND IT INDICTED
        A LAWFUL DESIGN.** It required a column literally called
        `tenant_id`, so a composite `(org_id, card_id) ->
        cards(tenant_id, card_id)` — safe, correctly keyed — was
        refused. Its sibling above now asks which column is MAPPED onto
        the parent's tenancy, which is the question that was always
        meant. A superseded law left standing beside its successor is
        the one that gets loosened by whoever meets it next, so this
        keeps the card-specific claim and drops the name."""
        offenders = []
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT n.nspname || '.' || c.relname, con.conname, "
                "  (SELECT a.attnotnull FROM "
                "     unnest(con.conkey) WITH ORDINALITY k(att, ord) "
                "   JOIN unnest(con.confkey) WITH ORDINALITY "
                "        fk(att, ord) ON fk.ord = k.ord "
                "   JOIN pg_attribute fa ON fa.attrelid = con.confrelid "
                "                       AND fa.attnum = fk.att "
                "   JOIN pg_attribute a ON a.attrelid = con.conrelid "
                "                      AND a.attnum = k.att "
                "   WHERE fa.attname = 'tenant_id') AS tenancy_notnull "
                "FROM pg_constraint con "
                "JOIN pg_class c ON c.oid = con.conrelid "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "JOIN pg_class f ON f.oid = con.confrelid "
                "JOIN pg_namespace fn ON fn.oid = f.relnamespace "
                "WHERE con.contype = 'f' AND fn.nspname = 'spine' "
                "AND f.relname = 'cards'")
            rows = cur.fetchall()
            for where, conname, tenancy_notnull in rows:
                if not tenancy_notnull:
                    offenders.append((where, conname))
        self.assertEqual(
            offenders, [],
            f"a card edge does not map a NOT-NULL column onto "
            f"spine.cards.tenant_id: {offenders}")
        self.assertGreaterEqual(
            len(rows), 8,
            f"only {len(rows)} card edges found — the corollary is "
            "passing over an empty room")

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
                # **THE MAPPING, NOT THE NAME.** The previous statement
                # asked whether a column CALLED `tenant_id` appeared in
                # the key — so an FK mapping `(tenant_id, card_id)` onto
                # a parent's `(slot, card_id)` looked compliant and
                # attached across tenants live, and a lawful
                # `(org_id, card_id) -> cards(tenant_id, card_id)` was
                # indicted for a name it does not use. This finds the
                # POSITION of the referenced tenant column and asks
                # about the column mapped ONTO it.
                "  (SELECT a.attnotnull FROM "
                "     unnest(con.conkey) WITH ORDINALITY k(att, ord) "
                "   JOIN unnest(con.confkey) WITH ORDINALITY "
                "        fk(att, ord) ON fk.ord = k.ord "
                "   JOIN pg_attribute fa ON fa.attrelid = con.confrelid "
                "                       AND fa.attnum = fk.att "
                "   JOIN pg_attribute a ON a.attrelid = con.conrelid "
                "                      AND a.attnum = k.att "
                "   WHERE fa.attname = 'tenant_id') AS tenancy_notnull, "
                "  con.confmatchtype "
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
                 tenancy_notnull, matchtype) in cur.fetchall():
                where = f"{schema}.{table}.{conname} -> {fschema}.{ftable}"
                if tenancy_notnull is None:
                    offenders.append(
                        (where, cols, "the parent's tenant_id is not in "
                                      "the key at all"))
                elif not tenancy_notnull and matchtype != "f":
                    # MATCH FULL is all-or-nothing on NULL, so a
                    # nullable tenancy cannot switch the check off
                    # there. Saying "MATCH SIMPLE disables it" about a
                    # MATCH FULL constraint was a false reason — and a
                    # guard that indicts a lawful design with a false
                    # reason is one that gets loosened by whoever meets
                    # it next.
                    offenders.append(
                        (where, cols, "the column mapped onto the "
                                      "parent's tenant_id is NULLABLE — "
                                      "MATCH SIMPLE disables the whole "
                                      "constraint when it is NULL"))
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
        # **THE EXACT MEASURED COUNT, because "measured" was a claim
        # this docstring made and the number did not keep.** It
        # asserted 12 while the schema carried 31 — so a derivation
        # that lost two-thirds of its subjects passed, in the floor
        # added because a rider emptied a closure. A floor set far
        # below reality is the shape of the defect it guards against.
        #
        # Pinned exactly, like the access matrix's totals: a lawful
        # migration moves this number and says so in the same commit.
        self.assertEqual(
            governed, 89,
            f"the governed foreign-key count moved to {governed} (88 → 89 "
            "on 2026-12-23, for Phase 3 [P1] harm-risk paging triggers "
            "(0172): spine.harm_risk_episodes adds one tenancy-carrying "
            "composite edge (tenant_id, page_id) into spine.pages; its "
            "tenant_id→tenants edge is the registry's own and is not counted "
            "here. Before: 79 → 88 "
            "on 2026-12-22, for issue #3743 (Founder Ruling B3) "
            "0170_retention_policy_proposals: spine.retention_policy_proposals "
            "adds seven tenancy-carrying composite edges — six into "
            "spine.operators (proposed_by, proposed_operator_id, co_signed_by, "
            "co_signed_operator_id, decided_by, decided_operator_id) and one "
            "into spine.retention_policies (resulting_policy_id) — plus two "
            "expand-only composite edges on spine.retention_policies "
            "(co_signed_by into operators, proposal_id into "
            "retention_policy_proposals); its tenant_id→tenants edge is the "
            "registry's own and is not counted here. Before: 78 → 79 "
            "on 2026-12-22, measured for issue #1522's "
            "0166_counted_record_request_pages: spine.record_request_page_items "
            "adds one tenancy-carrying composite edge (tenant_id, page_id) "
            "into pages; its tenant_id→tenants edge is the registry's own and "
            "is not counted here, and it stores HMAC subject_id commitments "
            "only (zero raw request_id, preserving 0147 post-scrub "
            "unlinkability). Before: 77 → 78 "
            "on 2026-12-21, measured for issue #619's "
            "0165_operator_commands_have_finite_outcomes: "
            "spine.operator_command_windows adds one tenancy-carrying "
            "composite self-edge (tenant_id, previous_issue_until) → "
            "(tenant_id, issue_until) chaining forward-only intake epochs; "
            "its two tenant_id→tenants edges are the registry's own and are "
            "not counted here. Before: 69 → 77 "
            "on 2026-12-15, for Phase 3 P0 two_human_dual_control (0157): "
            "spine.dual_control_requests adds eight tenancy-carrying edges, "
            "four composite (tenant_id, …) into spine.operators(tenant_id, "
            "handle) (first_actor_ref, second_actor_ref, refused_by_ref, "
            "revoked_by_ref) and four composite (tenant_id, …) into "
            "spine.operators(tenant_id, operator_id) (first_operator_id, "
            "second_operator_id, refused_operator_id, revoked_operator_id); "
            "its tenant_id→tenants edge is the registry's own and is not "
            "counted here. Before: 67 → 69 "
            "on 2026-12-14 for issue #854's "
            "0156_institutional_retention_schedule: spine.retention_policies "
            "adds two tenancy-carrying composite edges into spine.operators — "
            "(tenant_id, established_by) and (tenant_id, superseded_by); its "
            "tenant_id→tenants edge is the registry's own and is not counted "
            "here. Before: 64 → 67 "
            "for Phase 3 [P1] serious_event_mode (0154): "
            "spine.serious_event_modes adds three tenancy-carrying edges, "
            "each composite (tenant_id, …) per the law — activated_by "
            "(tenant_id, activated_by) into operators, ended_by "
            "(tenant_id, ended_by) into operators, and supersedes_mode_id "
            "(tenant_id, supersedes_mode_id) into itself; its "
            "tenant_id→tenants edge is the registry's own and is not counted "
            "here. Before: 61 → 64 "
            "on 2026-11-30, measured on base 16bb818c and again on "
            "2026-12-01 on the merge of main 2045cc62, for issues "
            "#1041/#560's a_follow_up_names_the_seat_that_holds_it: "
            "spine.last_inch_holders adds three tenancy-carrying edges, each "
            "composite (tenant_id, …) per the law — the follow-up "
            "(tenant_id, task_id) into restore_reach_tasks, the holder "
            "(tenant_id, holder_ref) into operators, and the holding it "
            "replaced (tenant_id, from_holding) into itself; its "
            "tenant_id→tenants edge is the registry's own and is not counted "
            "here. Before: 59 → 61 on 2026-11-25, measured for issue #528's "
            "anyone_can_ask_a_named_human: spine.record_requests adds two "
            "tenancy-carrying edges into itself, each composite (tenant_id, "
            "…) per the law — the fold (tenant_id, folded_into) and the "
            "flood mark (tenant_id, flood_of); its tenant_id→tenants edge is "
            "the registry's own and is not counted here. Before: 58 → 59 "
            "for REG-1's planned 0137: operator_roles adds its one composite "
            "(tenant_id,handle) edge to operators. Before: 55 → 58 "
            "on 2026-10-27, measured for PG-2: three tenancy-carrying "
            "edges, each composite (tenant_id, …) per the law — "
            "spine.page_deliveries→pages (tenant_id, page_id), "
            "→oncall_roster (tenant_id, roster_revision, backup_slot), and "
            "spine.page_manual_fallbacks→page_deliveries (tenant_id, "
            "page_id). Its two tenant_id→tenants edges are the registry's "
            "own and are not counted here. Before: 53 → 55 "
            "on 2026-10-25, measured by maker 6630: PG-1's two "
            "tenancy-carrying edges, each composite (tenant_id, …) per the "
            "law — spine.page_delivery_attempts→pages (tenant_id, page_id) "
            "and →oncall_roster (tenant_id, roster_revision, slot). Its two "
            "tenant_id→tenants edges are the registry's own and are not "
            "counted here. Before: 50 → 53 "
            "on 2026-09-30, measured by maker 4718: 0128's ride-back ask "
            "added THREE tenancy-carrying edges, each composite (tenant_id, "
            "…) per the law — spine.ride_back_asks→cards (tenant_id, "
            "card_id), →reports (tenant_id, report_id) and →approvals "
            "(tenant_id, approval_id). Its fourth FK, tenant_id→tenants, is "
            "the registry's own edge and is not counted here. Before: 35 → 50 "
            "on 2026-09-29: 0127's governed emergency handoff added FIFTEEN "
            "tenancy-carrying edges, every one composite (tenant_id, …) per "
            "the law: emergency_handoff_artifacts→itself (replaces), "
            "→operators twice (ratifier, owner) and →graph_releases; "
            "emergency_handoff_heads→artifacts; emergency_handoff_revocations"
            "→artifacts twice (artifact, replacement) and →operators "
            "(revoker); emergency_handoffs→cards, →artifacts, →operators "
            "(owner) and →pages (`eh_episode_page_fkey`); "
            "emergency_handoff_attempts→emergency_handoffs; "
            "emergency_handoff_outbox→attempts; emergency_handoff_permits"
            "→attempts. Its other nine FKs are not counted here: seven "
            "tenant_id→tenants edges, one per new tenant-scoped table (the "
            "registry is the law's one exception), and two settings_version "
            "edges into the GLOBAL spine.emergency_handoff_settings, which "
            "has no tenant_id (0103's reason: an edge INTO a table with no "
            "tenant_id is not a tenancy-carrying edge). Before: 33 → 35 "
            "on 2026-09-15: 0124's `spine.ai_prose` added TWO tenancy-carrying "
            "edges — composite (tenant_id, card_id) into `spine.cards`, the "
            "ANCESTOR report's card rather than the run's, and composite "
            "(tenant_id, run_id) into `spine.ai_runs`, the run whose paraphrase "
            "the row holds. The second is composite BECAUSE THIS FILE REFUSED "
            "IT SINGLE-COLUMN: 0124 first shipped `run_id uuid PRIMARY KEY "
            "REFERENCES spine.ai_runs (run_id)` — the exact shape 0004 was "
            "written to destroy — and no derived test set reached this census, "
            "so the whole oracle is what caught it. The cure is in the "
            "migration, not in this number: `ai_runs_tenant_run_key UNIQUE "
            "(tenant_id, run_id)` is added for the composite edge to resolve "
            "against, and `run_id` stays the primary key. Was 33 since "
            "2026-08-28: 0120's pages→cards edge, composite (tenant_id, "
            "card_id) per the law — the page lane's tenancy-carrying FK; an "
            "escalation-task page seals beside its card, a fold-quarantine "
            "page carries NULL and the composite edge ignores it. Was "
            "32 since 2026-08-12: 0091's restore_reach_tasks→notices edge, "
            "composite (tenant_id, notice_id) per the law — the restore-reach "
            "slate's tenancy-carrying FK. Before: "
            "31 again since 2026-08-07 (0070 dropped deliveries; the incumbent "
            "delivery_projections→notices edge was ALWAYS counted). Was 32: 0069's deliveries→notices edge, composite "
            "(tenant_id, notice_id) per the law. Before: 31, measured 2026-08-04 · 0048 added an edge and 0049 withdrew the table that carried it; §5.4's assignment lives on 0007's assignment_states, whose edges were always counted here). If a migration added or removed "
            "an edge into a tenant-scoped table, confirm the law above "
            "still covers it and move this number with the reason. If "
            "it DROPPED sharply, the derivation broke and the law above "
            "is passing over an emptier room than it thinks.")

    def test_NEW_FKs_in_both_tenant_schemas_BIND_under_REPLICA(self):
        """F-B1's installed recheck keeps automatic hardening operational.

        Fresh valid cards and complete target rows isolate the composite FK;
        the lawful insert and named negative are both real replica-mode writes.
        All test DDL/data rolls back; existing complete catalog census remains.
        """
        other = '00000000-0000-4000-8000-00000000f721'
        own_card = '00000000-0000-4000-8000-00000000f722'
        other_card = '00000000-0000-4000-8000-00000000f723'
        with self.conn.transaction(force_rollback=True), self.conn.cursor() as cur:
            # Build BOTH keys before card DML queues RI events on their parent:
            # the installed DDL callback must ALTER that parent's new triggers.
            for schema in ('spine', 'intake_meta'):
                with self.subTest(schema=schema):
                    # Identifiers come from the fixed tuple above, not a caller.
                    cur.execute(f'CREATE TABLE {schema}.bootstrap_new_fk ('
                                'tenant_id uuid NOT NULL,card_id uuid NOT NULL, '
                                'CONSTRAINT bootstrap_new_fk_binding FOREIGN KEY(tenant_id,card_id) '
                                'REFERENCES spine.cards(tenant_id,card_id))')
                    cur.execute('SELECT t.tgenabled FROM pg_catalog.pg_trigger t '
                                'WHERE t.tgrelid=%s::regclass AND t.tgisinternal',
                                (schema + '.bootstrap_new_fk',))
                    self.assertEqual(sorted(row[0] for row in cur.fetchall()), ['A', 'A'])
            cur.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                        "VALUES(%s,'new-ri-probe','Fictional New RI Probe',true)", (other,))
            cur.execute('INSERT INTO spine.cards(tenant_id,card_id) VALUES(%s,%s),(%s,%s)',
                        (T1, own_card, other, other_card))
            for schema in ('spine', 'intake_meta'):
                with self.subTest(schema=schema):
                    cur.execute('SET LOCAL session_replication_role=replica')
                    cur.execute(f'INSERT INTO {schema}.bootstrap_new_fk VALUES(%s,%s)', (T1, own_card))
                    self.assertEqual(cur.rowcount, 1)
                    with self.assertRaises(psycopg.errors.ForeignKeyViolation) as caught, \
                            self.conn.transaction(force_rollback=True):
                        cur.execute(f'INSERT INTO {schema}.bootstrap_new_fk VALUES(%s,%s)', (T1, other_card))
                    self.assertEqual(caught.exception.sqlstate, '23503')
                    self.assertEqual(caught.exception.diag.constraint_name, 'bootstrap_new_fk_binding')
                    cur.execute(f'SELECT count(*) FROM {schema}.bootstrap_new_fk')
                    self.assertEqual(cur.fetchone()[0], 1)
                    cur.execute('SET LOCAL session_replication_role=origin')
            cur.execute("SELECT t.oid FROM pg_catalog.pg_trigger t JOIN pg_catalog.pg_class c ON c.oid=t.tgrelid "
                        "JOIN pg_catalog.pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname NOT LIKE 'pg\\_%' "
                        "AND n.nspname<>'information_schema' AND t.tgisinternal AND t.tgenabled<>'A' "
                        "AND EXISTS(SELECT 1 FROM pg_catalog.pg_attribute a WHERE a.attrelid=c.oid "
                        "AND a.attname='tenant_id' AND NOT a.attisdropped)")
            self.assertEqual(cur.fetchall(), [], 'new FK reopened the derived RI domain')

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
                "SELECT n.nspname || '.' || c.relname, tg.tgname, "
                "       tg.tgenabled "
                "FROM pg_trigger tg "
                "JOIN pg_class c ON c.oid = tg.tgrelid "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                # **THE SAME PREDICATE THE LAW USES.** This said
                # `nspname = 'spine'` while the law it guards said
                # "every tenant-scoped table" — so a rider hardened
                # nothing in `intake_meta`, this reported zero soft
                # triggers while two existed, and replica mode put a T1
                # row on a T2 card. A derived law behind a
                # schema-scoped witness is the same defect one level up.
                "WHERE n.nspname NOT LIKE 'pg\\_%' "
                "AND n.nspname <> 'information_schema' "
                "AND tg.tgisinternal "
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
        # Exact, and for a sharper reason than the other floor: the
        # old `>= 20` sat BELOW the 30 that `0035`'s three-table
        # enumeration produces — so a witness re-enumerated back to
        # exactly the pre-cure list would have passed the floor added
        # to make that visible.
        self.assertEqual(
            len(triggers), 676,
            f"the internal RI trigger count moved to {len(triggers)} "
            "(668 → 676 on 2026-12-23 for Phase 3 [P1] harm-risk paging "
            "triggers (0172): two FKs ×4 = +8 — harm_risk_episodes→tenants "
            "and its composite (tenant_id, page_id) edge into pages, each RI "
            "ENABLE ALWAYS like all. Before: 628 → 668 on 2026-12-22 for "
            "issue #3743 (Founder Ruling B3) "
            "0170_retention_policy_proposals: ten FKs ×4 = +40 — "
            "retention_policy_proposals→tenants, six composite edges into "
            "spine.operators, one composite edge into retention_policies, and "
            "two composite edges added to retention_policies (co_signed_by→"
            "operators, proposal_id→retention_policy_proposals), each RI "
            "ENABLE ALWAYS like all. Before: 624 → 628 on 2026-12-22, "
            "measured for issues #486/#812's "
            "0167_carrier_message_idempotency: one FK, "
            "intake_meta.carrier_message_receipts→spine.tenants, ×4 = +4, "
            "each RI ENABLE ALWAYS like all; governed composite FKs stay at "
            "79. Before: 616 → 624 on 2026-12-22, measured for issue #1522's "
            "0166_counted_record_request_pages: two FKs ×4 = +8 — "
            "record_request_page_items→tenants and its composite edge into "
            "pages, each RI ENABLE ALWAYS like all. Before: "
            "604 → 616 on 2026-12-21, measured for issue #619's "
            "0165_operator_commands_have_finite_outcomes: three FKs ×4 = +12 "
            "— operator_command_windows→tenants, operator_command_windows→"
            "operator_command_windows, and operator_commands→tenants, each "
            "RI ENABLE ALWAYS like all. Before: 600 → 604 on 2026-12-16, "
            "measured for issue #1180's "
            "0164_freeze_switch_stale_situation: one FK, "
            "send_freeze_reason_reviews→tenants, ×4 = +4, each RI ENABLE "
            "ALWAYS like all; episode_id is validated by ENABLE ALWAYS "
            "BEFORE INSERT trigger so send_freeze_episodes carries no "
            "inbound FK blocking 0083's no-truncate trigger. Before: "
            "564 → 600 on 2026-12-15 for Phase 3 P0 two_human_dual_control "
            "(0157): nine FKs ×4 = +36 — dual_control_requests→tenants and "
            "its eight composite edges into spine.operators (four handles + "
            "four operator_ids for first, second, refused, revoked), each RI "
            "ENABLE ALWAYS like all. Before: 552 → 564 on 2026-12-14 for issue #854's "
            "0156_institutional_retention_schedule: three FKs ×4 = +12 — "
            "retention_policies→tenants and its two composite edges into "
            "operators (established_by, superseded_by), each RI ENABLE ALWAYS "
            "like all. Before: 536 → 552 for Phase 3 [P1] serious_event_mode (0154): four "
            "FKs ×4 = +16 — serious_event_modes→tenants and its three "
            "composite edges (activated_by→operators, ended_by→operators, "
            "supersedes_mode_id→serious_event_modes), each RI ENABLE ALWAYS "
            "like all. Before: 520 → 536 on 2026-12-01, measured on the merge of main "
            "2045cc62 for issues #1041/#560's "
            "a_follow_up_names_the_seat_that_holds_it: four FKs ×4 = +16 — "
            "last_inch_holders→tenants and its three composite edges (the "
            "follow-up, the holder's seat, the holding it replaced), each RI "
            "ENABLE ALWAYS like all. Before: "
            "516 → 520 on 2026-11-30, measured for issue #504 slice 1.1's "
            "a_member_signs_in_with_a_code: one FK, member_sign_ins→tenants, "
            "×4 = +4, each RI ENABLE ALWAYS like all; its contact_id is a "
            "plain uuid, never a foreign key. Before: "
            "512 → 516 on 2026-11-26, measured for issue #602's "
            "a_signed_out_session_stays_ended: one FK, "
            "operator_session_ends→tenants, ×4 = +4, each RI ENABLE ALWAYS "
            "like all; the governed-edge count does not move. Before: "
            "500 → 512 on 2026-11-25, measured for issue #528's "
            "anyone_can_ask_a_named_human: three FKs ×4 = +12 — "
            "record_requests→tenants and its two composite edges into "
            "itself (the fold and the flood mark), each RI ENABLE ALWAYS like "
            "all. Before: 496 → 500 on 2026-11-22, measured for issue #634's 0142: one "
            "FK, appeal_clocks→tenants, ×4 = +4, each RI ENABLE ALWAYS like "
            "all; the appeal clock carries no FK into spine.appeals. Before: "
            "492 → 496 for REG-1's planned 0137: one composite operator_roles "
            "FK into operators adds four RI triggers. Before: 472 → 492 "
            "on 2026-10-27, measured for PG-2: five FKs "
            "(page_deliveries→tenants, →pages, →oncall_roster; "
            "page_manual_fallbacks→tenants, →page_deliveries) ×4 each = "
            "+20, each RI ENABLE ALWAYS like all. Before: "
            "456 → 472 on 2026-10-25, measured by maker 6622: PG-1's "
            "four FKs (oncall_roster→tenants; page_delivery_attempts→"
            "tenants, →pages, →oncall_roster) ×4 each = +16, each RI "
            "ENABLE ALWAYS like all. Before: "
            "440 → 456 on 2026-09-30, measured by maker 4718: 0128's "
            "spine.ride_back_asks added FOUR FKs, every one into a "
            "tenant-scoped table — tenant_id→tenants and the three composite "
            "edges into cards, reports and approvals that move the "
            "governed-edge pin 50 → 53 — ×4 each = +16, each RI ENABLE "
            "ALWAYS like all. Before: "
            "348 → 440 on 2026-09-29: 0127's governed emergency handoff "
            "added TWENTY-FOUR FKs from its seven new tenant-scoped tables. "
            "Twenty-two reach tenant-scoped tables, ×4 each = +88 — seven "
            "tenant_id→tenants, one per table (emergency_handoff_artifacts, "
            "_heads, _revocations, emergency_handoffs, _attempts, _outbox, "
            "_permits), and the fifteen composite (tenant_id, …) edges that "
            "move the governed-edge pin 35 → 50 — each RI ENABLE ALWAYS like "
            "all. Two — artifacts' and permits' settings_version→"
            "spine.emergency_handoff_settings(version) — add +2 each = +4, "
            "and not +4 each, for 0103's reason: the settings table is GLOBAL "
            "with no tenant_id, so only the REFERENCING side's two RI triggers "
            "are in this census. 88 + 4 = 92. Before: "
            "336 → 348 on 2026-09-15: 0124's `spine.ai_prose` added THREE "
            "FKs ×4 — tenant_id→tenants, the composite (tenant_id, card_id)"
            "→cards, and the composite (tenant_id, run_id)→ai_runs, each RI "
            "ENABLE ALWAYS like all. The third is composite because "
            "`test_EVERY_FK_INTO_A_TENANT_SCOPED_TABLE_CARRIES_TENANCY` above "
            "refused the single-column edge 0124 first shipped, and the "
            "migration carries the matching parent key it resolves against. "
            "Was 336 since "
            "2026-08-28: 0120's page lane added THREE FKs ×4 "
            "— oncall_contacts→tenants, pages→tenants, and the composite "
            "pages→(tenant,card)s governed edge, each RI ENABLE ALWAYS "
            "like all. Before: "
            "322 → 324 on 2026-08-17: 0103's notices_template_fkey — the "
            "notice's (template_release, template_id) edge into the "
            "INSERT-only template store, D-086 piece 1, so a sealed selection "
            "stays resolvable forever. +2 and not +4 because only the "
            "REFERENCING side carries a tenant_id: spine.notice_templates is "
            "a GLOBAL release table with none, so its two RI triggers are "
            "outside this census. The governed-edge pin held at 32 for the "
            "same reason — an edge INTO a table with no tenant_id is not a "
            "tenancy-carrying edge. Before: "
            "318 → 322 on 2026-08-12: 0092's spine.operators FK→tenants "
            "added +4 — the seat's witnessed-name directory, one tenant FK, "
            "its RI ENABLE ALWAYS like all; the governed-edge pin held at 32 "
            "because a single-column FK to the tenants table is not a "
            "composite tenant-carrier edge. Before: "
            "314 → 318 on 2026-08-12: 0091's restore_reach_tasks "
            "FK→(tenant,notice)s added +4 — the restore-reach task's "
            "tenancy-carrying edge, its RI ENABLE ALWAYS like all. Before: "
            "310 → 314 on 2026-08-08: 0081's channel_suppressions FK→tenants "
            "added +4 — Q-37's one tenant FK, its RI ENABLE ALWAYS like all. "
            "Before: 318 → 310 on 2026-08-07: 0070 DROPPED spine.deliveries (its 2 FKs "
            "×4 = −8) into the ratified incumbent. Before: 306 → 318: 0069 added THREE FKs ×4 internal "
            "triggers — member_contacts→tenants, deliveries→tenants, "
            "deliveries→(tenant,notice)s. Before: 302 → 306: 0067's tenant_send_freeze FK→tenants "
            "added +4 — the registry exception for tenancy, its RI ENABLE "
            "ALWAYS like all. Before that: 298 → 302 on 2026-08-04: 0050's memberships mirror "
            "added +4 for its one tenant FK. 298 was itself 0048's +8 "
            "going back out with 0049's DROP. A door caught the "
            "previous wording asserting 302 while saying \"was 302 … "
            "adds +4\" — the movement record was overwritten, and in a "
            "repo whose discipline is measure-then-write that is the "
            "defect the pin exists to prevent.) A migration that adds a "
            "foreign key to a tenant-scoped table moves this; a "
            "derivation that narrows back to a named list drops it far, "
            "which is exactly what this number exists to show.")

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
