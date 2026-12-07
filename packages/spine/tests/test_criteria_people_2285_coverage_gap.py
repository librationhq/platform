# Issue #2285 — Silent zero coverage_gap on out-of-window membership classes,
# unscoped mirroring_began, and empty/duplicate relation-law tokens.
#
# Fail-first witnesses:
# 1. Zero-DB contract tests for `parse_relation_law()` (empty, whitespace,
#    invisible, and duplicate exact/case-variant class tokens refused while
#    the real `0050` CHECK constraint shape passes).
# 2. Zero-DB faithful-cursor contract tests driving `resolve_people()` through
#    its public entry point on expired prior-term, future-term, boundary, and
#    superseded rows.
# 3. Live PG18 integration tests under restricted `spine_app` + `FORCE RLS`
#    verifying `resolve_people()` and `seal_assessment()` seal non-empty
#    `coverage_gap` instead of a §5.5 silent zero.
import pathlib
import re
import sys
import unittest
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.criteria.expand import Expansion, Reached  # noqa: E402
from packages.spine.criteria.people import (  # noqa: E402
    NO_DOUBT_EXPANSION_CEILING,
    NO_MAGNITUDE_SEEDS,
    dedupe,
    parse_relation_law,
    resolve_people,
    seal_assessment,
)

REPO = pathlib.Path(__file__).resolve().parents[3]
# Passed-in deterministic clocks (never wall clock; safely <= now() for 0051's
# `as_of <= now()` trigger on any host clock from 2025 onward).
NOW = datetime(2025, 9, 15, 12, 0, tzinfo=timezone.utc)
W0 = NOW - timedelta(hours=2)
W1 = NOW + timedelta(hours=6)
FRESH = timedelta(days=2)

# Synthetic UUIDs kept out of zero-DB classes' db_util attribute references.
_T_UNIT_1 = "00000000-0000-4000-8000-000000000001"
_T_UNIT_2 = "00000000-0000-4000-8000-000000000002"
_CARD_UNIT = "00000000-0000-4000-8000-00000000c285"
_DEFAULT_RELATION_LAW = (
    "CHECK ((relation = ANY (ARRAY['residence'::text, "
    "'registration'::text, 'role'::text])))"
)


@dataclass(frozen=True)
class _Row:
    tenant_id: str
    entity_ref: str
    member_ref: str
    relation: str
    valid_from: datetime
    valid_to: datetime | None
    source: str
    as_of: datetime
    mirrored_at: datetime
    superseded_at: datetime | None
    membership_id: str


class _FakeMembershipsCursor:
    """Faithful in-memory cursor evaluating the SQL predicates `resolve_people`
    actually sends, so pre-fix unscoped coverage/mirroring queries fail for the
    exact real-DB reason and post-fix window-scoped queries pass."""

    def __init__(self, rows: list[_Row], *, tenant_id: str, card_id: str,
                 relation_law: str = _DEFAULT_RELATION_LAW):
        self.rows = list(rows)
        self.session_tenant = tenant_id
        self.active_cards = {(tenant_id, card_id): "triaged"}
        self.relation_law = relation_law
        self.executed: list[tuple[str, tuple]] = []
        self._result: list[tuple] = []

    def execute(self, sql: str, params=()):
        norm = " ".join(sql.split())
        self.executed.append((norm, tuple(params) if params is not None else ()))

        if "SELECT spine.current_tenant()" in norm:
            self._result = [(self.session_tenant,)]
            return

        if "FROM spine.cards" in norm:
            tid, cid = params
            base = self.active_cards.get((tid, cid))
            self._result = [] if base is None else [(base,)]
            return

        if "pg_get_constraintdef" in norm:
            self._result = [(self.relation_law,)]
            return

        if "SELECT entity_ref, member_ref, relation, source, as_of, valid_from, membership_id FROM spine.memberships" in norm:
            tid, entities, w_end, w_start = params
            ent_set = set(entities)
            matched = [
                r for r in self.rows
                if r.tenant_id == tid
                and r.entity_ref in ent_set
                and r.superseded_at is None
                and r.valid_from <= w_end
                and (r.valid_to is None or r.valid_to > w_start)
            ]
            matched.sort(key=lambda r: (
                r.entity_ref, r.member_ref, r.relation, r.source, r.valid_from))
            self._result = [
                (r.entity_ref, r.member_ref, r.relation, r.source, r.as_of,
                 r.valid_from, r.membership_id)
                for r in matched
            ]
            return

        if "SELECT DISTINCT entity_ref FROM spine.memberships" in norm:
            tid, entities = params
            ent_set = set(entities)
            found = sorted({
                r.entity_ref for r in self.rows
                if r.tenant_id == tid and r.entity_ref in ent_set
            })
            self._result = [(e,) for e in found]
            return

        if "SELECT DISTINCT m.entity_ref FROM spine.memberships m" in norm:
            tid, lowers = params
            low_set = set(lowers)
            found = sorted({
                r.entity_ref for r in self.rows
                if r.tenant_id == tid and r.entity_ref.lower() in low_set
            })
            self._result = [(e,) for e in found]
            return

        # Pre-fix query shape: DISTINCT relation with NO window predicate.
        if (norm.startswith("SELECT DISTINCT relation FROM spine.memberships")
                and "valid_from" not in norm):
            (tid,) = params
            rels = sorted({
                r.relation for r in self.rows
                if r.tenant_id == tid and r.superseded_at is None
            })
            self._result = [(rel,) for rel in rels]
            return

        # Pre-fix query shape: global min(mirrored_at) with NO supersession or window.
        if (norm.startswith("SELECT min(mirrored_at) FROM spine.memberships")
                and "valid_from" not in norm):
            (tid,) = params
            times = [r.mirrored_at for r in self.rows if r.tenant_id == tid]
            self._result = [(min(times) if times else None,)]
            return

        # Post-fix query shape: grouped per-relation min(mirrored_at) with
        # tenant, supersession, ratified-class, and impact-window predicates.
        if ("SELECT relation, min(mirrored_at) FROM spine.memberships" in norm
                and "superseded_at IS NULL" in norm
                and "valid_from <= %s" in norm
                and "(valid_to IS NULL OR valid_to > %s)" in norm):
            if "relation = ANY(%s)" in norm:
                tid, rel_list, w_end, w_start = params
                rel_set = set(rel_list)
            else:
                tid, w_end, w_start = params
                rel_set = None
            grouped: dict[str, list[datetime]] = {}
            for r in self.rows:
                if r.tenant_id != tid:
                    continue
                if r.superseded_at is not None:
                    continue
                if rel_set is not None and r.relation not in rel_set:
                    continue
                if not (r.valid_from <= w_end
                        and (r.valid_to is None or r.valid_to > w_start)):
                    continue
                grouped.setdefault(r.relation, []).append(r.mirrored_at)
            self._result = [
                (rel, min(ts)) for rel, ts in sorted(grouped.items())
            ]
            return

        raise AssertionError(f"unexpected SQL in fake cursor: {norm!r} {params!r}")

    def fetchone(self):
        return self._result[0] if self._result else None

    def fetchall(self):
        return list(self._result)


def _expansion(*nodes: str, release_id: str = "meridian-ridge-graph/v0") -> Expansion:
    return Expansion(
        reached=tuple(
            Reached(node=n, depth=1, path=((n, "contains", n),),
                    under_doubt=False)
            for n in nodes
        ),
        truncated_at_depth=False,
        release_id=release_id,
        ontology_release="synthetic-campus-ontology/v0",
        rules_applied=(("contains", "fwd"),),
        thresholds={
            "depth_bound": 3,
            "doubt_expansion": {"doubt": False, "relations": None},
        },
    )


class ParseRelationLaw2285ContractTest(unittest.TestCase):
    """Zero-DB contract tests for `parse_relation_law()` (#2285)."""

    def test_empty_and_whitespace_and_invisible_class_tokens_are_refused(self):
        bad_defs = (
            ("empty literal alone",
             "CHECK ((relation = ANY (ARRAY[''::text])))"),
            ("empty literal beside valid class",
             "CHECK ((relation = ANY (ARRAY['residence'::text, ''::text])))"),
            ("spaces-only literal",
             "CHECK ((relation = ANY (ARRAY['   '::text])))"),
            ("tab-only literal",
             "CHECK ((relation = ANY (ARRAY['\t'::text])))"),
            ("invisible zero-width space literal",
             "CHECK ((relation = ANY (ARRAY['\u200b'::text])))"),
            ("leading and trailing whitespace around token",
             "CHECK ((relation = ANY (ARRAY[' residence '::text])))"),
            ("trailing whitespace beside valid class",
             "CHECK ((relation = ANY (ARRAY['residence'::text, 'role '::text])))"),
            ("embedded whitespace inside token",
             "CHECK ((relation = ANY (ARRAY['student role'::text])))"),
        )
        for label, definition in bad_defs:
            with self.subTest(case=label), self.assertRaises(ValueError):
                parse_relation_law(definition)

        # Positive control: valid schema CHECK constraint parses cleanly.
        self.assertEqual(
            parse_relation_law(_DEFAULT_RELATION_LAW),
            ("registration", "residence", "role"),
        )

    def test_duplicate_class_tokens_exact_and_case_variants_are_refused(self):
        bad_defs = (
            ("exact duplicate pair",
             "CHECK ((relation = ANY (ARRAY['residence'::text, 'residence'::text])))"),
            ("non-adjacent exact duplicate",
             "CHECK ((relation = ANY (ARRAY['residence'::text, 'registration'::text, 'residence'::text])))"),
            ("case-variant duplicate Title",
             "CHECK ((relation = ANY (ARRAY['residence'::text, 'Residence'::text])))"),
            ("case-variant duplicate UPPER",
             "CHECK ((relation = ANY (ARRAY['ROLE'::text, 'role'::text])))"),
        )
        for label, definition in bad_defs:
            with self.subTest(case=label):
                with self.assertRaises(ValueError) as caught:
                    parse_relation_law(definition)
                self.assertIn("repeat", str(caught.exception).lower())

        # Positive control: distinct classes still succeed.
        self.assertEqual(
            parse_relation_law(
                "CHECK ((relation = ANY (ARRAY['residence'::text, 'role'::text])))"),
            ("residence", "role"),
        )

    def test_real_0050_migration_check_constraint_shape_passes(self):
        sql = (REPO / "db/migrations/0050_the_memberships_mirror.sql").read_text(
            encoding="utf-8")
        match = re.search(
            r"CONSTRAINT\s+memberships_relation_is_a_named_sis_relation\s+"
            r"CHECK\s*\(relation\s+IN\s*\(([^)]+)\)\)",
            sql,
        )
        self.assertIsNotNone(match, "0050 relation constraint not found")
        raw_tokens = re.findall(r"'([^']+)'", match.group(1))
        pg_rendered = (
            "CHECK ((relation = ANY (ARRAY["
            + ", ".join(f"'{tok}'::text" for tok in raw_tokens)
            + "])))"
        )
        self.assertEqual(
            parse_relation_law(pg_rendered),
            tuple(sorted(raw_tokens)),
        )


class ResolvePeople2285CoverageGapContractTest(unittest.TestCase):
    """Zero-DB public-entry tests for `resolve_people()` coverage_gap and
    mirroring_began scoping (#2285)."""

    def _row(self, entity: str, member: str, relation: str, *,
             tenant_id: str = _T_UNIT_1,
             valid_from: datetime = W0 - timedelta(days=30),
             valid_to: datetime | None = None,
             source: str = "sis.housing",
             as_of: datetime | None = None,
             mirrored_at: datetime | None = None,
             superseded_at: datetime | None = None,
             mid: str = "00000000-0000-4000-8000-00000000a001") -> _Row:
        m_at = mirrored_at if mirrored_at is not None else NOW
        a_of = as_of if as_of is not None else min(m_at, NOW - timedelta(hours=1))
        return _Row(
            tenant_id=tenant_id,
            entity_ref=entity,
            member_ref=member,
            relation=relation,
            valid_from=valid_from,
            valid_to=valid_to,
            source=source,
            as_of=a_of,
            mirrored_at=m_at,
            superseded_at=superseded_at,
            membership_id=mid,
        )

    def test_expired_prior_term_and_future_term_classes_report_coverage_gap_not_silent_zero(self):
        t_old = NOW - timedelta(days=120)
        t_fut = NOW - timedelta(days=10)
        t_live = NOW - timedelta(hours=3)
        rows = [
            # Live in-window residence
            self._row("space-2285-a", "member-res-1", "residence",
                      source="sis.housing", mirrored_at=t_live,
                      mid="00000000-0000-4000-8000-00000000a001"),
            # Expired prior-term registration (superseded_at IS NULL!)
            self._row("space-2285-a", "member-reg-old", "registration",
                      source="sis.registrar",
                      valid_from=W0 - timedelta(days=150),
                      valid_to=W0 - timedelta(days=10),
                      mirrored_at=t_old,
                      mid="00000000-0000-4000-8000-00000000a002"),
            # Pre-loaded future-term role (superseded_at IS NULL!)
            self._row("space-2285-a", "member-role-fut", "role",
                      source="sis.hr",
                      valid_from=W1 + timedelta(days=10),
                      valid_to=None,
                      mirrored_at=t_fut,
                      mid="00000000-0000-4000-8000-00000000a003"),
        ]
        cur = _FakeMembershipsCursor(
            rows, tenant_id=_T_UNIT_1, card_id=_CARD_UNIT)
        aud = resolve_people(
            cur,
            tenant_id=_T_UNIT_1,
            card_id=_CARD_UNIT,
            expansion=_expansion("space-2285-a"),
            window_start=W0,
            window_end=W1,
            now=NOW,
            freshness_threshold=FRESH,
        )
        self.assertEqual([r.member_ref for r in aud.recipients], ["member-res-1"])
        self.assertEqual(
            aud.coverage_gap,
            (("registration", t_live), ("role", t_live)),
            "expired prior-term and pre-loaded future-term rows must not "
            "hide missing current-term coverage or drag mirroring_began back "
            "to out-of-window rows",
        )

    def test_window_boundary_semantics_match_recipient_query(self):
        t_live = NOW - timedelta(hours=2)
        rows = [
            # valid_to IS NULL -> in-window
            self._row("space-edge", "member-res", "residence",
                      valid_from=W0 - timedelta(days=1), valid_to=None,
                      mirrored_at=t_live,
                      mid="00000000-0000-4000-8000-00000000b001"),
            # valid_to == window_start -> half-open, EXCLUDED
            self._row("space-edge", "member-reg-end", "registration",
                      source="sis.registrar",
                      valid_from=W0 - timedelta(days=10), valid_to=W0,
                      mirrored_at=t_live - timedelta(days=5),
                      mid="00000000-0000-4000-8000-00000000b002"),
            # valid_from == window_end -> closed window, INCLUDED
            self._row("space-edge", "member-role-start", "role",
                      source="sis.hr",
                      valid_from=W1, valid_to=None,
                      mirrored_at=t_live,
                      mid="00000000-0000-4000-8000-00000000b003"),
        ]
        cur = _FakeMembershipsCursor(
            rows, tenant_id=_T_UNIT_1, card_id=_CARD_UNIT)
        aud = resolve_people(
            cur,
            tenant_id=_T_UNIT_1,
            card_id=_CARD_UNIT,
            expansion=_expansion("space-edge"),
            window_start=W0,
            window_end=W1,
            now=NOW,
            freshness_threshold=FRESH,
        )
        self.assertEqual(
            {r.relation for r in aud.recipients},
            {"residence", "role"},
        )
        self.assertEqual(
            aud.coverage_gap,
            (("registration", t_live),),
            "valid_to == window_start is excluded by half-open validity; "
            "valid_from == window_end and valid_to IS NULL are included",
        )

        # Flip both boundaries by 1 microsecond: registration now overlaps,
        # role now starts strictly after window_end.
        rows_flipped = [
            rows[0],
            self._row("space-edge", "member-reg-in", "registration",
                      source="sis.registrar",
                      valid_from=W0 - timedelta(days=10),
                      valid_to=W0 + timedelta(microseconds=1),
                      mirrored_at=t_live,
                      mid="00000000-0000-4000-8000-00000000b004"),
            self._row("space-edge", "member-role-out", "role",
                      source="sis.hr",
                      valid_from=W1 + timedelta(microseconds=1),
                      valid_to=None,
                      mirrored_at=t_live - timedelta(days=3),
                      mid="00000000-0000-4000-8000-00000000b005"),
        ]
        cur2 = _FakeMembershipsCursor(
            rows_flipped, tenant_id=_T_UNIT_1, card_id=_CARD_UNIT)
        aud2 = resolve_people(
            cur2,
            tenant_id=_T_UNIT_1,
            card_id=_CARD_UNIT,
            expansion=_expansion("space-edge"),
            window_start=W0,
            window_end=W1,
            now=NOW,
            freshness_threshold=FRESH,
        )
        self.assertEqual(
            {r.relation for r in aud2.recipients},
            {"residence", "registration"},
        )
        self.assertEqual(aud2.coverage_gap, (("role", t_live),))

    def test_superseded_row_does_not_satisfy_coverage_or_pollute_mirroring_began(self):
        t_sup = NOW - timedelta(days=45)
        t_live = NOW - timedelta(hours=1)
        rows = [
            self._row("space-sup", "member-res", "residence",
                      mirrored_at=t_live,
                      mid="00000000-0000-4000-8000-00000000c001"),
            self._row("space-sup", "member-reg-sup", "registration",
                      source="sis.registrar",
                      mirrored_at=t_sup,
                      superseded_at=t_sup + timedelta(hours=2),
                      mid="00000000-0000-4000-8000-00000000c002"),
        ]
        cur = _FakeMembershipsCursor(
            rows, tenant_id=_T_UNIT_1, card_id=_CARD_UNIT)
        aud = resolve_people(
            cur,
            tenant_id=_T_UNIT_1,
            card_id=_CARD_UNIT,
            expansion=_expansion("space-sup"),
            window_start=W0,
            window_end=W1,
            now=NOW,
            freshness_threshold=FRESH,
        )
        self.assertEqual(
            aud.coverage_gap,
            (("registration", t_live), ("role", t_live)),
        )

    def test_no_live_in_window_rows_anywhere_reports_all_classes_with_none_since(self):
        rows = [
            self._row("space-none", "member-res-exp", "residence",
                      valid_from=W0 - timedelta(days=90),
                      valid_to=W0 - timedelta(days=1),
                      mirrored_at=NOW - timedelta(days=80),
                      mid="00000000-0000-4000-8000-00000000d001"),
            self._row("space-none", "member-reg-fut", "registration",
                      source="sis.registrar",
                      valid_from=W1 + timedelta(days=5),
                      mirrored_at=NOW - timedelta(days=2),
                      mid="00000000-0000-4000-8000-00000000d002"),
            self._row("space-none", "member-role-sup", "role",
                      source="sis.hr",
                      mirrored_at=NOW - timedelta(days=20),
                      superseded_at=NOW - timedelta(days=10),
                      mid="00000000-0000-4000-8000-00000000d003"),
        ]
        cur = _FakeMembershipsCursor(
            rows, tenant_id=_T_UNIT_1, card_id=_CARD_UNIT)
        aud = resolve_people(
            cur,
            tenant_id=_T_UNIT_1,
            card_id=_CARD_UNIT,
            expansion=_expansion("space-none"),
            window_start=W0,
            window_end=W1,
            now=NOW,
            freshness_threshold=FRESH,
        )
        self.assertEqual(aud.recipients, ())
        self.assertEqual(
            aud.coverage_gap,
            (("registration", None), ("residence", None), ("role", None)),
        )

    def test_all_classes_live_in_window_has_empty_coverage_gap_and_scoped_sql(self):
        t_res = NOW - timedelta(hours=5)
        t_reg = NOW - timedelta(hours=4)
        t_role = NOW - timedelta(hours=3)
        rows = [
            self._row("space-all", "member-res", "residence",
                      mirrored_at=t_res,
                      mid="00000000-0000-4000-8000-00000000e001"),
            self._row("space-all", "member-reg", "registration",
                      source="sis.registrar", mirrored_at=t_reg,
                      mid="00000000-0000-4000-8000-00000000e002"),
            self._row("space-all", "member-role", "role",
                      source="sis.hr", mirrored_at=t_role,
                      mid="00000000-0000-4000-8000-00000000e003"),
            # Other tenant row with earlier mirrored_at must never affect T1.
            self._row("space-all", "member-t2", "residence",
                      tenant_id=_T_UNIT_2,
                      mirrored_at=NOW - timedelta(days=30),
                      mid="00000000-0000-4000-8000-00000000e004"),
        ]
        cur = _FakeMembershipsCursor(
            rows, tenant_id=_T_UNIT_1, card_id=_CARD_UNIT)
        aud = resolve_people(
            cur,
            tenant_id=_T_UNIT_1,
            card_id=_CARD_UNIT,
            expansion=_expansion("space-all"),
            window_start=W0,
            window_end=W1,
            now=NOW,
            freshness_threshold=FRESH,
        )
        self.assertEqual(aud.coverage_gap, ())
        # Verify the coverage SQL itself carries tenant, supersession, class,
        # and impact-window predicates.
        cov_stmts = [
            (sql, params) for sql, params in cur.executed
            if "FROM spine.memberships" in sql
            and "entity_ref" not in sql
        ]
        self.assertEqual(len(cov_stmts), 1)
        cov_sql, cov_params = cov_stmts[0]
        self.assertIn("tenant_id = %s", cov_sql)
        self.assertIn("superseded_at IS NULL", cov_sql)
        self.assertIn("relation = ANY(%s)", cov_sql)
        self.assertIn("valid_from <= %s", cov_sql)
        self.assertIn("(valid_to IS NULL OR valid_to > %s)", cov_sql)
        self.assertEqual(
            cov_params,
            (_T_UNIT_1, ["registration", "residence", "role"], W1, W0),
        )


class ResolvePeople2285LivePg18Test(unittest.TestCase):
    """Live PG18 integration tests under restricted `spine_app` + `FORCE RLS`."""

    @classmethod
    def setUpClass(cls):
        import psycopg
        from packages.spine.tests import db_util

        cls._psycopg = psycopg
        cls._db_util = db_util
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.app = psycopg.connect(db_util.DSN, autocommit=True)
        cls.app.execute("SET ROLE spine_app")

    @classmethod
    def tearDownClass(cls):
        cls.app.close()
        cls.admin.close()
        cls._db_util.stop_db()

    def _assert_restricted_role(self, cur):
        cur.execute(
            "SELECT current_user, rolsuper, rolbypassrls "
            "FROM pg_roles WHERE rolname = current_user")
        self.assertEqual(cur.fetchone(), ("spine_app", False, False))

    def _seed_tenant_and_card(self, tenant_id: str, slug: str,
                              display_name: str, card_id: str):
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, %s, true) ON CONFLICT DO NOTHING",
                (tenant_id, slug, display_name))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, card_id, base) "
                "VALUES (%s, %s, 'triaged')",
                (tenant_id, card_id))

    def _seed_member(self, tenant_id: str, member_ref: str, entity_ref: str,
                     relation: str, *, source: str,
                     valid_from: datetime, valid_to: datetime | None,
                     mirrored_at: datetime,
                     as_of: datetime | None = None,
                     superseded_at: datetime | None = None):
        a_of = as_of if as_of is not None else min(
            mirrored_at, NOW - timedelta(hours=1))
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant_id,))
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, valid_to, source, as_of, "
                "mirrored_at, superseded_at) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (tenant_id, member_ref, entity_ref, relation, valid_from,
                 valid_to, source, a_of, mirrored_at, superseded_at))

    def test_spine_app_expired_and_future_classes_surface_coverage_gap_and_seal_it(self):
        t1 = self._db_util.TENANT
        t2 = "00000000-0000-4000-8000-000000002282"
        card_t1 = "00000000-0000-4000-8000-00002285c001"
        card_t2 = "00000000-0000-4000-8000-00002285c002"
        t_t2_early = NOW - timedelta(days=200)
        t_old = NOW - timedelta(days=120)
        t_fut = NOW - timedelta(days=5)
        t_live = NOW - timedelta(hours=2)

        self._seed_tenant_and_card(t1, "meridian-ridge", "Meridian Ridge",
                                   card_t1)
        self._seed_tenant_and_card(t2, "cedar-hollow-2285",
                                   "Cedar Hollow College", card_t2)

        # T1: residence live in-window; registration ONLY expired prior-term;
        # role ONLY future-term (both superseded_at IS NULL).
        self._seed_member(
            t1, "member-2285-res", "space-2285-main", "residence",
            source="sis.housing", valid_from=W0 - timedelta(days=30),
            valid_to=None, mirrored_at=t_live)
        self._seed_member(
            t1, "member-2285-reg-old", "space-2285-main", "registration",
            source="sis.registrar", valid_from=W0 - timedelta(days=150),
            valid_to=W0 - timedelta(days=10), mirrored_at=t_old)
        self._seed_member(
            t1, "member-2285-role-fut", "space-2285-main", "role",
            source="sis.hr", valid_from=W1 + timedelta(days=10),
            valid_to=None, mirrored_at=t_fut)

        # T2: live in-window rows for ALL classes with earlier mirrored_at
        # (must be invisible to T1 under tenant_id + FORCE RLS).
        for rel, src in (("residence", "sis.housing"),
                         ("registration", "sis.registrar"),
                         ("role", "sis.hr")):
            self._seed_member(
                t2, f"member-t2-{rel}", "space-2285-main", rel,
                source=src, valid_from=W0 - timedelta(days=30),
                valid_to=None, mirrored_at=t_t2_early)

        with self.app.cursor() as cur:
            self._assert_restricted_role(cur)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (t1,))
            aud = resolve_people(
                cur,
                tenant_id=t1,
                card_id=card_t1,
                expansion=_expansion("space-2285-main"),
                window_start=W0,
                window_end=W1,
                now=NOW,
                freshness_threshold=FRESH,
            )

        self.assertEqual([r.member_ref for r in aud.recipients],
                         ["member-2285-res"])
        self.assertEqual(
            aud.coverage_gap,
            (("registration", t_live), ("role", t_live)),
            "PG18 + spine_app must report coverage_gap for expired/future "
            "classes and scope mirroring_began to live in-window rows",
        )

        # Seal under spine_app and verify immutable impact.assessed carries
        # the coverage_gap instead of sealing a silent zero.
        snap_id = seal_assessment(
            self.app,
            audience=dedupe(aud),
            criteria_version="criteria/v1",
            registry_thresholds={
                "magnitude_seeds": NO_MAGNITUDE_SEEDS,
                "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING,
            },
        )
        with self.app.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND literal = 'impact.assessed' "
                "ORDER BY staged_at DESC LIMIT 1",
                (t1, card_t1),
            )
            payload = cur.fetchone()[0]
        self.assertEqual(payload["snapshot_id"], snap_id)
        self.assertEqual(payload["coverage_gap"], ["registration", "role"])

    def test_spine_app_window_boundaries_and_superseded_rows_for_coverage_gap(self):
        t_edge = "00000000-0000-4000-8000-000000002283"
        card_edge = "00000000-0000-4000-8000-00002285c003"
        t_live = NOW - timedelta(hours=3)
        t_early = NOW - timedelta(days=40)

        self._seed_tenant_and_card(t_edge, "alder-brook-2285",
                                   "Alder Brook College", card_edge)

        # residence: valid_to IS NULL -> in-window
        self._seed_member(
            t_edge, "member-edge-res", "space-edge-2285", "residence",
            source="sis.housing", valid_from=W0 - timedelta(days=5),
            valid_to=None, mirrored_at=t_live)
        # registration: valid_to == window_start -> excluded (half-open)
        self._seed_member(
            t_edge, "member-edge-reg", "space-edge-2285", "registration",
            source="sis.registrar", valid_from=W0 - timedelta(days=30),
            valid_to=W0, mirrored_at=t_early)
        # role: valid_from == window_end -> included (closed window), plus an
        # earlier superseded row that must not drag mirroring_began back.
        self._seed_member(
            t_edge, "member-edge-role-sup", "space-edge-2285", "role",
            source="sis.hr", valid_from=W0 - timedelta(days=30),
            valid_to=None, mirrored_at=t_early,
            superseded_at=t_early + timedelta(hours=1))
        self._seed_member(
            t_edge, "member-edge-role-live", "space-edge-2285", "role",
            source="sis.hr", valid_from=W1,
            valid_to=None, mirrored_at=t_live)

        with self.app.cursor() as cur:
            self._assert_restricted_role(cur)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (t_edge,))
            aud = resolve_people(
                cur,
                tenant_id=t_edge,
                card_id=card_edge,
                expansion=_expansion("space-edge-2285"),
                window_start=W0,
                window_end=W1,
                now=NOW,
                freshness_threshold=FRESH,
            )

        self.assertEqual(
            {r.relation for r in aud.recipients},
            {"residence", "role"},
        )
        self.assertEqual(aud.coverage_gap, (("registration", t_live),))

    def test_spine_app_all_out_of_window_reports_all_classes_with_none_since(self):
        t_empty = "00000000-0000-4000-8000-000000002284"
        card_empty = "00000000-0000-4000-8000-00002285c004"

        self._seed_tenant_and_card(t_empty, "birch-ridge-2285",
                                   "Birch Ridge College", card_empty)
        self._seed_member(
            t_empty, "member-empty-res", "space-empty-2285", "residence",
            source="sis.housing", valid_from=W0 - timedelta(days=60),
            valid_to=W0 - timedelta(days=1),
            mirrored_at=NOW - timedelta(days=50))
        self._seed_member(
            t_empty, "member-empty-reg", "space-empty-2285", "registration",
            source="sis.registrar", valid_from=W1 + timedelta(days=1),
            valid_to=None, mirrored_at=NOW - timedelta(days=2))

        with self.app.cursor() as cur:
            self._assert_restricted_role(cur)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (t_empty,))
            aud = resolve_people(
                cur,
                tenant_id=t_empty,
                card_id=card_empty,
                expansion=_expansion("space-empty-2285"),
                window_start=W0,
                window_end=W1,
                now=NOW,
                freshness_threshold=FRESH,
            )

        self.assertEqual(aud.recipients, ())
        self.assertEqual(
            aud.coverage_gap,
            (("registration", None), ("residence", None), ("role", None)),
        )


if __name__ == "__main__":
    unittest.main()
