# THE IMMUTABLE-AT-REST CLASS, WITNESSED AS A CLASS — AND THE `ENABLE
# ALWAYS` LEG, WITNESSED FOR THE FIRST TIME.
#
# **WHY THIS FILE EXISTS: MEASURED, NOT ASSUMED (the .sql sweep, C4-4,
# 2026-08-14).** Three Python mutation sweeps had run 480+ mutations and
# closed on one honest boundary: the guards their method structurally
# could not reach are the guards whose subject is a MIGRATION. So this
# sweep mutated the SCHEMA — neuter the object in a migration, rebuild
# the database from zero, run every claimant — and the immutability
# family came back GREEN in two directions at once:
#
#   · **BATCH1 (2026-08-14):** twenty-four schema objects neutered in ONE
#     tree — `card_merkle`, `checkpoints`, `anchor_supersessions`,
#     `pipeline_claims`, `routing_records`, `graph_releases`,
#     `derivation_rules`, `releases`, `taxonomy_vocab`, `ontology_types`,
#     `verification_map`, `verification_params` narrowed to refuse
#     nothing but TRUNCATE; `spine.events`, `approvals`,
#     `impact_snapshots`, `event_literals`, `ai_runs`, `taxonomy_leaves`,
#     `graph_nodes`, `graph_edges` narrowed to permit TRUNCATE; and the
#     DELETE/TRUNCATE guards on `member_contacts` and
#     `delivery_projections` switched off with `WHEN (false)`. Every
#     trigger kept its NAME and its `ENABLE ALWAYS` flag, so a
#     catalog-name check could not tell. `npm`-equivalent full oracle —
#     `check_pins` + all 1266 tests across six shards + the live apply
#     harness with its two-tenant anti-witness — returned **GREEN**.
#
#   · **REPLICA2 (2026-08-14):** twelve triggers whose ORDINARY-mode
#     behaviour IS witnessed (`impact_snapshots`, `approvals`,
#     `event_literals`, `ai_runs`, `delivery_moves_are_lawful`,
#     `delivery_projections_no_delete`, `memberships`,
#     `declared_dependencies`, `work_orders_manual_entry_one_way`,
#     `channel_suppressions_supersede_only`,
#     `member_contacts_supersede_only`, `member_contacts_born_present`)
#     downgraded from `ENABLE ALWAYS` to plain `ENABLE`. Full oracle
#     **GREEN**. `ENABLE ALWAYS` exists for exactly one reason — door
#     F-2's finding that a default-enabled trigger is SILENTLY SKIPPED
#     under `session_replication_role = replica`, a no-DDL superuser
#     edit path — and nothing in the repo proved the flag was still on
#     anywhere except the three graph triggers.
#
# WHAT A FALSE GUARD HERE COSTS: `spine.events` IS the record, and
# `card_merkle` is the per-card leaf index a proof export is checked
# against. A forged leaf swapped at rest, an anchor re-pointed in
# `checkpoints`, a `routing_records` row rewritten to say a report went
# somewhere it did not — each makes the proof a story rather than a
# proof, and each passed the whole gate.
#
# THE SHAPE, AND WHY IT IS NOT A LIST. `test_tenant_coherence.py`'s
# lesson, applied one law over: *a guard that enumerates the tables it
# knows cannot see a table it has never heard of.* So the class is
# DERIVED from `pg_trigger` — every table carrying a trigger whose
# function is the house refusal — and a table joined to the class next
# year is witnessed the day its migration lands.
#
# TWO MEASUREMENTS THAT SHAPED THE PROBES, both taken on PostgreSQL 18.4
# before a line of this file was written. **THAT VERSION IS A DATE-STAMP,
# NOT A STATEMENT ABOUT THE ENGINE THESE RUN ON (the re-door's .sql-sweep
# F9, 2026-08-21):** `db_util.IMAGE` is `pgvector/pgvector:pg18`, a
# FLOATING tag — the same line pulls 18.6 today. Both measurements are
# about SQL semantics that do not move inside a major version, so the
# probes stand; the number below records when they were taken, and a
# reader who needs today's engine asks the container.
#   1. A bare `TRUNCATE` on ~~nine of these twenty~~ **ELEVEN of these
#      TWENTY-THREE** tables (corrected 2026-08-21, the same finding: the
#      count was wrong when written and the class has grown since) is
#      refused by *"cannot truncate a table referenced in a foreign key
#      constraint"* — the FK answers BEFORE the BEFORE-TRUNCATE trigger
#      fires. Derived from the migrations' own cross-table `REFERENCES`
#      clauses: approvals · checkpoints · derivation_rules ·
#      event_literals · events · graph_nodes · graph_releases ·
#      notice_templates · ontology_types · releases · taxonomy_leaves.
#      `spine.events` is one of them. A witness written on bare TRUNCATE
#      would therefore pass on those eleven WITHOUT the trigger existing
#      at all: door F-1's empty witness, exactly. So every TRUNCATE probe
#      here is `TRUNCATE … CASCADE`, which the FK cannot answer, and every
#      refusal is checked BY NAME against the function's own words. (The
#      count moves with `INSERT_ONLY_TABLES`; what does not move is that
#      SOME of the class is FK-shielded, which is the whole reason for
#      CASCADE.)
#   2. A statement-level BEFORE trigger fires on an EMPTY table, so the
#      UPDATE/DELETE/TRUNCATE probes need no fixture rows. The two
#      ROW-level guards (`member_contacts_no_delete`,
#      `delivery_projections_no_delete`) do, and get one.
# ── WHAT THIS SWEEP MEASURED AND DID **NOT** CURE, NAMED SO SILENCE IS
#    NEVER READ AS A PASS ─────────────────────────────────────────────
# Six CHECK vocabularies were widened by one invented word, the database
# rebuilt from zero, and the full oracle came back GREEN — so nothing in
# the repo refereed them: `reports.shield_level`, `outbox.state`,
# `pipeline_claims.epistemic`, `events.actor_type`,
# `report_media.scan_state`, `appeals.state`. They are NOT cured here and
# the reason is written rather than implied: each is stated ONCE, in the
# schema alone. The cure that worked for `source_channel` (0100),
# `verification_tier` and `ai_runs.step` is a TOTALITY guard across the
# homes a vocabulary lives in, and a totality guard over ONE home is a
# tautology — it would compare the catalog to itself and print "proven".
# What is true of all six is that widening a CHECK's `IN (…)` list is a
# WEAKENING WITH NO SPELLING: `test_migrations`' L6 tripwire enumerates
# ~~twenty-one~~ **TWENTY** shapes (corrected 2026-08-21, the re-door's
# .sql-sweep F6 — count `_WEAKENING`'s top-level alternatives; it was
# nineteen when this was written and two rulings have added to it since,
# so the number moves and the pattern is the source), and every one of
# them was verified to RED on 2026-08-14, but neither an edit to an inline
# CHECK nor an `ADD CONSTRAINT` carries any of them. That is a gap in the
# class, not
# in these six rows, and closing it is a ruling about what a reviewer
# owes a vocabulary change — not a test this file may invent.
#
import json
import pathlib
import re
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from db import apply_harness  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402

T1 = db_util.TENANT

#: The house refusal functions. NOT the tables — the tables are derived.
#: `forbid_event_mutation` is 0002's, written for `spine.events` alone;
#: `forbid_release_mutation` is 0005's, which every later migration
#: reused rather than writing a second one.
_INSERT_ONLY_FNS = ("forbid_release_mutation", "forbid_event_mutation")

#: The per-person-record refusals (0069–0072): a delivery row and a
#: contact belief are not INSERT-only — they move by lawful UPDATE — but
#: they are never DELETED and never TRUNCATED.
_KEPT_FOREVER_FNS = ("a_per_person_record_is_kept",
                     "a_contact_belief_is_not_deleted")

#: The staged-event keeper (0131, STAGING-1, 2026-10-12). Neither class
#: above fits, and neither grows: a staged row is not INSERT-only — it
#: admits ONE write, the fold's flip of `folded` false → true — and unlike
#: the per-person records it refuses every other UPDATE as well as DELETE
#: and TRUNCATE. Its row-level refusal needs a staged row to fire on, which
#: the INSERT-only probes (identity UPDATEs over whatever rows exist) do
#: not stage.
_KEPT_STAGED_FNS = ("a_staged_event_is_kept",)

#: The floor under every count below. These exist so a query that
#: silently returns nothing cannot read as "the law holds everywhere":
#: the sweep measured 20 and 51 on 2026-08-14, and these are set BELOW
#: the measurement so a lawful addition does not red the gate while a
#: broken extraction does.
#:
#: **THEY ARE NO LONGER THE GUARD — RE-GRADED, NOT DELETED (the re-door's
#: WAVE-2 F1, 2026-08-21).** A floor over a DERIVED class is a floor over
#: a set whose membership is exactly what an attacker edits. The re-door
#: measured the slack: the class is **23 tables / 55 non-internal
#: triggers** on main while these read 18 and 45, so `card_merkle_insert_only`
#: and `checkpoints_insert_only` — this file's own gravest pair — could
#: be DROPPED OUTRIGHT and every assertion here still passed, because a
#: shorter list is still `>= 18`. The set pins below are the guard now;
#: these two stay exactly as written, beside them, because a count that
#: collapses to zero is a DIFFERENT failure (a broken extraction) from a
#: named member going missing, and the message for each should say which
#: one happened.
_MIN_INSERT_ONLY_TABLES = 18
_MIN_TRIGGERS = 45

#: **THE CLASS, PINNED BY NAME.** Derived membership is what makes this
#: file see a table nobody told it about; a derived membership with no
#: pin is also what let two of them vanish unremarked. Both are kept: the
#: class is still DERIVED from `pg_trigger` at run time (so a table
#: joined next year is probed the day its migration lands) and the
#: derivation is then held against this list (so a table LEAVING is an
#: event with a name). Measured against a scratch apply of the whole
#: corpus on 2026-08-21, at 4d41ebc.
#:
#: Declare a new insert-only table in INSERT_ONLY_TABLES in a standalone
#: migration probe. The baseline set here remains protected, and a later
#: change to a standalone declaration follows the probe's ownership rule.
#: 2026-10-25 (maker 6622, PG-1): `spine.oncall_roster` joins — the on-call
#: roster is append-only by revision, by the house refusal function.
#: 2026-10-27 (PG-2): `spine.page_manual_fallbacks` joins — one manual-path
#: record per page, insert-only by the house refusal function.
INSERT_ONLY_TABLES = frozenset({
    "spine.ai_model_prices", "spine.ai_model_routing", "spine.ai_runs",
    "spine.anchor_supersessions", "spine.approvals", "spine.card_merkle",
    "spine.checkpoints", "spine.derivation_rules", "spine.event_literals",
    "spine.events", "spine.graph_edges", "spine.graph_nodes",
    "spine.graph_releases", "spine.impact_snapshots",
    "spine.notice_templates", "spine.oncall_roster", "spine.ontology_types",
    "spine.page_manual_fallbacks",
    "spine.pipeline_claims",
    "spine.releases", "spine.routing_records", "spine.taxonomy_leaves",
    "spine.taxonomy_vocab", "spine.verification_map",
    "spine.verification_params",
})

_ENABLE_ALWAYS = re.compile(
    r"ALTER\s+TABLE\s+(?:IF\s+EXISTS\s+)?([A-Za-z_0-9.]+)\s+"
    r"ENABLE\s+ALWAYS\s+TRIGGER\s+([A-Za-z_0-9]+)", re.IGNORECASE)


def _census_the_migrations_declare() -> set[tuple[str, str]]:
    """Every `(table, trigger)` the corpus itself says is `ENABLE ALWAYS`.

    **THE OTHER HALF OF F1, AND IT IS NOT RESTATEMENT.** A census pinned
    by a NUMBER cannot tell "one trigger dropped" from "one trigger
    dropped and another added"; a census pinned by a LIST retyped here
    would be this file agreeing with a copy of itself. So the expected
    set is read from the MIGRATIONS' OWN TEXT and the actual set from the
    LIVE CATALOG after they are applied — two independent sources, and a
    `DROP TRIGGER` that leaves its `ENABLE ALWAYS` statement upstream
    (the only way the corpus can drop one) makes them disagree BY NAME.

    Comments are stripped by `sqltext.strip_comments` — `test_migrations`'
    own reading (its F4 anchor legs), and for its reason: a scanner knows
    a comment from a `--` inside a string literal, and every one of these
    migrations describes shapes in prose it does not perform.

    **THE FOUR `EXECUTE format(...)` LOOPS ARE NOT MISSED, AND THAT IS
    MEASURED, NOT HOPED.** 0034, 0035, 0046 and 0047 re-enable whatever
    their own catalog query returns, so they contribute no literal pair —
    and the two sets come out EQUAL anyway (55 = 55), which is the proof
    that every trigger those loops touch also has a literal statement
    somewhere. The day that stops being true this function is what says
    so, rather than a silent under-count.
    """
    declared: set[tuple[str, str]] = set()
    for mig in sorted(
            (pathlib.Path(__file__).resolve().parents[3]
             / "db/migrations").glob("*.sql")):
        for tbl, trg in _ENABLE_ALWAYS.findall(strip_comments(mig.read_text())):
            declared.add((tbl.lower(), trg.lower()))
    return declared

_CLASS_SQL = """
SELECT n.nspname || '.' || c.relname,
       (SELECT a.attname FROM pg_attribute a
         WHERE a.attrelid = c.oid AND a.attnum > 0
           AND NOT a.attisdropped AND a.attgenerated = ''
         ORDER BY a.attnum LIMIT 1),
       p.proname
FROM pg_trigger t
JOIN pg_class c ON c.oid = t.tgrelid
JOIN pg_namespace n ON n.oid = c.relnamespace
JOIN pg_proc p ON p.oid = t.tgfoid
WHERE NOT t.tgisinternal AND p.proname = ANY(%s)
GROUP BY 1, 2, 3 ORDER BY 1
"""


def _insert_only_membership_gaps(live, additions):
    expected = INSERT_ONLY_TABLES | additions
    return sorted(expected - live), sorted(live - expected)


class InsertOnlyMembership(unittest.TestCase):
    def test_declared_join_is_allowed_and_departures_still_fail(self):
        new_table = "spine.example_events"
        with tempfile.TemporaryDirectory() as folder:
            probe = pathlib.Path(folder) / "apply_probe_example.py"
            probe.write_text(f"INSERT_ONLY_TABLES = ({new_table!r},)\n", encoding="utf-8")
            additions = apply_harness.declared_insert_only_tables(folder)
        live = set(INSERT_ONLY_TABLES) | {new_table}
        self.assertEqual(_insert_only_membership_gaps(live, additions), ([], []))
        self.assertEqual(_insert_only_membership_gaps(live, set()), ([], [new_table]))
        self.assertEqual(_insert_only_membership_gaps(live - {new_table}, additions), ([new_table], []))
        self.assertEqual(_insert_only_membership_gaps(live - {"spine.events"}, additions), (["spine.events"], []))


class ImmutableAtRest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute(_CLASS_SQL, (list(_INSERT_ONLY_FNS),))
            cls.insert_only = cur.fetchall()
            cur.execute(_CLASS_SQL, (list(_KEPT_FOREVER_FNS),))
            cls.kept_forever = [(t, fn) for t, _c, fn in cur.fetchall()]
            cur.execute(_CLASS_SQL, (list(_KEPT_STAGED_FNS),))
            cls.kept_staged = [(t, fn) for t, _c, fn in cur.fetchall()]

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _refused_by_name(self, sql, needle, why):
        """Run `sql` in a rolled-back transaction; it must raise, and the
        raise must carry `needle`. The `named=` discipline the apply
        harness has carried since door N-2: a probe refused for a reason
        other than the one it claims is an EMPTY WITNESS. The needle is the
        REFUSING FUNCTION'S OWN NAME, read from `pg_trigger` — never a
        prose fragment retyped here, which would make this file a second
        copy of a message rather than a referee of it (psycopg carries
        the `CONTEXT: PL/pgSQL function spine.<fn>()` line, so the name
        is in the text a caller actually sees)."""
        with psycopg.connect(db_util.DSN) as c:      # its own txn, rolled back
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                with self.assertRaises(psycopg.errors.Error, msg=why) as caught:
                    cur.execute(sql)
                self.assertIn(needle, str(caught.exception), why)
            c.rollback()

    # ── the class itself ──────────────────────────────────────────────
    def test_EVERY_INSERT_ONLY_TABLE_REFUSES_UPDATE_DELETE_AND_TRUNCATE(self):
        """**THE CLASS CURE.** Twenty tables carry the immutable-at-rest
        trigger and, before this file, TWELVE of them had no write
        refusal driven anywhere in the repo — the whole guarantee rested
        on `db/apply_harness.py`, which names six.

        RED-first (2026-08-14, measured, not asserted): with
        `card_merkle_insert_only` narrowed to `BEFORE TRUNCATE` in 0007
        this fails on the first line —
        `spine.card_merkle UPDATE was not refused`. With the same
        narrowing applied to eleven more tables in one tree, the full
        oracle was GREEN and this test did not exist.
        """
        self.assertGreaterEqual(
            len(self.insert_only), _MIN_INSERT_ONLY_TABLES,
            f"only {len(self.insert_only)} tables carry an immutable-at-rest "
            "trigger — the derivation broke, and 'they all refuse' would be "
            "a statement about an empty set")
        # **THE SET PIN — F1's cure (2026-08-21).** The floor above is
        # kept and is NOT the guard: with `card_merkle_insert_only` and
        # `checkpoints_insert_only` dropped the derived list is 21, which
        # is still `>= 18`, and every probe below then passes over a class
        # two members short. Named membership is what makes a DEPARTURE an
        # event.
        live = {tbl for tbl, _c, _fn in self.insert_only}
        missing, unlisted = _insert_only_membership_gaps(live, apply_harness.declared_insert_only_tables())
        self.assertEqual(
            missing, [],
            "these tables have LEFT the immutable-at-rest class — their "
            "rows can be rewritten or deleted where they lie, and the "
            "count floor above is still satisfied without them: "
            f"{missing}")
        self.assertEqual(
            unlisted, [],
            "these tables joined the immutable-at-rest class and need a "
            "standalone migration probe declaring INSERT_ONLY_TABLES: "
            f"{unlisted}")
        for tbl, col, fn in self.insert_only:
            self.assertIsNotNone(col, f"{tbl}: no writable column to probe")
            self._refused_by_name(
                f"UPDATE {tbl} SET {col} = {col}", fn,
                f"{tbl} UPDATE was not refused BY NAME — a row in the "
                "immutable-at-rest class can be rewritten where it lies")
            self._refused_by_name(
                f"DELETE FROM {tbl}", fn,
                f"{tbl} DELETE was not refused BY NAME")
            # CASCADE deliberately: a bare TRUNCATE on nine of these is
            # refused by the referencing FK, which would pass with the
            # trigger absent (door F-1's empty witness).
            self._refused_by_name(
                f"TRUNCATE {tbl} CASCADE", fn,
                f"{tbl} TRUNCATE CASCADE was not refused BY NAME — the "
                "whole table goes in one statement")

    def test_the_PROBE_ACTUALLY_EXERCISES_THE_LAW_AND_NOT_A_DEAD_SESSION(self):
        """The discriminator. "Everything refused" is equally true of a
        broken connection, a wrong search_path, or a tenant context that
        sees nothing — so the same three statements are driven against a
        table 0006 DECIDED MUTABLE by name (`spine.reports`: shield_level
        re-evaluates at route) and must all SUCCEED."""
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
                cur.execute("UPDATE spine.reports SET shield_level = shield_level")
                cur.execute("DELETE FROM spine.reports")
                cur.execute("TRUNCATE spine.reports CASCADE")
            c.rollback()

    def test_the_INSERT_ONLY_REFUSAL_SURVIVES_REPLICA_MODE(self):
        """`session_replication_role = replica` is a no-DDL superuser
        edit path that SILENTLY SKIPS a default-enabled trigger — the
        reason every one of these carries `ENABLE ALWAYS` (door F-2,
        0002). The harness drives this leg on `spine.events` and
        `taxonomy_leaves`; the other eighteen had it nowhere.

        RED-first (2026-08-14): with `ALTER TABLE spine.impact_snapshots
        ENABLE ALWAYS TRIGGER impact_snapshots_insert_only` changed to
        `ENABLE TRIGGER …` in 0006 — and the same for eleven more
        triggers — the FULL ORACLE returned GREEN. This test fails on
        `spine.impact_snapshots UPDATE was not refused under
        session_replication_role=replica`.
        """
        for tbl, col, fn in self.insert_only:
            with psycopg.connect(db_util.DSN) as c:
                with c.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                                (T1,))
                    cur.execute("SET session_replication_role = replica")
                    # `msg=` NAMES THE TABLE (the re-door's F3): without
                    # it a failing leg of this loop prints only
                    # "Error not raised" and the reader cannot tell WHICH
                    # of the twenty-three sealed tables became editable
                    # under one GUC.
                    with self.assertRaises(
                            psycopg.errors.Error,
                            msg=f"{tbl} UPDATE was NOT refused under "
                                "session_replication_role=replica — the "
                                "sealed row is editable by anyone who can "
                                "set one GUC, no DDL required") as caught:
                        cur.execute(f"UPDATE {tbl} SET {col} = {col}")
                    self.assertIn(
                        fn, str(caught.exception),
                        f"{tbl} UPDATE was not refused under "
                        "session_replication_role=replica — the sealed row "
                        "is editable by anyone who can set one GUC")
                c.rollback()

    def test_EVERY_TRIGGER_IN_THE_CORPUS_IS_ENABLE_ALWAYS(self):
        """The flag itself, censused rather than sampled. Only the three
        graph triggers had this asserted anywhere
        (`test_graph_release.test_the_insert_only_triggers_are_ENABLE_ALWAYS`);
        the other forty-eight — every freeze guard, every contact and
        delivery guard, the delivery state machine, the membership and
        declaration guards — were unwatched, and REPLICA2 proved twelve
        of them could be downgraded with the whole gate still green.

        `tgenabled` values: `A` = always, `O` = origin (the default,
        skipped under replica), `R` = replica-only, `D` = disabled. Only
        `A` is lawful in this corpus. INTERNAL RI triggers are excluded
        here because `test_tenant_coherence` already censuses those.

        **RE-GRADED 2026-08-21 (the re-door's WAVE-2 F1), and the old
        expectation is kept above rather than replaced.** The census was
        `len(rows) >= 45` and nothing else, which grades only the
        triggers that ARE there: a DROPPED trigger leaves a shorter list,
        and a shorter list is still `>= 45`. "forty-eight unwatched" was
        the 2026-08-14 measurement over 51 triggers; the corpus carries
        **55** today and the floor had drifted ten below it. The set
        comparison at the end is the guard now — the corpus's own
        `ALTER TABLE … ENABLE ALWAYS TRIGGER` statements against the
        catalog they built.
        """
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT n.nspname || '.' || c.relname, t.tgname, t.tgenabled "
                "FROM pg_trigger t JOIN pg_class c ON c.oid = t.tgrelid "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE NOT t.tgisinternal AND n.nspname NOT LIKE 'pg\\_%' "
                "  AND n.nspname <> 'information_schema' ORDER BY 1, 2")
            rows = cur.fetchall()
        self.assertGreaterEqual(
            len(rows), _MIN_TRIGGERS,
            f"only {len(rows)} non-internal triggers found — the census "
            "broke and this law would be passing over an empty room")
        not_always = [f"{tbl}.{trg} ({state})" for tbl, trg, state in rows
                      if state != "A"]
        self.assertEqual(
            [], not_always,
            "these triggers are not ENABLE ALWAYS, so a superuser needing "
            "no DDL at all can set session_replication_role=replica and "
            "walk straight through them: " + ", ".join(not_always))
        # **THE CENSUS AS A SET, NOT A COUNT — F1's cure (2026-08-21).**
        # `>= 45` over a census of 55 is ten triggers of slack, and the
        # loop above is silent about a trigger that is simply GONE: a
        # dropped guard is not "not ENABLE ALWAYS", it is absent, and
        # absence shortens a list the floor still accepts. The expected
        # set is the corpus's own text; the actual set is the catalog it
        # built. Neither is retyped from the other.
        declared = _census_the_migrations_declare()
        live = {(tbl, trg) for tbl, trg, _state in rows}
        self.assertEqual(
            sorted(declared - live), [],
            "the migrations declare these triggers ENABLE ALWAYS and the "
            "live catalog does not have them AT ALL — they were dropped, "
            "not downgraded, so the loop above had nothing to grade and "
            "the count floor was still satisfied: "
            f"{sorted(declared - live)}")
        self.assertEqual(
            sorted(live - declared), [],
            "these triggers are live and ALWAYS-enabled but no migration "
            "says so in a statement this scan can read — either the "
            "spelling changed or the flag is being set somewhere outside "
            "the corpus, and in both cases the census stops being "
            f"recomputable: {sorted(live - declared)}")

    def test_the_PER_PERSON_RECORDS_ARE_NEVER_DELETED_OR_TRUNCATED(self):
        """`member_contacts` and `delivery_projections` are the two rows
        that say what the machine did toward a HUMAN. They are not
        INSERT-only — a delivery moves, a contact is superseded — but
        neither is ever removed. Twenty-plus tests INSERT into
        `member_contacts` (23 statements today) and ~~twenty-one~~
        **SEVENTEEN** UPDATE `delivery_projections` (corrected 2026-08-21,
        the re-door's .sql-sweep F10: 17 `UPDATE spine.delivery_projections`
        statements across 8 modules, counted rather than remembered);
        BATCH1 proved that not one of them, nor the apply harness,
        noticed both tables' DELETE and TRUNCATE guards switched off.

        RED-first (2026-08-14): with `WHEN (false)` on
        `delivery_projections_no_delete` and
        `member_contacts_no_delete`, and the two `_no_truncate` triggers
        re-aimed at DELETE, the full oracle was GREEN.
        """
        self.assertEqual(
            sorted(t for t, _fn in self.kept_forever),
            ["spine.delivery_projections", "spine.member_contacts"],
            "the kept-forever class is not the two tables this law is "
            f"about: {self.kept_forever}")
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s,%s,1)", (T1, card))
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, "
                "audience_idx, owner_ref) VALUES (%s,%s,1,'ops-lead') "
                "RETURNING notice_id", (T1, card))
            notice = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, state) "
                "VALUES (%s,%s,'imm-1','sms','queued')", (T1, notice))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,'imm-1','sms','+15550171','sis.directory',now(),now())",
                (T1,))
        # the vacuity guard: both rows must really be there, or "DELETE
        # raised" would be equally true of a row-level trigger that never
        # fired because there was nothing to delete.
        with self.conn.cursor() as cur:
            for tbl, _fn in self.kept_forever:
                cur.execute(f"SELECT count(*) FROM {tbl} "
                            "WHERE recipient_ref = 'imm-1'"
                            if tbl.endswith("delivery_projections") else
                            f"SELECT count(*) FROM {tbl} "
                            "WHERE member_ref = 'imm-1'")
                self.assertEqual(cur.fetchone()[0], 1,
                                 f"{tbl}: the fixture row is absent, so the "
                                 "row-level DELETE guard would never fire")
        for tbl, fn in self.kept_forever:
            self._refused_by_name(
                f"DELETE FROM {tbl}", fn,
                f"{tbl} DELETE was not refused BY NAME — the per-person "
                "record of what we did toward a human is erasable")
            self._refused_by_name(
                f"TRUNCATE {tbl} CASCADE", fn,
                f"{tbl} TRUNCATE CASCADE was not refused BY NAME")

    def test_the_STAGED_EVENTS_are_KEPT_even_under_REPLICA_MODE(self):
        """0131 (STAGING-1): a staged event — the fold's input and, after
        the fold, the product's read model — admits one write, the fold's
        flip of `folded` false → true, and refuses every other UPDATE,
        every DELETE and every TRUNCATE BY NAME. Here, as the owner (this
        connection; `test_staging_kept` drives `spine_app` and every
        column): the class pinned by name, and each refusal driven in
        ordinary mode AND under `session_replication_role = replica`, the
        no-DDL superuser path `ENABLE ALWAYS` exists for (door F-2).

        RED-first (2026-10-12, maker 5100): on this tree without 0131 the
        derived class is empty and the pin fails `[] !=
        ['spine.event_staging']`."""
        self.assertEqual(
            sorted(t for t, _fn in self.kept_staged), ["spine.event_staging"],
            "the kept-staging class is not the one table this law is "
            f"about: {self.kept_staged}")
        fn = self.kept_staged[0][1]
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, gen_random_uuid(), "
                "'notice.drafted', %s) RETURNING staging_id",
                (T1, json.dumps({"notice_id": "n-immutability",
                                 "_actor": {"type": "system_job",
                                            "ref": "immutability-witness"}})))
            sid = str(cur.fetchone()[0])
        where = f"WHERE tenant_id = '{T1}' AND staging_id = '{sid}'"
        # the discriminator, and the vacuity guard in one: the row is there
        # and reachable, and the class ADMITS the fold's own write — so a
        # refusal below is the law, not a dead session or a missing row.
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
                cur.execute(f"UPDATE spine.event_staging SET folded = true "
                            f"{where}")
                self.assertEqual(cur.rowcount, 1,
                                 "the fixture row is absent, or the fold's "
                                 "own flip was refused")
            c.rollback()
        for replica in (False, True):
            mode = ("SET session_replication_role = replica; " if replica
                    else "")
            self._refused_by_name(
                f"{mode}UPDATE spine.event_staging SET created_at = "
                f"created_at - interval '1 day' {where}", fn,
                f"a staged event was rewritten (replica={replica}) — the "
                "fold seals the rewrite and the read model shows it")
            self._refused_by_name(
                f"{mode}DELETE FROM spine.event_staging {where}", fn,
                f"a staged event was DELETED (replica={replica})")
            self._refused_by_name(
                f"{mode}TRUNCATE spine.event_staging", fn,
                f"the staging table was TRUNCATED (replica={replica})")


if __name__ == "__main__":
    unittest.main()
