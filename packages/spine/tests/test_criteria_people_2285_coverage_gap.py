# Issue #2285 — Silent zero coverage_gap on out-of-window membership classes,
# monotonic Floor-4 mirroring_began clock, and strict relation-law token parsing.
#
# Fail-first witnesses:
# 1. Zero-DB contract tests for `parse_relation_law()` (empty, whitespace,
#    invisible Cf / control Cc anywhere in a token, and exact/case/NFKC/NFC-NFD
#    duplicate class tokens refused while the real `0050` CHECK shape passes).
# 2. Zero-DB faithful-cursor contract tests driving `resolve_people()` through
#    its public entry point on expired prior-term, future-term, boundary,
#    nightly re-mirror, total term-rollover outage, and brand-new tenant cases.
# 3. Live PG18 integration tests under restricted `spine_app` + `FORCE RLS`
#    verifying `resolve_people()` and `seal_assessment()` seal non-empty
#    `coverage_gap` with a monotonic Floor-4 `since` clock.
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
    actually sends, so pre-fix queries fail for the exact real-DB reason and
    cured queries pass."""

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

        # Cured populated query shape: DISTINCT relation with tenant,
        # supersession, ratified-class, and impact-window predicates.
        if (norm.startswith("SELECT DISTINCT relation FROM spine.memberships")
                and "superseded_at IS NULL" in norm
                and "relation = ANY(%s)" in norm
                and "valid_from <= %s" in norm
                and "(valid_to IS NULL OR valid_to > %s)" in norm):
            tid, rel_list, w_end, w_start = params
            rel_set = set(rel_list)
            rels = sorted({
                r.relation for r in self.rows
                if r.tenant_id == tid
                and r.superseded_at is None
                and r.relation in rel_set
                and r.valid_from <= w_end
                and (r.valid_to is None or r.valid_to > w_start)
            })
            self._result = [(rel,) for rel in rels]
            return

        # Monotonic mirroring_began query: tenant-scoped, optionally filtered
        # by ratified classes, WITHOUT supersession or validity-window filters.
        if (norm.startswith("SELECT min(mirrored_at) FROM spine.memberships")
                and "valid_from" not in norm
                and "superseded_at" not in norm):
            if "relation = ANY(%s)" in norm:
                tid, rel_list = params
                rel_set = set(rel_list)
                times = [
                    r.mirrored_at for r in self.rows
                    if r.tenant_id == tid and r.relation in rel_set
                ]
            else:
                (tid,) = params
                times = [r.mirrored_at for r in self.rows if r.tenant_id == tid]
            self._result = [(min(times) if times else None,)]
            return

        # Round-1 query shape (09f4588d): grouped per-relation min(mirrored_at)
        # filtered by superseded_at IS NULL and window — resets Floor-4 clock
        # on nightly re-mirror and collapses to None during total outage.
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

    def test_empty_and_whitespace_and_invisible_and_control_tokens_are_refused(self):
        bad_defs = (
            ("empty literal alone",
             "CHECK ((relation = ANY (ARRAY[''::text])))"),
            ("empty literal beside valid class",
             "CHECK ((relation = ANY (ARRAY['residence'::text, ''::text])))"),
            ("spaces-only literal",
             "CHECK ((relation = ANY (ARRAY['   '::text])))"),
            ("tab-only literal",
             "CHECK ((relation = ANY (ARRAY['\t'::text])))"),
            ("invisible zero-width space literal alone",
             "CHECK ((relation = ANY (ARRAY['\u200b'::text])))"),
            ("leading and trailing whitespace around token",
             "CHECK ((relation = ANY (ARRAY[' residence '::text])))"),
            ("trailing whitespace beside valid class",
             "CHECK ((relation = ANY (ARRAY['residence'::text, 'role '::text])))"),
            ("embedded whitespace inside token",
             "CHECK ((relation = ANY (ARRAY['student role'::text])))"),
            ("trailing ZWSP Cf inside non-empty token",
             "CHECK ((relation = ANY (ARRAY['residence\u200b'::text])))"),
            ("leading BOM Cf inside non-empty token",
             "CHECK ((relation = ANY (ARRAY['\ufeffresidence'::text])))"),
            ("embedded ZWJ Cf inside non-empty token",
             "CHECK ((relation = ANY (ARRAY['res\u200didence'::text])))"),
            ("embedded bidi RLO Cf inside non-empty token",
             "CHECK ((relation = ANY (ARRAY['res\u202eidence'::text])))"),
            ("embedded NUL Cc inside non-empty token",
             "CHECK ((relation = ANY (ARRAY['res\x00idence'::text])))"),
            ("embedded BEL Cc inside non-empty token",
             "CHECK ((relation = ANY (ARRAY['res\x07idence'::text])))"),
            ("embedded ESC Cc inside non-empty token",
             "CHECK ((relation = ANY (ARRAY['res\x1bidence'::text])))"),
            ("embedded DEL Cc inside non-empty token",
             "CHECK ((relation = ANY (ARRAY['res\x7fidence'::text])))"),
            ("duplicate via trailing ZWSP Cf",
             "CHECK ((relation = ANY (ARRAY['residence'::text, 'residence\u200b'::text])))"),
        )
        for label, definition in bad_defs:
            with self.subTest(case=label), self.assertRaises(ValueError):
                parse_relation_law(definition)

        # Positive control: valid schema CHECK constraint parses cleanly.
        self.assertEqual(
            parse_relation_law(_DEFAULT_RELATION_LAW),
            ("registration", "residence", "role"),
        )

    def test_duplicate_class_tokens_exact_case_and_unicode_variants_are_refused(self):
        bad_defs = (
            ("exact duplicate pair",
             "CHECK ((relation = ANY (ARRAY['residence'::text, 'residence'::text])))"),
            ("non-adjacent exact duplicate",
             "CHECK ((relation = ANY (ARRAY['residence'::text, 'registration'::text, 'residence'::text])))"),
            ("case-variant duplicate Title",
             "CHECK ((relation = ANY (ARRAY['residence'::text, 'Residence'::text])))"),
            ("case-variant duplicate UPPER",
             "CHECK ((relation = ANY (ARRAY['ROLE'::text, 'role'::text])))"),
            ("NFKC fullwidth duplicate",
             "CHECK ((relation = ANY (ARRAY['role'::text, '\uff52\uff4f\uff4c\uff45'::text])))"),
            ("NFC vs NFD canonical duplicate",
             "CHECK ((relation = ANY (ARRAY['r\u00e9sidence'::text, 're\u0301sidence'::text])))"),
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
    monotonic Floor-4 `mirroring_began` scoping (#2285)."""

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
            (("registration", t_old), ("role", t_old)),
            "expired prior-term and pre-loaded future-term rows must not "
            "hide missing current-term coverage, and mirroring_began must "
            "stay monotonic across this tenant's mirror history",
        )

    def test_window_boundary_semantics_match_recipient_query(self):
        t_live = NOW - timedelta(hours=2)
        t_early = t_live - timedelta(days=5)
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
                      mirrored_at=t_early,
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
            (("registration", t_early),),
            "valid_to == window_start is excluded by half-open validity; "
            "valid_from == window_end and valid_to IS NULL are included",
        )

        # Flip both boundaries by 1 microsecond: registration now overlaps,
        # role now starts strictly after window_end.
        t_role_early = t_live - timedelta(days=3)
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
                      mirrored_at=t_role_early,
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
        self.assertEqual(aud2.coverage_gap, (("role", t_role_early),))

    def test_nightly_remirror_preserves_monotonic_floor4_clock_for_unpopulated_classes(self):
        """Per 0051, nightly SIS refreshes supersede old rows and insert fresh
        live rows. A nightly refresh of `residence` MUST NOT reset the Floor-4
        `since` clock of unpopulated `registration` / `role` from 180d ago to ~1h ago."""
        t_180d = NOW - timedelta(days=180)
        t_1h = NOW - timedelta(hours=1)
        rows = [
            # Historical superseded residence row from 180 days ago
            self._row("space-sup", "member-res-old", "residence",
                      valid_from=W0 - timedelta(days=180),
                      mirrored_at=t_180d,
                      superseded_at=t_1h,
                      mid="00000000-0000-4000-8000-00000000c001"),
            # Fresh nightly live residence row
            self._row("space-sup", "member-res-new", "residence",
                      valid_from=W0 - timedelta(days=30),
                      mirrored_at=t_1h,
                      mid="00000000-0000-4000-8000-00000000c002"),
            # Superseded registration row must still leave registration unpopulated
            self._row("space-sup", "member-reg-sup", "registration",
                      source="sis.registrar",
                      mirrored_at=NOW - timedelta(days=45),
                      superseded_at=NOW - timedelta(days=44),
                      mid="00000000-0000-4000-8000-00000000c003"),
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
        self.assertEqual([r.member_ref for r in aud.recipients], ["member-res-new"])
        self.assertEqual(
            aud.coverage_gap,
            (("registration", t_180d), ("role", t_180d)),
            "nightly SIS re-mirror must not reset unpopulated classes' Floor-4 "
            "`since` clock from 180d ago to 1h ago",
        )

    def test_total_term_rollover_outage_on_established_tenant_keeps_monotonic_since(self):
        """When an established campus experiences a total term-rollover / full
        feed outage (all 3 classes have 0 live in-window rows), `coverage_gap`
        must report all 3 classes with the tenant's historical `mirroring_began`
        (NOT `None`, which would disable §5.5's Floor-4 escalation clock)."""
        t0 = NOW - timedelta(days=80)
        rows = [
            self._row("space-none", "member-res-exp", "residence",
                      valid_from=W0 - timedelta(days=90),
                      valid_to=W0 - timedelta(days=1),
                      mirrored_at=t0,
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
            (("registration", t0), ("residence", t0), ("role", t0)),
            "total outage on an established tenant must keep monotonic "
            "mirroring_began T0 rather than erasing it to None",
        )

    def test_brand_new_tenant_with_no_ratified_mirror_history_reports_none_since(self):
        """Only a tenant that has genuinely never mirrored any ratified class
        has `since = None` (and another tenant's rows never bleed in)."""
        rows = [
            self._row("space-new", "member-t2", "residence",
                      tenant_id=_T_UNIT_2,
                      mirrored_at=NOW - timedelta(days=90),
                      mid="00000000-0000-4000-8000-00000000d101"),
            self._row("space-other", "member-other-rel", "non_ratified_class",
                      tenant_id=_T_UNIT_1,
                      mirrored_at=NOW - timedelta(days=60),
                      mid="00000000-0000-4000-8000-00000000d102"),
        ]
        cur = _FakeMembershipsCursor(
            rows, tenant_id=_T_UNIT_1, card_id=_CARD_UNIT)
        aud = resolve_people(
            cur,
            tenant_id=_T_UNIT_1,
            card_id=_CARD_UNIT,
            expansion=_expansion("space-new"),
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
        # Verify BOTH coverage SQL statements carry strict tenant_id and
        # relation = ANY(%s) scoping: populated adds supersession + window;
        # mirroring_began omits supersession + window to stay monotonic.
        cov_stmts = [
            (sql, params) for sql, params in cur.executed
            if "FROM spine.memberships" in sql
            and "entity_ref" not in sql
        ]
        self.assertEqual(len(cov_stmts), 2)
        pop_sql, pop_params = cov_stmts[0]
        self.assertIn("SELECT DISTINCT relation FROM spine.memberships", pop_sql)
        self.assertIn("tenant_id = %s", pop_sql)
        self.assertIn("superseded_at IS NULL", pop_sql)
        self.assertIn("relation = ANY(%s)", pop_sql)
        self.assertIn("valid_from <= %s", pop_sql)
        self.assertIn("(valid_to IS NULL OR valid_to > %s)", pop_sql)
        self.assertEqual(
            pop_params,
            (_T_UNIT_1, ["registration", "residence", "role"], W1, W0),
        )
        mir_sql, mir_params = cov_stmts[1]
        self.assertIn("SELECT min(mirrored_at) FROM spine.memberships", mir_sql)
        self.assertIn("tenant_id = %s", mir_sql)
        self.assertIn("relation = ANY(%s)", mir_sql)
        self.assertNotIn("superseded_at", mir_sql)
        self.assertNotIn("valid_from", mir_sql)
        self.assertNotIn("valid_to", mir_sql)
        self.assertEqual(
            mir_params,
            (_T_UNIT_1, ["registration", "residence", "role"]),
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
            (("registration", t_old), ("role", t_old)),
            "PG18 + spine_app must report coverage_gap for expired/future "
            "classes and keep monotonic mirroring_began isolated from T2",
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
                "ORDER BY created_at DESC LIMIT 1",
                (t1, card_t1),
            )
            payload = cur.fetchone()[0]
        self.assertEqual(payload["snapshot_id"], snap_id)
        self.assertEqual(payload["coverage_gap"], ["registration", "role"])

    def test_spine_app_nightly_remirror_and_window_boundaries_preserve_floor4_clock(self):
        t_edge = "00000000-0000-4000-8000-000000002283"
        card_edge = "00000000-0000-4000-8000-00002285c003"
        t_180d = NOW - timedelta(days=180)
        t_live = NOW - timedelta(hours=1)

        self._seed_tenant_and_card(t_edge, "alder-brook-2285",
                                   "Alder Brook College", card_edge)

        # residence: superseded 180d-old row + fresh nightly live row (valid_to IS NULL)
        self._seed_member(
            t_edge, "member-edge-res-old", "space-edge-2285", "residence",
            source="sis.housing", valid_from=W0 - timedelta(days=180),
            valid_to=None, mirrored_at=t_180d, superseded_at=t_live)
        self._seed_member(
            t_edge, "member-edge-res-live", "space-edge-2285", "residence",
            source="sis.housing", valid_from=W0 - timedelta(days=5),
            valid_to=None, mirrored_at=t_live)
        # registration: valid_to == window_start -> excluded (half-open)
        self._seed_member(
            t_edge, "member-edge-reg", "space-edge-2285", "registration",
            source="sis.registrar", valid_from=W0 - timedelta(days=30),
            valid_to=W0, mirrored_at=NOW - timedelta(days=25))
        # role: valid_from == window_end -> included (closed window)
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
        self.assertEqual(
            aud.coverage_gap,
            (("registration", t_180d),),
            "nightly re-mirror of residence must not reset registration's "
            "Floor-4 clock from 180d ago to 1h ago",
        )

    def test_spine_app_total_outage_keeps_monotonic_since_and_new_tenant_is_none(self):
        t_outage = "00000000-0000-4000-8000-000000002284"
        card_outage = "00000000-0000-4000-8000-00002285c004"
        t0 = NOW - timedelta(days=50)

        self._seed_tenant_and_card(t_outage, "birch-ridge-2285",
                                   "Birch Ridge College", card_outage)
        self._seed_member(
            t_outage, "member-outage-res", "space-outage-2285", "residence",
            source="sis.housing", valid_from=W0 - timedelta(days=60),
            valid_to=W0 - timedelta(days=1), mirrored_at=t0)
        self._seed_member(
            t_outage, "member-outage-reg", "space-outage-2285", "registration",
            source="sis.registrar", valid_from=W1 + timedelta(days=1),
            valid_to=None, mirrored_at=NOW - timedelta(days=2))
        self._seed_member(
            t_outage, "member-outage-role", "space-outage-2285", "role",
            source="sis.hr", valid_from=W0 - timedelta(days=20),
            valid_to=None, mirrored_at=NOW - timedelta(days=15),
            superseded_at=NOW - timedelta(days=10))

        with self.app.cursor() as cur:
            self._assert_restricted_role(cur)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (t_outage,))
            aud_outage = resolve_people(
                cur,
                tenant_id=t_outage,
                card_id=card_outage,
                expansion=_expansion("space-outage-2285"),
                window_start=W0,
                window_end=W1,
                now=NOW,
                freshness_threshold=FRESH,
            )

        self.assertEqual(aud_outage.recipients, ())
        self.assertEqual(
            aud_outage.coverage_gap,
            (("registration", t0), ("residence", t0), ("role", t0)),
            "established tenant in total feed outage must retain monotonic T0 "
            "so §5.5's Floor-4 clock never erases to None",
        )

        # Brand-new tenant with zero mirror rows reports since = None.
        t_brand_new = "00000000-0000-4000-8000-000000002285"
        card_new = "00000000-0000-4000-8000-00002285c005"
        self._seed_tenant_and_card(t_brand_new, "maple-vale-2285",
                                   "Maple Vale College", card_new)
        with self.app.cursor() as cur:
            self._assert_restricted_role(cur)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (t_brand_new,))
            aud_new = resolve_people(
                cur,
                tenant_id=t_brand_new,
                card_id=card_new,
                expansion=_expansion("space-new-2285"),
                window_start=W0,
                window_end=W1,
                now=NOW,
                freshness_threshold=FRESH,
            )

        self.assertEqual(aud_new.recipients, ())
        self.assertEqual(
            aud_new.coverage_gap,
            (("registration", None), ("residence", None), ("role", None)),
        )


if __name__ == "__main__":
    unittest.main()
