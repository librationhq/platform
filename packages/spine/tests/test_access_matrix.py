# G-16 · THE ACCESS MATRIX — AC-16's "GENERATED from the live role +
# surface registries (100% × 100%, CANNOT STALE)".
#
# **THE CRUX IS NOT THE GENERATION.** Enumerating every role × every
# surface and asking the privilege system for each cell is the easy half,
# and it genuinely cannot miss a surface. The hard half is what you
# ASSERT about a cell — and the tempting design, "each surface declares
# its intended access and the test checks reality matches", is **a
# hand-maintained list wearing a generated matrix's clothes**. It goes
# stale the first time someone adds a surface and forgets to declare it,
# and the test passes because there is nothing to compare against. That
# is this campaign's own recurring defect, and building it here would
# have made the cure an instance of the disease.
#
# **So the assertion is CHANGE-DETECTION over a generated corpus:**
#
#   - the matrix is GENERATED, so coverage is total by construction — a
#     new surface or role appears in it whether or not anyone remembers;
#   - every GRANTED cell is pinned WITH A REASON, so a new grant cannot
#     appear silently and adding one costs a sentence;
#   - **the TOTALS are pinned**, so a new surface carrying NO grants
#     still moves a number. This is the part that earns "cannot stale":
#     an ungranted surface is exactly the one a hand-written list omits
#     and never notices.
#
# **WHAT THIS CANNOT DO — stated here, before the green.**
#
#   1. It proves WHO MAY REACH a surface, never WHAT THE SURFACE SHOWS.
#      `console.queue`'s shield and `graph.edges`' quarantine are
#      read-time logic; this matrix would be equally green if a view
#      began projecting a reporter's name, so long as the same roles
#      could read it. Those are guarded elsewhere and must stay guarded
#      elsewhere.
#   2. It is CATALOG-SCOPED: it sees GRANTS, not RLS POLICIES. A table
#      with a grant and a correct policy and one with a grant and a
#      broken policy look identical here. The FORCE-RLS census in the
#      apply harness is the sibling guard and neither substitutes for
#      the other.
#   3. `has_table_privilege` answers at TABLE granularity. `0028`'s
#      COLUMN-level `input_refs` exclusion is invisible to this file,
#      and **the per-column privilege tests must stay.** Saying this
#      matters: a matrix that looks total invites the belief that it
#      covers everything underneath it.
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

PRIVILEGES = ("SELECT", "INSERT", "UPDATE", "DELETE")

#: Every GRANTED cell, with the reason it exists. `(role, schema.object,
#: privilege) -> why`. **The reason is not decoration.** The failure mode
#: this file must survive is the approval test that becomes a rubber
#: stamp — "it went red, update the expected value, move on" — and a cell
#: you cannot write a sentence for is a cell you should not be adding.
GRANTED = {
    ("spine_graph_owner", "spine.ontology_types", "SELECT"):
        "0033: the DEFINER views run as this owner, and `graph."
        "edge_expansion` projects the ontology's expansion law — the "
        "owner must be able to read the table its own view selects from.",
    ("spine_routing_reader", "graph.nodes", "SELECT"):
        "0031: routing enumerates entities through the gated view. The "
        "base table is deliberately NOT granted, which is what makes the "
        "epistemic-class gate a privilege rather than a filter.",
    ("spine_routing_reader", "graph.edges", "SELECT"):
        "0031/0033: routing reaches an owner THROUGH an edge, and this "
        "view is where the quarantine is enforced for both endpoints.",
    ("spine_routing_reader", "graph.releases", "SELECT"):
        "0033: routing must pick the release in force, and read it from "
        "`graph` — reading `spine.graph_releases` meant the code could "
        "only ever have run as something more privileged than the role "
        "the gate describes.",
    ("spine_routing_reader", "graph.edge_expansion", "SELECT"):
        "0033: the traversable edge set is DERIVED from the ratified "
        "ontology's `expands = routing_never` mark, never hardcoded, so "
        "routing needs to read the mark.",
    ("spine_graph_owner", "spine.graph_nodes", "SELECT"):
        "0031: `graph.nodes` is a DEFINER view and runs as this owner, "
        "so the owner must read the base table the view filters. **The "
        "owner therefore SEES the quarantine, and that is the design**: "
        "the class gate is enforced in the view's predicate, and the "
        "role that must not see through it is the routing reader — "
        "asserted separately below.",
    ("spine_graph_owner", "spine.graph_edges", "SELECT"):
        "0031/0033: same — `graph.edges` runs as this owner and its "
        "both-endpoints-visible predicate is evaluated with the owner's "
        "privileges.",
    ("spine_graph_owner", "spine.graph_releases", "SELECT"):
        "0033: `graph.releases` was added so routing could pick the "
        "release in force without USAGE on `spine`; its DEFINER runs as "
        "this owner.",
    ("spine_console_reader", "console.queue", "SELECT"):
        "0026: the operator queue, the console's primary surface. What "
        "it SHOWS — the minimization shield over reporter identity — is "
        "read-time logic this matrix cannot see and does not claim to.",
    ("spine_console_reader", "console.card_evidence", "SELECT"):
        "0028: evidence for one card. Its COLUMN-level exclusion of "
        "`input_refs` is invisible here (`has_table_privilege` is "
        "table-granular), which is why the per-column tests stay.",
    ("spine_console_reader", "console.intake_backlog", "SELECT"):
        "0030: the backlog counter the damper's operator view reads.",
    ("spine_graph_owner", "spine.releases", "SELECT"):
        "0039: `graph.releases` projects `ratified_at` so the release "
        "IN FORCE is the most recently RATIFIED one (a door measured "
        "the id sort inverting at v10). The registry is global — ids, "
        "kinds, dates; nothing tenant- or person-shaped.",
}

# 0136 exact cells: this non-login definer is a bounded writer, not a reader.
GRANTED.update({
    ('spine_graph_publisher', 'spine.graph_task_preflights', 'SELECT'):
        '0136: atomic publication validates exact DB-issued task-principal receipts; no caller assertion or alternate grant supplies readiness.',
    ('spine_graph_publisher', 'spine.graph_task_preflights', 'INSERT'):
        '0136: task_preflight appends a receipt only after actual restricted session_user/authority/policy/candidate checks; runtime direct minting is guarded.',
    ('spine_graph_publisher', 'spine.tenants', 'SELECT'):
        '0136: fixed definer routines read this tenant-scoped or vocabulary input; this grants no authority to enroll a seat or issue a permit.',
    ('spine_graph_publisher', 'spine.operators', 'SELECT'):
        '0136: fixed definer routines read this tenant-scoped or vocabulary input; this grants no authority to enroll a seat or issue a permit.',
    ('spine_graph_publisher', 'spine.ontology_types', 'SELECT'):
        '0136: fixed definer routines read this tenant-scoped or vocabulary input; this grants no authority to enroll a seat or issue a permit.',
    ('spine_graph_publisher', 'spine.derivation_rules', 'SELECT'):
        '0136: fixed definer routines read this tenant-scoped or vocabulary input; this grants no authority to enroll a seat or issue a permit.',
    ('spine_graph_publisher', 'spine.taxonomy_leaves', 'SELECT'):
        '0136: fixed definer routines read this tenant-scoped or vocabulary input; this grants no authority to enroll a seat or issue a permit.',
    ('spine_graph_publisher', 'spine.cards', 'SELECT'):
        '0136: fixed definer routines read this tenant-scoped or vocabulary input; this grants no authority to enroll a seat or issue a permit.',
    ('spine_graph_publisher', 'spine.impact_snapshots', 'SELECT'):
        '0136: fixed definer routines read this tenant-scoped or vocabulary input; this grants no authority to enroll a seat or issue a permit.',
    ('spine_graph_publisher', 'spine.send_policy', 'SELECT'):
        '0136: fixed definer routines read this tenant-scoped or vocabulary input; this grants no authority to enroll a seat or issue a permit.',
    ('spine_graph_publisher', 'graph.releases', 'SELECT'):
        '0136: fixed definer routines read this tenant-scoped or vocabulary input; this grants no authority to enroll a seat or issue a permit.',
    ('spine_graph_publisher', 'spine.graph_authorities', 'SELECT'):
        '0136: fixed definer routines read this tenant-scoped or vocabulary input; this grants no authority to enroll a seat or issue a permit.',
    ('spine_graph_publisher', 'spine.graph_authority_revocations', 'SELECT'):
        '0136: fixed definer routines read this tenant-scoped or vocabulary input; this grants no authority to enroll a seat or issue a permit.',
    ('spine_graph_publisher', 'spine.graph_publication_permits', 'SELECT'):
        '0136: fixed definer routines read this tenant-scoped or vocabulary input; this grants no authority to enroll a seat or issue a permit.',
    ('spine_graph_publisher', 'spine.graph_coverage_policies', 'SELECT'):
        '0136: fixed definer routines read this tenant-scoped or vocabulary input; this grants no authority to enroll a seat or issue a permit.',
    ('spine_graph_publisher', 'spine.releases', 'SELECT'):
        '0136: atomic publication reuses the existing live graph. Only the non-login non-member definer may insert; ALWAYS guards deny direct ordinary runtime publication.',
    ('spine_graph_publisher', 'spine.releases', 'INSERT'):
        '0136: atomic publication reuses the existing live graph. Only the non-login non-member definer may insert; ALWAYS guards deny direct ordinary runtime publication.',
    ('spine_graph_publisher', 'spine.graph_releases', 'SELECT'):
        '0136: atomic publication reuses the existing live graph. Only the non-login non-member definer may insert; ALWAYS guards deny direct ordinary runtime publication.',
    ('spine_graph_publisher', 'spine.graph_releases', 'INSERT'):
        '0136: atomic publication reuses the existing live graph. Only the non-login non-member definer may insert; ALWAYS guards deny direct ordinary runtime publication.',
    ('spine_graph_publisher', 'spine.graph_nodes', 'SELECT'):
        '0136: atomic publication reuses the existing live graph. Only the non-login non-member definer may insert; ALWAYS guards deny direct ordinary runtime publication.',
    ('spine_graph_publisher', 'spine.graph_nodes', 'INSERT'):
        '0136: atomic publication reuses the existing live graph. Only the non-login non-member definer may insert; ALWAYS guards deny direct ordinary runtime publication.',
    ('spine_graph_publisher', 'spine.graph_edges', 'SELECT'):
        '0136: atomic publication reuses the existing live graph. Only the non-login non-member definer may insert; ALWAYS guards deny direct ordinary runtime publication.',
    ('spine_graph_publisher', 'spine.graph_edges', 'INSERT'):
        '0136: atomic publication reuses the existing live graph. Only the non-login non-member definer may insert; ALWAYS guards deny direct ordinary runtime publication.',
    ('spine_graph_publisher', 'spine.graph_sources', 'SELECT'):
        '0136: immutable candidate, signature, publication or owned-task records are appended by fixed functions; runtime principals receive no table grant through this role.',
    ('spine_graph_publisher', 'spine.graph_sources', 'INSERT'):
        '0136: immutable candidate, signature, publication or owned-task records are appended by fixed functions; runtime principals receive no table grant through this role.',
    ('spine_graph_publisher', 'spine.graph_candidates', 'SELECT'):
        '0136: immutable candidate, signature, publication or owned-task records are appended by fixed functions; runtime principals receive no table grant through this role.',
    ('spine_graph_publisher', 'spine.graph_candidates', 'INSERT'):
        '0136: immutable candidate, signature, publication or owned-task records are appended by fixed functions; runtime principals receive no table grant through this role.',
    ('spine_graph_publisher', 'spine.graph_ratifications', 'SELECT'):
        '0136: immutable candidate, signature, publication or owned-task records are appended by fixed functions; runtime principals receive no table grant through this role.',
    ('spine_graph_publisher', 'spine.graph_ratifications', 'INSERT'):
        '0136: immutable candidate, signature, publication or owned-task records are appended by fixed functions; runtime principals receive no table grant through this role.',
    ('spine_graph_publisher', 'spine.graph_publications', 'SELECT'):
        '0136: immutable candidate, signature, publication or owned-task records are appended by fixed functions; runtime principals receive no table grant through this role.',
    ('spine_graph_publisher', 'spine.graph_publications', 'INSERT'):
        '0136: immutable candidate, signature, publication or owned-task records are appended by fixed functions; runtime principals receive no table grant through this role.',
    ('spine_graph_publisher', 'spine.graph_coverage_tasks', 'SELECT'):
        '0136: immutable candidate, signature, publication or owned-task records are appended by fixed functions; runtime principals receive no table grant through this role.',
    ('spine_graph_publisher', 'spine.graph_coverage_tasks', 'INSERT'):
        '0136: immutable candidate, signature, publication or owned-task records are appended by fixed functions; runtime principals receive no table grant through this role.',
    ('spine_graph_publisher', 'spine.graph_task_actions', 'SELECT'):
        '0136: immutable candidate, signature, publication or owned-task records are appended by fixed functions; runtime principals receive no table grant through this role.',
    ('spine_graph_publisher', 'spine.graph_task_actions', 'INSERT'):
        '0136: immutable candidate, signature, publication or owned-task records are appended by fixed functions; runtime principals receive no table grant through this role.',
    ('spine_graph_publisher', 'spine.graph_ratification_heads', 'SELECT'):
        '0136: the tenant-serialized ordinal counter advances inside atomic publication; no runtime membership, and direct runtime writes are guarded.',
    ('spine_graph_publisher', 'spine.graph_ratification_heads', 'INSERT'):
        '0136: the tenant-serialized ordinal counter advances inside atomic publication; no runtime membership, and direct runtime writes are guarded.',
    ('spine_graph_publisher', 'spine.graph_ratification_heads', 'UPDATE'):
        '0136: the tenant-serialized ordinal counter advances inside atomic publication; no runtime membership, and direct runtime writes are guarded.',
    ('spine_graph_owner', 'spine.graph_publications', 'SELECT'):
        '0136: graph.releases projects the serialized ordinal through its existing tenant-scoped definer view.',
})


class AccessMatrixTest(unittest.TestCase):
    """The whole role × surface × privilege space, asked of the catalog."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.roles = cls._roles()
        cls.surfaces = cls._surfaces()
        cls.matrix = cls._matrix()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    # ------------------------------------------------ the two registries

    @classmethod
    def _roles(cls):
        """Every application role. **Derived, and the exclusions are
        derived too** — `rolsuper` rather than a bootstrap username, and
        PostgreSQL's own predefined roles by their documented `pg_`
        prefix rather than by listing the ones this build happens to
        ship. "I will forget `pg_*` roles exist and the count will be
        wrong on a different PostgreSQL build" was written down before
        this file as something I expected to get wrong."""
        with cls.conn.cursor() as cur:
            cur.execute(
                "SELECT rolname FROM pg_roles WHERE NOT rolsuper "
                "AND rolname NOT LIKE 'pg\\_%' ORDER BY rolname")
            return [r[0] for r in cur.fetchall()]

    @classmethod
    def _surfaces(cls):
        """Every table and view in every non-system schema.

        **BOTH TABLES AND VIEWS**, because a DEFINER view is precisely
        the surface that grants access its base table denies — a matrix
        that skipped views would be blind to the entire console and
        graph read paths, which are the only way those roles reach
        anything at all.

        **THE SCHEMA LIST COMES FROM THE CATALOG.** "I will enumerate
        schemas by name and a future schema will be invisible" was the
        second thing written down as a predicted mistake; excluding
        `pg_*` and `information_schema` is the whole filter."""
        with cls.conn.cursor() as cur:
            cur.execute(
                "SELECT n.nspname, c.relname, c.relkind, c.relowner::regrole "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE c.relkind IN ('r','v','m','p') "
                "AND n.nspname NOT LIKE 'pg\\_%' "
                "AND n.nspname <> 'information_schema' "
                "ORDER BY n.nspname, c.relname")
            return [(f"{s}.{r}", kind, str(owner))
                    for s, r, kind, owner in cur.fetchall()]

    @classmethod
    def _matrix(cls):
        """role × surface × privilege, asked of the PRIVILEGE SYSTEM.

        **Never a query shape.** Whether a role can read a table is a
        question only the catalog can answer honestly; running a SELECT
        and seeing rows conflates the grant with the policy, and running
        one and seeing none conflates a denial with an empty table."""
        cells = {}
        with cls.conn.cursor() as cur:
            for role in cls.roles:
                for surface, _kind, _owner in cls.surfaces:
                    for priv in PRIVILEGES:
                        cur.execute(
                            "SELECT has_table_privilege(%s, %s, %s)",
                            (role, surface, priv))
                        cells[(role, surface, priv)] = cur.fetchone()[0]
        return cells

    # ------------------------------------------------ the assertions

    def test_the_matrix_is_NOT_VACUOUS(self):
        """A matrix computed over an empty registry passes every other
        check in this file. By now this guard is not optional — and it
        asserts a real FRACTION, not merely non-zero, because a guard
        that only forbids zero asks the wrong question."""
        self.assertGreaterEqual(len(self.roles), 4,
                                f"only {len(self.roles)} application roles "
                                "found — the role registry is not being read")
        self.assertGreaterEqual(len(self.surfaces), 40,
                                f"only {len(self.surfaces)} surfaces found — "
                                "the surface registry is not being read")
        self.assertEqual(
            len(self.matrix),
            len(self.roles) * len(self.surfaces) * len(PRIVILEGES),
            "the matrix is not the full product — some cell was skipped, "
            "which is exactly the hole a generated matrix exists to close")

    def test_every_GRANTED_cell_is_PINNED_with_a_reason(self):
        """The granted set, exactly. A new grant cannot appear silently,
        and removing one cannot pass unnoticed either — both directions,
        because a one-sided check is not a security test."""
        # **THE RUNTIME ROLE IS EXCLUDED HERE AND RULED BY RULE INSTEAD**
        # (test_the_RUNTIME_role_holds_exactly_its_RULE below). 0116's
        # spine_app is Q8's founder-ruled arc — "the app connects as a
        # NOBYPASSRLS role… the first thing that ever ships is the clean
        # thing" — and its grant is deliberately BROAD (capability broad,
        # isolation by RLS), so pinning its hundreds of cells one reason
        # at a time would be a hand-list of a generated fact: exactly the
        # shape this file exists to avoid. The READER roles stay pinned
        # cell by cell; the ONE runtime role is asserted against its own
        # generated rule, both directions.
        live = {cell for cell, ok in self.matrix.items() if ok
                and cell[0] != "spine_app"
                and not self._is_owner(cell)}
        pinned = set(GRANTED)
        appeared = live - pinned
        vanished = pinned - live
        self.assertEqual(
            appeared, set(),
            f"NEW GRANTS appeared that nobody wrote a reason for: "
            f"{sorted(appeared)}. If they are intended, add each to "
            "GRANTED with the sentence that justifies it.")
        self.assertEqual(
            vanished, set(),
            f"PINNED GRANTS are gone: {sorted(vanished)}. Either a "
            "migration revoked access something depends on, or the pin "
            "outlived its reason — say which.")

    def test_the_TOTALS_are_pinned_so_an_UNGRANTED_surface_still_MOVES_one(self):
        """**THIS IS THE CLAUSE THAT EARNS "CANNOT STALE".**

        The granted-set check above is blind to a surface nobody granted
        anything on — and that is precisely the surface a hand-written
        list omits and never notices. Pinning the counts means a new
        table moves a number even when its grant list is empty, so it
        cannot enter the system unremarked.

        The failure message says what a change MEANS rather than
        printing a diff, because the rubber-stamp failure mode is the
        one this file most has to survive."""
        self.assertEqual(
            len(self.surfaces), 99,
            f"the surface count moved to {len(self.surfaces)}. 0136 adds twelve "
            "tenant-scoped pipeline tables (87 + 12), including the exact task-preflight receipt store. A table or "
            "view entered or left the system. (85→87 on 2026-10-25, "
            "measured by maker 6622, is PG-1's spine.oncall_roster and "
            "spine.page_delivery_attempts, tenant-scoped, RLS-ENABLED and "
            "RLS-FORCED, no grant to any matrix role: PG-1 writes no GRANT. "
            "Before: 84→85 on 2026-09-30, measured "
            "by maker 4718, is 0128's spine.ride_back_asks — the ride-back "
            "ask's row, tenant-scoped, RLS-ENABLED and RLS-FORCED, GRANTED "
            "TO NO MATRIX ROLE: 0128 writes no GRANT, and spine_app's reach "
            "rides 0116's DEFAULT PRIVILEGES as 0127's tables' does. Before: "
            "76→84 on 2026-09-29 is 0127's "
            "eight spine.emergency_handoff* tables — the governed fictional "
            "emergency handoff. SEVEN are tenant-scoped, RLS-ENABLED "
            "and RLS-FORCED: emergency_handoff_artifacts, _heads, "
            "_revocations, emergency_handoffs, _attempts, _outbox and "
            "_permits. ONE is GLOBAL: emergency_handoff_settings, no "
            "tenant_id and no RLS, one provisional version-1 row of "
            "fourteen constants, twelve durations and two counts "
            "(max_starts, batch_limit). Its trigger eh_settings_immutable "
            "refuses UPDATE, DELETE and TRUNCATE; a second row is refused "
            "by the version column's PRIMARY KEY and its CHECK (version = "
            "1), not by the trigger. No tenant "
            "rows, no person data. ALL EIGHT GRANTED TO NO MATRIX ROLE: 0127 "
            "writes no GRANT, the owner is the migration identity, and "
            "spine_app's S/I/U reach on them rides 0116's DEFAULT PRIVILEGES "
            "— the ruled succession test_every_GRANTED_cell_is_PINNED drops "
            "by name, beside every owner cell — so their absence from every "
            "GRANTED cell is proven by that test staying green. Before: "
            "75→76 on 2026-09-15 is 0124's "
            "spine.ai_prose — G-14's first door, the P0 the founder put "
            "ahead of docket item 1: a model's paraphrase used to land in "
            "spine.ai_runs.output, which is immutable at rest (0007 R4), so "
            "a member's erasure reported SUCCESS while the paraphrase of "
            "her words stayed. This is the shreddable home, deliberately "
            "NOT in the immutable class. RLS-FORCED and tenant-isolated "
            "like every person-bearing table, and GRANTED TO NO MATRIX "
            "ROLE: the console owner holds COLUMN-level SELECT on "
            "(run_id, tenant_id, prose) only, which has_table_privilege "
            "cannot see — the same invisibility 0028's ai_runs grant has, "
            "and the reason the per-column tests stay. Before: 73→75 on "
            "2026-08-28 is 0120's "
            "spine.oncall_contacts + spine.pages — the page lane under the "
            "founder's \"Prep + on-call page\" + seam rulings: the one "
            "on-call human per campus and the page ledger. Both RLS-FORCED, "
            "tenant-isolated, and GRANTED TO NO MATRIX ROLE: the paging "
            "sweep and the acknowledgment write them as the owner identity "
            "like every other write path (spine_app's runtime defaults ride "
            "0116's ruled succession, outside this sweep), proven by their "
            "absence from every GRANTED cell. oncall_contacts holds one "
            "STAFF ref per campus and pages holds staff refs and clocks — "
            "no member data, ever. Before: 71→73 on 2026-08-20 is 0105's "
            "spine.ai_model_routing + spine.ai_model_prices — the mind's "
            "routes and prices as FOUNDER-RATIFIED ROWS (D-094; ratified on "
            "THE HANDOFF). GLOBAL like send_policy and provider_health, and "
            "BOTH GRANTED TO NO ROLE: `router.route_in_force`/"
            "`price_in_force` read them as the connected identity exactly as "
            "the fence reads send_policy, no application role holds anything "
            "on them, proven by their absence from every GRANTED cell. They "
            "hold a provider name, a vendor model id, a version label, a "
            "price and a cite — no tenant rows, no person data, ever. 0105 "
            "also adds ONE nullable COLUMN, spine.ai_runs.provider, which "
            "moves no surface. Before: 70→71 on 2026-08-17 is 0103's "
            "spine.notice_templates — the member-facing SENTENCES as a "
            "ratified release, D-086 piece 1. GLOBAL like 0005's six release "
            "tables and GRANTED TO NO ROLE: the store holds template text and "
            "slot NAMES only, never a person, and the application reads it as "
            "the connected role exactly as it reads spine.taxonomy_leaves. "
            "0103 also adds three COLUMNS to spine.notices and one FK, which "
            "move no surface but do move the internal-RI count in "
            "test_tenant_coherence by +2. Before: 69→70 is 0092's "
            "spine.operators — the seat's witnessed-name directory (the "
            "ascent to the pilot, arc 1). It carries bcrypt PASSWORD HASHES "
            "and is GRANTED TO NO ROLE: the login path reads it as the "
            "connection's own identity under RLS, and its absence from every "
            "GRANTED cell is proven by test_every_GRANTED_cell_is_PINNED — no "
            "application reader, least of all the console reader, can reach a "
            "hash. (60→61 was 0040's "
            "spine.work_orders — ungranted to every reader, which this "
            "matrix proves by its absence from GRANTED. 61→62→61 is "
            "0048/0049 net: `spine.assignments` and its console view "
            "came and went — a door refused the view for carrying a "
            "NAMED HUMAN tenant-wide — leaving §5.4's assignment on "
            "0007's `spine.assignment_states`, ungranted to every role "
            "and projected by nothing. 61→62 is 0050's "
            "`spine.memberships` — §5.5's SIS mirror, GRANTED TO NO "
            "ROLE AT ALL because the only lawful reader is the criteria "
            "engine's typed joins, which this matrix proves by its "
            "absence from every GRANTED cell. 62→63 is 0066's "
            "`spine.provider_health` — the durable provider breaker "
            "(founder ruling Q-14), a GLOBAL operational table GRANTED TO "
            "NO ROLE: its writes run as the owner identity like every other "
            "write path, and no application reader holds anything on it, "
            "proven by its absence from every GRANTED cell.) If a migration "
            "added it: confirm which roles may reach it (usually NONE — it "
            "should appear in no GRANTED cell), then move this number. "
            "65→67→66 is 0069's member_contacts + deliveries, then 0070 "
            "DROPPING deliveries into the ratified incumbent "
            "spine.delivery_projections (the D1 door's F5 — one delivery "
            "truth). member_contacts stays, GRANTED TO NO ROLE. Old: "
            "(G-23 D1: the contact mirror + the per-person honest-state "
            "machine) — both GRANTED TO NO ROLE, owner-identity writes "
            "only, proven by their absence from GRANTED. "
            "63→65 is 0067's spine.send_policy + spine.tenant_send_freeze "
            "(Q-22: the ratified cap + the kill switches) — BOTH GRANTED "
            "TO NO ROLE: the fence reads them as the owner identity like "
            "every write path, proven by their absence from GRANTED. "
            "66→67 is 0081's spine.channel_suppressions (Q-37: the "
            "endpoint-keyed opt-out an unmatched STOP needs) — GRANTED TO "
            "NO ROLE: the send mint reads it as the owner identity like "
            "member_contacts, proven by its absence from GRANTED. 67→68 "
            "is 0083's spine.send_freeze_episodes (Q-25 ruled card 7) — "
            "the kill switch's named-human episode log, GRANTED TO NO "
            "ROLE: 0083's triggers write it under the owner identity like "
            "every other write path, proven by its absence from GRANTED. "
            "68→69 is 0085's spine.send_classes (Q-20 topic axis, card 9 "
            "+ the orthogonal re-rule) — the six-class reference, GLOBAL "
            "+ GRANTED TO NO ROLE.)")
        self.assertEqual(
            len(self.roles), 6,
            f"the role count moved to {len(self.roles)}. 0136 adds the non-login "
            "spine_graph_publisher definer (5 + 1). A role is the "
            "widest possible change to who can reach anything; it does "
            "not move without a decision record. (4→5 on 2026-08-27 is "
            "0116's spine_app — THE RUNTIME ROLE, Q8's founder-ruled arc "
            "executed by THE THIRTEENTH COUNCIL's Movement 3: NOLOGIN "
            "NOSUPERUSER NOBYPASSRLS, the identity the application "
            "connects as from Gate A, on which the apply harness proves "
            "live that RLS BINDS — the wrong campus reads ZERO rows and "
            "a cross-campus write is refused by the policy itself. Its "
            "reach is ruled by test_the_RUNTIME_role_holds_exactly_its_"
            "RULE, not by the cell pins.)")
        # **FOUR THEN, AND THE DESIGN NOTE SAID FIVE.** I wrote "today
        # that is five, created across 0015, 0017 and 0031" from memory
        # while designing this file, and the catalog said four (it says
        # FIVE since 0116's ruled runtime role — the pin above). That is the
        # whole argument for generating the matrix instead of declaring
        # it: the first number I asserted about the role registry, in a
        # document written to be careful, was wrong.

    def test_NO_application_role_may_WRITE_anywhere(self):
        """Reader roles never write; 0136's exact definer cells are explicit.

        The non-login publisher is the only additional writer. Its granted
        cells are enumerated above with reasons; no role-wide exception can
        hide a new table privilege.

        **Ownership is derived from `pg_class.relowner`, not from a name
        list**, because an owner holds every privilege implicitly and
        excluding owners by naming them would re-introduce the
        hand-maintained list this file exists to avoid."""
        # spine_app is NOT in this sweep, by the ruled succession: it is
        # the RUNTIME identity (Q8/0116), and the runtime's writes ARE the
        # application's own — intake, the worker's organs, the seals —
        # RLS-bound and refused cross-campus by the policy's WITH CHECK
        # (proven live in the harness). The law this test keeps is
        # untouched for every READER role: a reader that writes is still
        # a design change needing a decision. spine_app's exact write
        # surface (INSERT+UPDATE, never DELETE) is held by the RULE test.
        writes = {cell for cell, ok in self.matrix.items()
                  if ok and cell[2] != "SELECT" and cell[0] != "spine_app"
                  and not self._is_owner(cell)}
        authorized = {cell for cell in GRANTED
                      if cell[0] == "spine_graph_publisher" and cell[2] != "SELECT"}
        self.assertEqual(
            writes, authorized,
            f"application WRITE privileges differ from the exact publisher cells: {sorted(writes)}. "
            "Every role here is a reader; a writable cell is a design "
            "change that needs a decision, not a GRANT.")

    def test_publisher_lock_columns_are_exact_and_grant_no_table_update(self):
        # has_table_privilege does not see singleton column UPDATE grants.
        # Both grants exist solely for locking SELECT; the card refusal and
        # task immutability guards deny real mutation in behavioral witnesses.
        with self.conn.cursor() as cur:
            cur.execute("SELECT n.nspname||'.'||c.relname,a.attname FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname NOT LIKE 'pg_%' AND n.nspname<>'information_schema' AND c.relkind IN ('r','v','m','p') AND a.attnum>0 AND NOT a.attisdropped AND has_column_privilege('spine_graph_publisher',c.oid,a.attnum,'UPDATE') AND NOT has_table_privilege('spine_graph_publisher',c.oid,'UPDATE') ORDER BY 1,2")
            self.assertEqual(cur.fetchall(),[('spine.cards','card_id'),('spine.graph_coverage_tasks','task_id')])
        for table, column in (('cards','card_id'),('graph_coverage_tasks','task_id')):
            with self.subTest(table=table),self.conn.cursor() as cur:
                cur.execute("SELECT attname FROM pg_attribute WHERE attrelid=%s::regclass AND attnum>0 AND NOT attisdropped AND has_column_privilege('spine_graph_publisher',attrelid,attnum,'UPDATE') ORDER BY attname",('spine.'+table,))
                self.assertEqual(cur.fetchall(),[(column,)])
                cur.execute("SELECT has_table_privilege('spine_graph_publisher',%s,'UPDATE')",('spine.'+table,))
                self.assertFalse(cur.fetchone()[0])

    def test_the_RUNTIME_role_holds_exactly_its_RULE(self):
        """**THE FIFTH ROLE, RULED BY RULE — generated, both directions.**
        0116's design sentence is one line: capability broad, isolation
        by RLS. This asserts that sentence as a fact over EVERY surface:
        spine.* → SELECT+INSERT+UPDATE and NEVER DELETE (the stores are
        INSERT-only by trigger, and a role that cannot DELETE at all is
        one fewer thing a compromised app can try); intake_meta.* →
        S/I/U/D (the damper's own person-blind cache, whose window reset
        deletes by design); console.* and graph.* → SELECT only. Both directions, so a widening (a DELETE
        appearing anywhere, a write appearing on a read surface) and a
        narrowing (a spine table the app can no longer serve) each move
        this test the day they happen."""
        mismatches = []
        for surface, _kind, _owner in self.surfaces:
            schema = surface.split(".")[0]
            if schema == "spine":
                want = {"SELECT": True, "INSERT": True,
                        "UPDATE": True, "DELETE": False}
            elif schema == "intake_meta":
                # the damper's own cache: dedup hashes that cannot
                # identify a person (0011) and expiring device meta
                # (0004). DELETE is lawful HERE and only here — the
                # window reset deletes expired keys by design; spine
                # stays the schema the runtime cannot DELETE in.
                want = {"SELECT": True, "INSERT": True,
                        "UPDATE": True, "DELETE": True}
            else:  # console, graph — read surfaces
                want = {"SELECT": True, "INSERT": False,
                        "UPDATE": False, "DELETE": False}
            for priv, expect in want.items():
                got = self.matrix[("spine_app", surface, priv)]
                if got != expect:
                    mismatches.append((surface, priv, got))
        self.assertEqual(
            mismatches, [],
            "spine_app's reach drifted from 0116's ruled rule "
            "(spine=S/I/U never DELETE; intake_meta=S/I/U/D; "
            "console/graph=SELECT only): "
            f"{mismatches}. A widening is a new power needing its "
            "restraint in the same breath; a narrowing is an app that "
            "can no longer serve its own campus.")

    def test_the_ROUTING_READER_cannot_reach_the_BASE_TABLES_it_reads_through(self):
        """The matrix's own witness that the gate is structural.

        Generated coverage proves a cell was ASKED; it does not prove
        the answer means anything. This asserts the one shape the whole
        graph design rests on: the routing role reaches `graph.*` and
        **cannot** reach the `spine.graph_*` tables underneath — so the
        epistemic-class quarantine is a privilege, not a filter it might
        merely have declined to walk around."""
        base = [s for s, _k, _o in self.surfaces
                if s.startswith("spine.graph_")]
        self.assertGreaterEqual(len(base), 3,
                                "the base graph tables were not found, so "
                                "this test proves nothing")
        for surface in base:
            for priv in PRIVILEGES:
                self.assertFalse(
                    self.matrix[("spine_routing_reader", surface, priv)],
                    f"the routing role holds {priv} on {surface} — the "
                    "class gate would be a filter it agreed to respect")

    # ------------------------------------------------ helpers

    @classmethod
    def _owners(cls):
        return {surface: owner for surface, _kind, owner in cls.surfaces}

    def _is_owner(self, cell):
        role, surface, _priv = cell
        return self._owners().get(surface) == role


if __name__ == "__main__":
    unittest.main()
