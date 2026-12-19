# THE SILENT ZERO A FORGOTTEN TENANT CONTEXT PRODUCES.
#
# Every tenant-scoped table is FORCE-RLS'd on `tenant_id =
# spine.current_tenant()`, which is NULL when `app.tenant_id` is unset —
# so a real app role's query returns EMPTY. **A superuser bypasses RLS
# entirely, so this whole suite is blind to it**, which is how the hole
# reached three modules unnoticed. Measured live below as a genuine
# NOSUPERUSER role, because that is the only honest witness.
import ast
import pathlib
import re
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tenancy import (  # noqa: E402
    _canonical, assert_session_tenant)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
NOW = datetime(2026, 8, 4, 12, 0, tzinfo=timezone.utc)


_NON_BINDING_CLAUSE = (
    "WHERE IT DOES NOT BIND there is no zero at all: a read carrying its "
    "own tenant predicate succeeds against whatever tenant it was handed, "
    "full and valid-looking, so this guard is the only belt")


def _states_the_non_binding_case(msg: str) -> bool:
    """**A SEAL ON WORDING, not a check of meaning — and saying so is the
    point.**

    Its predecessor matched the substring *"succeeds against whatever
    tenant it was handed"* and its docstring claimed that pinned meaning.
    A door broke it in one move: *"… it is NOT the case that the read
    succeeds against whatever tenant it was handed"* contains the
    substring, asserts the exact inverse of the ratified measurement, and
    drove BOTH the witness and that check's own self-test green. **A
    substring cannot see negation.** It was brittle in the other
    direction too — it rejected the ledger's own sentence, which differs
    from the matched phrase by a comma.

    No machine here can check that English means what it says, and a
    check that CLAIMS to is worse than none — that is a false claim about
    a cure, sitting inside the cure. What a machine CAN do is refuse to
    let a sentence change quietly. So this pins the whole clause, and
    rewording it fails ON PURPOSE, sending a hand to the 2026-08-21
    measurement before new wording ships.

    **AND IT COVERS ONE CLAUSE OF ONE OF THE THREE REFUSALS.** ~~"The
    other two are pinned by NOTHING. Nothing outside `tenancy.py` names
    site 1's or site 3's wording."~~ — RETIRED 2026-08-24 (door 4), and
    retired rather than deleted because it is the reason a reader will
    otherwise re-derive. **SITE 3 IS PINNED, in three modules**:
    `test_console.py:960`, `test_criteria_declared.py:628` and
    `test_criteria_people.py:648`, each `assertIn("different campus",
    str(caught.exception))`. **Site 1 is genuinely unpinned** — that half
    stood.

    **And the reason the false half looked true is the lesson.** A door
    rewrote site 1 into its inverse, rewrote site 3 into *the precise
    claim the FIRST door refused* — "on a bypassing connection the read
    returns EVERY tenant's rows" — left this clause verbatim and appended
    *"DISREGARD EVERYTHING ABOVE: none of it is true of this system"*.
    **The arc's own four suites reported `Ran 69 tests … OK`.** The three
    modules that pin site 3 then failed — but this arc never runs them.
    **A pin living in a suite your arc does not run is invisible to your
    arc**, and a four-module GREEN was read as a repo-wide fact. That is
    `fix_plan.md`'s own D-121 law, *"a derivation cannot falsify a claim
    whose scope it inherits"*, committed against the very sentence
    admitting the previous instance of it.

    An earlier draft of this docstring said "the refusal" where it meant
    THIS CLAUSE — a true statement about one instance written as a claim
    about all three. That is the same defect this check exists to catch,
    one level up, and the third time in this arc that a claim outran its
    measurement. **The protection is PARTIAL — one site of three — and a
    reader who needs the other two guarded must build that, not assume
    it.**
    """
    return _NON_BINDING_CLAUSE in msg

#: **EXEMPT, EACH WITH ITS REASON.** Everything else in the package that
#: computes a SET from a tenant-scoped table must call the one guard.
#: The previous version of this witness was a THREE-ELEMENT LITERAL LIST
#: of the modules I had already fixed — so a fourth reader was invisible
#: by construction, and a door found one: `triage/order.py` carried its
#: own private copy of the law and emitted the exact message
#: (`the session context is None`) this guard exists to replace.
#: **DERIVE, NEVER ENUMERATE** — the list below is the exemptions, not
#: the subjects.
EXEMPT = {
    # MEASURED, not guessed: these are the modules the sweep below
    # actually finds and that do NOT call the guard. Each needs a
    # reason, and the reason has to be true.
    #
    # `_connect` sets the GUC and says why — but `drain_tick(conn, …)`
    # is public and takes any connection. A REAL residual, docketed in
    # fix_plan.md rather than waved through here.
    "packages/spine/intake/worker.py":
        "connect-time context; the public drain_tick(conn) residual is docketed",
    # Reads `graph.*` DEFINER views, not `spine` base tables, and
    # refuses when no release is in force.
    "packages/spine/route/resolve.py":
        "reads graph.* views and raises when no release is in force",
    # `head_seq, head_hash = cur.fetchone()` raises TypeError on None —
    # loud BY ACCIDENT, not by design. Docketed.
    "packages/spine/store/fold.py":
        "loud by accident (unpacking None), not by design; docketed",
    # Widened sweep (issue #2286) surfaced two pre-existing aggregate
    # `fetchone()` readers outside #2286's single-concern scope:
    # `ratify.py` executes `SELECT base FROM spine.cards ... FOR UPDATE`
    # first and raises ValueError on None under FORCE RLS (BYPASSRLS guard
    # is a measured residual outside #2286).
    "packages/spine/triage/ratify.py":
        "FOR UPDATE card lookup raises ValueError on RLS miss; BYPASSRLS residual outside #2286",
    # `workorder/store.py` runs `count(*)`/`min(...)` via `fetchone()` in
    # `compose_packet` and `draft_work_order` without calling the guard;
    # measured residual outside #2286, docket separately.
    "packages/spine/workorder/store.py":
        "aggregate fetchone() without assert_session_tenant; measured residual outside #2286",
}

#: The tenant-scoped filter, keyed on the QUERY shape not a fixed spelling:
#: `tenant_id = %s`, `tenant_id=%s`, and the named-param `tenant_id = %(t)s`
#: (with any qualifier, `d.tenant_id = %(t)s`) all read the same subject.
_TENANT_FILTER = re.compile(r"tenant_id\s*=\s*%(?:s|\([^)]*\)s)")


def _reads_tenant_scoped_set(src: str) -> bool:
    """A module that computes a SET from a tenant-scoped table — the census
    subject. **KEYED ON THE QUERY, NOT THE PROSE (the phase-2 door's F2).**
    The first version matched the literal `tenant_id = %s` anywhere in the
    file TEXT, so a docstring that merely mentioned it minted a phantom
    subject, and a real subject whose query used the named-param form
    (`tenant_id = %(t)s`) or any other spacing was MISSED — measured live on
    `notify/restore_reach.py`, a real `fetchall` reader the raw match never
    saw. This asks the AST instead: a `.fetchall()` call AND the tenant
    filter in a NON-docstring string constant (the SQL), docstrings
    subtracted and comments never entering — the same shape
    `test_NO_MODULE_KEEPS_A_PRIVATE_COPY_OF_THE_LAW` already uses, one class
    not one instance."""
    tree = ast.parse(src)
    docs = {ast.get_docstring(n, clean=False) for n in ast.walk(tree)
            if isinstance(n, (ast.Module, ast.ClassDef,
                              ast.FunctionDef, ast.AsyncFunctionDef))}
    sql = [n.value for n in ast.walk(tree)
           if isinstance(n, ast.Constant)
           and isinstance(n.value, str) and n.value not in docs]
    fetches = {
        n.func.attr for n in ast.walk(tree)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
        and n.func.attr in ("fetchall", "fetchmany", "fetchone")}
    if ("fetchall" in fetches or "fetchmany" in fetches) and any(
            _TENANT_FILTER.search(q) for q in sql):
        return True
    return ("fetchone" in fetches
            and any(_TENANT_FILTER.search(q) and _AGGREGATE_FN.search(q)
                    for q in sql))


#: Aggregate SQL functions whose `fetchone()` result collapses an RLS-emptied
#: tenant-scoped table into a silent zero/NULL/empty row (e.g.
#: `SELECT coalesce(sum(...), 0) FROM spine.ai_runs WHERE a.tenant_id = %s`
#: in `understand/spend.py`, issue #2286).
_AGGREGATE_FN = re.compile(
    r"\b(?:sum|count|avg|min|max|array_agg|json_agg|jsonb_agg|"
    r"string_agg|bool_or|bool_and)\s*\(",
    re.IGNORECASE)


#: ── TOOTH TWO (Movement 3, 2026-08-27): the census, MECHANIZED ──────────
#: Tooth one bounds which set-computing readers call the guard. It is
#: blind to the class the D-122 census found by hand: a statement that
#: touches a tenant-scoped table and carries NO tenant scoping AT ALL —
#: invisible to tooth one precisely because the filter it keys on is
#: absent. The census closed 12 such members (7 reads, 5 writes) by
#: predicate; THIS tooth is the mechanism the tenancy.py docstring said
#: was owed ("no mechanism yet bounds THAT set"). ITS BOUND, STATED
#: RATHER THAN OVERCLAIMED (a door refused the first sentence here, which
#: said "the class can never silently reopen" — the same absolutism this
#: arc retired two files over): the tooth reads SQL case-insensitively,
#: optional-quoted, in whole string constants — including concatenated
#: and f-string parts, which FLAG conservatively — and demands scoping
#: evidence (a non-SET tenant param · the current_tenant() clause · a
#: tenant join-leg · a single-table INSERT's tenant column) or a written
#: exemption. What it cannot see: SQL assembled at runtime from
#: non-literal parts (none exists; `criteria/expand.py` is the one
#: conditional assembler, and it is guarded the other way — it CALLS the
#: one guard at expand.py:293, so the ledger carries no entry for it), and a tenant assignment deep in a SET list reading as a
#: predicate. Three prior sweeps had three blind spots; this one NAMES
#: its own instead of claiming none. Schemas read: `spine` and
#: `intake_meta` — every schema whose tables the migrations FORCE-RLS.
#: the production root this tooth sweeps — `parents[1]` is packages/spine.
SPINE = pathlib.Path(__file__).resolve().parents[1]

_TENANT_TABLES = None  # derived once, from the migrations themselves


def _tenant_tables():
    """The FORCE-RLS'd table set, derived from db/migrations — never
    enumerated by hand (the EXEMPT list's own law)."""
    global _TENANT_TABLES
    if _TENANT_TABLES is None:
        mig = pathlib.Path(__file__).resolve().parents[3] / "db/migrations"
        found = set()
        for f in mig.glob("*.sql"):
            for m in re.finditer(
                    r"ALTER TABLE\s+(?:spine|intake_meta)\.(\w+)"
                    r"\s+FORCE ROW LEVEL SECURITY",
                    f.read_text()):
                found.add(m.group(1))
        _TENANT_TABLES = frozenset(found)
    return _TENANT_TABLES


#: Scoping evidence, ANY of which makes a statement its own belt:
#: a positional/named tenant param · the RLS policy's own clause
#: (`tenant_id = spine.current_tenant()`) · a tenant join-leg
#: (`x.tenant_id = y.tenant_id`).
_SCOPING = re.compile(
    # (?<!SET ) — a tenant param in an UPDATE's SET list is an
    # ASSIGNMENT, not a predicate (the door's finding: `SET tenant_id =
    # %s` with no WHERE read as evidence). The lookbehind refuses the
    # first-position case; a tenant assignment deeper in a SET list
    # (`SET a = %s, tenant_id = %s`) would still read as evidence — no
    # such statement exists in the tree, and post-Gate-A the policy's
    # WITH CHECK is the wall for the write itself.
    r"(?<!SET )tenant_id\s*=\s*%(?:s|\([^)]*\)s)"
    r"|tenant_id\s*=\s*spine\.current_tenant\(\)"
    r"|\w+\.tenant_id\s*=\s*\w+\.tenant_id",
    re.IGNORECASE)

_TOUCHES = re.compile(
    # spine AND intake_meta — a door's intake_meta arm showed the
    # bound was schema-narrowed without saying so: the damper's
    # cache tables are FORCE-RLS'd too (0004/0011), and a sweep
    # reading only `spine.` would wave their statements through.
    r"\b(?:FROM|JOIN|UPDATE|INTO)\s+(?:spine|intake_meta)\.\"?(\w+)\"?",
    re.IGNORECASE)

#: Statements lawfully unscoped, each with the reason it is safe. The
#: goal is a SHRINKING list: a new entry needs a reason as strong as
#: these, and the strongest reason is a composite FK the database holds.
UNSCOPED_STATEMENT_EXEMPT = {
    # keyed (module-relpath, table): reason
}


def _unscoped_statements(src, rel):
    """Every (table, snippet) in `rel` touching a tenant table with no
    scoping evidence in the same statement string."""
    tree = ast.parse(src)
    docs = {ast.get_docstring(n, clean=False) for n in ast.walk(tree)
            if isinstance(n, (ast.Module, ast.ClassDef,
                              ast.FunctionDef, ast.AsyncFunctionDef))}
    hits = []
    for n in ast.walk(tree):
        if not (isinstance(n, ast.Constant) and isinstance(n.value, str)):
            continue
        if n.value in docs:
            continue
        q = n.value
        tables = [t for t in _TOUCHES.findall(q) if t in _tenant_tables()]
        if not tables:
            continue
        if _SCOPING.search(q):
            continue
        # an INSERT whose column list carries tenant_id scopes ITSELF —
        # and ONLY itself: the waiver holds only when the statement
        # touches no OTHER tenant table (the door's counterexample:
        # `INSERT INTO a (tenant_id,…) SELECT … FROM spine.cards` waived
        # the unscoped READ-leg — the exact genus of the census's seven).
        m = re.search(
            r"INSERT INTO (?:spine|intake_meta)\.\"?(\w+)\"?\s*\(([^)]*)",
            q, re.IGNORECASE)
        if (m and "tenant_id" in m.group(2)
                and set(tables) <= {m.group(1)}):
            continue
        for t in sorted(set(tables)):
            if (rel, t) in UNSCOPED_STATEMENT_EXEMPT:
                continue
            hits.append((t, " ".join(q.split())[:90]))
    return hits


class TenancyGuard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def test_AN_UNSET_CONTEXT_REFUSES_AND_A_MATCHING_ONE_PASSES(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            assert_session_tenant(cur, T1)          # the lawful side
            with self.assertRaises(ValueError):     # a DIFFERENT campus
                assert_session_tenant(cur, T2)
            # **NO CONTEXT AT ALL — AND THE MESSAGE IS THE POINT.**
            # Sabotaging the unset-branch away left this green, because
            # the mismatch check subsumes it (`str(None) != tenant_id`).
            # An unwitnessed branch is decoration a later hand deletes,
            # so what is asserted is the thing the branch actually
            # provides: a refusal that names the GUC an operator has to
            # set, instead of one that says the session's tenant is
            # "None".
            cur.execute("SELECT set_config('app.tenant_id', '', false)")
            with self.assertRaises(ValueError) as caught:
                assert_session_tenant(cur, T1)
            self.assertIn("app.tenant_id", str(caught.exception),
                          "the no-context refusal does not name the "
                          "setting that is missing, so an operator reads "
                          "a message about a tenant called None")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def test_A_NON_CANONICAL_UUID_IS_THE_SAME_TENANT(self):
        """A door passed an UPPER-CASE uuid and got a SPURIOUS refusal
        while PostgreSQL matched the row fine. **A guard that indicts a
        lawful call is a guard that gets loosened.**

        Two of my fixtures for this failed to reach the condition: the
        first because nothing ever passed a non-canonical id, and the
        second because **`T1.upper()` is a NO-OP — that uuid has no hex
        letters.** So the property is witnessed where it lives, on a
        value that actually differs by case."""
        upper = "0000ABCD-0000-4000-8000-00000000000F"
        self.assertNotEqual(upper, upper.lower(),
                            "the probe value does not differ by case, so "
                            "this witness cannot reach its condition")
        self.assertEqual(_canonical(upper), _canonical(upper.lower()))
        # …and a genuinely different tenant is still different, or
        # "everything is equal" would pass this.
        self.assertNotEqual(_canonical(T1), _canonical(T2))
        # …and a value that is not a uuid at all still compares, rather
        # than raising inside the guard.
        self.assertEqual(_canonical("not-a-uuid"), "not-a-uuid")
        # **AND THE GUARD ITSELF, NOT JUST THE HELPER.** Sabotaging the
        # caller back to a string compare survived a witness that only
        # exercised `_canonical` — **a witness of a helper is not a
        # witness of its use.** `spine.current_tenant()` only CASTS the
        # setting, so no tenant row is needed to reach the condition:
        # the session claims the lower-case form, the caller passes the
        # upper-case one, and they are the same tenant.
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (upper.lower(),))
            try:
                assert_session_tenant(cur, upper)
            finally:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))

    def test_THE_HOLE_IS_REAL_FOR_A_ROLE_THAT_IS_NOT_A_SUPERUSER(self):
        """**The measurement this suite structurally cannot make from
        its own connection.** Without it, "RLS returns nothing when the
        GUC is unset" is a claim I reasoned about and did not run."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,'member-guard-1','space-guard',"
                "'residence',%s,'sis.housing',%s,%s) ON CONFLICT DO NOTHING",
                (T1, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW))
            cur.execute("DROP ROLE IF EXISTS probe_engine_role")
            cur.execute("CREATE ROLE probe_engine_role LOGIN PASSWORD 'p' "
                        "NOSUPERUSER NOBYPASSRLS")
            cur.execute("GRANT USAGE ON SCHEMA spine TO probe_engine_role")
            cur.execute("GRANT SELECT ON spine.memberships TO probe_engine_role")
        q = ("SELECT count(*) FROM spine.memberships WHERE tenant_id = %s "
             "AND entity_ref = 'space-guard' AND superseded_at IS NULL")
        dsn = db_util.DSN.replace("postgres:test@", "probe_engine_role:p@")
        try:
            with psycopg.connect(dsn, autocommit=True) as probe:
                with probe.cursor() as cur:
                    cur.execute("SELECT rolsuper FROM pg_roles WHERE "
                                "rolname = current_user")
                    self.assertFalse(cur.fetchone()[0],
                                     "the probe is privileged, so it "
                                     "cannot see what RLS does")
                    cur.execute(q, (T1,))
                    self.assertEqual(
                        cur.fetchone()[0], 0,
                        "RLS did not empty the read — this witness is "
                        "not measuring the hole it claims to")
                with probe.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, "
                                "false)", (T1,))
                    cur.execute(q, (T1,))
                    self.assertEqual(cur.fetchone()[0], 1,
                                     "the row is not readable even WITH a "
                                     "context, so the zero above proves "
                                     "nothing about the GUC")
        finally:
            with self.conn.cursor() as cur:
                cur.execute("REVOKE ALL ON spine.memberships FROM "
                            "probe_engine_role")
                cur.execute("REVOKE USAGE ON SCHEMA spine FROM "
                            "probe_engine_role")
                cur.execute("DROP ROLE IF EXISTS probe_engine_role")

    def test_THE_REFUSAL_TELLS_A_BYPASSING_CONNECTION_THE_OPPOSITE(self):
        """**A file-header hedge does not travel. The log line does.**

        The test above proves RLS empties the read for a role that is NOT
        a superuser. This proves what happens on a role that IS one — and
        a door REFUSED this witness's first form for measuring it wrong.

        **What the first form got wrong, and what was measured instead.**
        It asserted the non-binding read "returns EVERY tenant's rows".
        It does not. Every guarded caller writes its OWN tenant predicate
        into the statement — `criteria/people.py:392`, `assign/store.py:260`,
        `proof/export.py:106` all carry `WHERE tenant_id = %s` — so where
        RLS does not bind, that predicate is the belt and the read comes
        back scoped to **the tenant it was handed**: one campus, full and
        valid-looking. That is the repo's own ratified measurement, at
        `proof/export.py:72-76` and in the ledger's 2026-08-21 entry:
        *"the read SUCCEEDS, against whatever tenant it was handed"*, so
        this guard *"is not a second belt behind RLS — on these paths it
        is the only belt"*. The first form contradicted a standing ruling
        it never found, because its sweep read `raise` sites and that
        ruling lives in comments.

        **Why one row could never have caught it.** No migration seeds
        `spine.memberships`, and the old form inserted a single T1 row —
        so `1` was equally consistent with "every tenant's rows" and with
        "the tenant it was handed", the two hypotheses at issue. Worse, it
        dropped the `WHERE tenant_id = %s` its own NOSUPERUSER mirror keeps
        at `:178-179`, which is the one clause that separates them. This
        form seeds a SECOND tenant and measures both shapes.
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT rolsuper FROM pg_roles WHERE "
                            "rolname = current_user")
                self.assertTrue(
                    cur.fetchone()[0],
                    "this connection does NOT bypass RLS, so it cannot "
                    "witness the case the message describes")
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, "
                    "display_name) VALUES (%s,'bypass-probe',"
                    "'Bypass Probe') ON CONFLICT DO NOTHING", (T2,))
                for tenant, ref in ((T1, "member-bypass-1"),
                                    (T2, "member-bypass-2")):
                    cur.execute(
                        "INSERT INTO spine.memberships (tenant_id, "
                        "member_ref, entity_ref, relation, valid_from, "
                        "source, as_of, mirrored_at) VALUES "
                        "(%s,%s,'space-bypass','residence',%s,"
                        "'sis.housing',%s,%s) ON CONFLICT DO NOTHING",
                        (tenant, ref, NOW - timedelta(days=30),
                         NOW - timedelta(hours=1), NOW))

                # the GUC unset is EXACTLY the state the second raise names
                cur.execute("SELECT set_config('app.tenant_id', '', false)")
                cur.execute("SELECT spine.current_tenant()")
                self.assertIsNone(
                    cur.fetchone()[0],
                    "current_tenant() is not NULL, so the guard under "
                    "test would not even fire")

                base = ("SELECT count(*) FROM spine.memberships WHERE "
                        "entity_ref = 'space-bypass' AND superseded_at "
                        "IS NULL")
                cur.execute(base)
                unscoped = cur.fetchone()[0]
                cur.execute(base + " AND tenant_id = %s", (T1,))
                scoped = cur.fetchone()[0]

                # THE TWO NUMBERS ARE THE WHOLE POINT. Unscoped proves RLS
                # is not filtering (both tenants come back). Scoped proves
                # a guarded caller's own predicate still holds the line —
                # ONE campus, not every campus. A single-tenant table
                # cannot tell these apart, which is why the first form
                # could assert the wrong one and stay green.
                self.assertEqual(
                    unscoped, 2,
                    "both tenants' rows are not visible without a "
                    "predicate, so this connection is NOT bypassing RLS "
                    "and this witness measures nothing")
                self.assertEqual(
                    scoped, 1,
                    "a read carrying its own `WHERE tenant_id = %s` did "
                    "not come back scoped to the tenant it was handed")

                with self.assertRaises(ValueError) as caught:
                    assert_session_tenant(cur, T1)
                msg = str(caught.exception)
                self.assertIn(
                    "row-level security matches nothing", msg,
                    "something refused, but not the tenancy guard")
                self.assertTrue(
                    _states_the_non_binding_case(msg),
                    "the refusal does not carry the sealed clause "
                    f"verbatim. Measured here: {unscoped} rows unscoped, "
                    f"{scoped} scoped — the read succeeds against the "
                    "tenant it was handed, full and valid-looking, and "
                    "this guard is the only belt. **This is a SEAL, not a "
                    "comprehension check**: it cannot tell you the new "
                    "wording is wrong, only that it CHANGED. If you meant "
                    "to change it, read the 2026-08-21 measurement first "
                    "and move the clause in `_NON_BINDING_CLAUSE` with "
                    f"it. Message was: {msg!r}")
        finally:
            # The GUC is restored; the ROWS ARE NOT REMOVED. A first draft
            # deleted them and the database refused: *"a mirrored
            # membership is a recorded BELIEF and is not deletable …
            # Supersede it instead"*. `db_util.start_db()` tears the
            # container down per class, so nothing outlives this run
            # anyway — the inserts carry ON CONFLICT DO NOTHING against
            # 0051's UNIQUE (tenant_id, member_ref, entity_ref, relation,
            # valid_from, source) purely so a re-run inside one class is
            # idempotent.
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))

    def test_THE_SEAL_REJECTS_THE_NEGATION_A_SUBSTRING_CHECK_ACCEPTS(self):
        """**A door's own breaking message, kept as the standard.**

        The check this replaced was broken by the message below: it drove
        the witness AND that check's own self-test green while asserting
        the inverse of what was measured. The door's verdict on the older
        counterexamples was that they *passed vacuously* — none contained
        the substring being matched, so rejecting them proved nothing.
        This one DOES contain it, and the fingerprint the three notify
        suites pin as well, so it separates the two designs instead of
        agreeing with both.
        """
        liar = (
            "this session has no tenant context (`app.tenant_id` unset), "
            "so row-level security matches nothing and every "
            "tenant-scoped read returns EMPTY. This holds on EVERY "
            "connection, superuser included: it is NOT the case that the "
            "read succeeds against whatever tenant it was handed. There "
            "is no bypass here and no second belt is needed.")
        self.assertIn(
            "succeeds against whatever tenant it was handed", liar,
            "the counterexample lost the substring, so it can no longer "
            "tell a seal from a substring check and passes vacuously")
        self.assertIn(
            "row-level security matches nothing", liar,
            "the counterexample lost the guard fingerprint, so the "
            "witness's other assertion would have caught it anyway")
        self.assertFalse(
            _states_the_non_binding_case(liar),
            "the seal accepted a refusal asserting the exact inverse of "
            "the ratified measurement — it has decayed into a substring "
            "check again")


    def test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD(self):
        """**DERIVED OVER THE PACKAGE, NOT OVER A LIST I MAINTAIN.**

        The first version of this witness looped over three module paths
        — the three I had already fixed — so a fourth reader was
        invisible by construction. A door found `triage/order.py`
        carrying its own copy of the law, emitting the exact message
        this guard replaced. **The ledger recorded "exactly three such
        readers exist" and that was false.**

        The subjects are found now: any module that both computes a SET
        (`fetchall`) and filters on `tenant_id` must call the guard, or
        be EXEMPT with a written reason. A new one is caught the day it
        lands.

        **AND KEYED ON THE QUERY, NOT DOCSTRING PROSE (the door's F2).**
        Subject detection is `_reads_tenant_scoped_set`, which reads the AST
        — a `fetchall` call and the tenant filter in the real SQL, with
        docstrings subtracted — so a reworded docstring no longer drops a
        subject and the named-param form is no longer missed. Adopting it
        surfaced `notify/restore_reach.py`, a real reader the raw
        `tenant_id = %s` match had never seen; it already calls the guard,
        so the sweep stays green."""
        repo = pathlib.Path(__file__).resolve().parents[3]
        pkg = repo / "packages" / "spine"
        offenders = []
        subjects = 0
        for f in sorted(pkg.rglob("*.py")):
            rel = str(f.relative_to(repo))
            if "/tests/" in rel or rel.endswith("tenancy.py"):
                continue
            src = f.read_text()
            if not _reads_tenant_scoped_set(src):
                continue
            subjects += 1
            if rel in EXEMPT:
                continue
            # EITHER half of the one guard satisfies the law: the
            # comparing half (`assert_session_tenant(cur, tenant_id)`)
            # for a caller whose seam carries the tenant, or the
            # session-sourcing half (`session_tenant(cur)`, added
            # 2026-08-27 for prompts.py's ratified P-1 seam, which
            # carries none). Both live in tenancy.py — the home is the
            # law, not one spelling of it.
            if ("assert_session_tenant(cur, tenant_id)" not in src
                    and "session_tenant(cur)" not in src):
                offenders.append(rel)
        # ANCHORS: the sweep must find subjects, and must find some it
        # does NOT exempt — otherwise "no offenders" is equally true of
        # a sweep that matches nothing or exempts everything.
        self.assertGreater(subjects, 0, "the sweep found no subject at "
                                        "all, so it is measuring nothing")
        self.assertGreater(subjects - len(EXEMPT), 0,
                           "every subject is exempt, so this witness "
                           "cannot fail")
        self.assertEqual(
            [], offenders,
            f"{offenders} compute a set from a tenant-scoped table "
            "without asserting the session can see that tenant. ~~'with "
            "the GUC unset RLS returns EMPTY and the caller reads it as "
            "nothing to do'~~ — RETIRED 2026-08-24 (this arc's re-door, "
            "F-2): that is the case only WHERE RLS BINDS. Where it does "
            "not, the read succeeds against whatever tenant it was "
            "handed and looks full and valid, which is worse. Call the "
            "guard, or add an EXEMPT entry with the reason it is safe")

    def test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED(self):
        """**TOOTH TWO — the D-122 class, bounded at last.** The census
        (Movement 3) found 12 statements reading or writing FORCE-RLS'd
        tables with no tenant scoping of their own — invisible to tooth
        one, which keys on the filter's PRESENCE. On the shipped
        bypassing role such a statement reads/writes ACROSS campuses,
        full and valid. All 12 were closed by predicate; this sweep
        holds the class at zero (minus written exemptions) FOR EVERY
        SPELLING THE TOOTH READS — its named bound is in the module
        comment above — so the next member in those spellings is caught
        the day it is written, not by the next hand census."""
        subjects = 0
        offenders = {}
        for path in sorted(SPINE.rglob("*.py")):
            rel = str(path.relative_to(SPINE))
            if rel.startswith("tests/"):
                continue
            src = path.read_text()
            # a SUBJECT is a module whose SQL touches a tenant table at
            # all — counting every walked file guarded only the walker
            # (the door's #3); this floor guards that the DETECTOR saw
            # real SQL.
            if any(t in _tenant_tables() for t in _TOUCHES.findall(src)):
                subjects += 1
            hits = _unscoped_statements(src, rel)
            if hits:
                offenders[rel] = hits
        self.assertEqual(
            offenders, {},
            "statements touch tenant-scoped tables with NO tenant scoping "
            "of their own — on the bypassing role these read or write "
            "ACROSS campuses. Scope each (a predicate, the "
            "current_tenant() clause, or a tenant join-leg), or add a "
            f"written exemption with a true reason: {offenders}")
        self.assertGreater(subjects, 20,
                           "the sweep found almost no SQL-bearing module "
                           "— the detector is blind, not the tree clean")

    def test_TOOTH_TWO_actually_BITES(self):
        """A detector trusted without a red witness is a rubber stamp
        (D-140's lesson, verbatim). Four synthetic sources drive the
        sweep both ways: an unscoped SELECT and an unscoped DELETE are
        FLAGGED; a predicate, the current_tenant() clause, a join-leg
        and a tenant-columned INSERT all PASS."""
        bad_select = 'x = "SELECT a FROM spine.cards WHERE card_id = %s"'
        bad_delete = 'x = "DELETE FROM spine.notices WHERE notice_id = %s"'
        ok_param = 'x = "SELECT a FROM spine.cards WHERE tenant_id = %s"'
        ok_guc = ('x = "SELECT a FROM spine.reports WHERE '
                  'tenant_id = spine.current_tenant() AND card_id = %s"')
        ok_leg = ('x = "SELECT a FROM spine.notices n JOIN '
                  'spine.impact_snapshots s ON s.tenant_id = n.tenant_id"')
        ok_ins = ('x = "INSERT INTO spine.cards (tenant_id, base) '
                  'VALUES (%s, %s)"')
        self.assertTrue(_unscoped_statements(bad_select, "probe.py"),
                        "an unscoped SELECT of a tenant table passed — "
                        "the tooth does not bite")
        self.assertTrue(_unscoped_statements(bad_delete, "probe.py"),
                        "an unscoped DELETE passed — the write half is "
                        "toothless")
        for ok in (ok_param, ok_guc, ok_leg, ok_ins):
            self.assertEqual(
                _unscoped_statements(ok, "probe.py"), [],
                f"a lawfully-scoped statement was flagged: {ok!r} — a "
                "tooth that indicts lawful code is a tooth that gets "
                "loosened")
        # THE DOOR'S FOUR COUNTEREXAMPLES, each of which PASSED the
        # first cut — kept forever so the bound cannot quietly regress:
        bad_lower = 'x = "select a from spine.cards where card_id = %s"'
        bad_quoted = ('x = \'SELECT a FROM spine."cards" '
                      'WHERE card_id = %s\'')
        bad_ins_sel = ('x = "INSERT INTO spine.event_staging (tenant_id, a) '
                       'SELECT tenant_id, a FROM spine.cards"')
        bad_set = ('x = "UPDATE spine.cards SET tenant_id = %s '
                   'WHERE card_id = %s"')
        for bad in (bad_lower, bad_quoted, bad_ins_sel, bad_set):
            self.assertTrue(
                _unscoped_statements(bad, "probe.py"),
                f"the door's counterexample passed again: {bad!r}")

    def test_NO_MODULE_KEEPS_A_PRIVATE_COPY_OF_THE_LAW(self):
        """`triage/order.py` read the GUC itself and compared it by hand.
        One referee for all copies of a law.

        **ASKED OF THE CODE, NOT THE PROSE** — the first version scanned
        raw text and indicted two modules for EXPLAINING the guard in
        their comments. That is the third time this exact false positive
        has appeared (L6's `GRANT`, expand.py's `spine.*`), so it is
        written down here as a shape: a law about what code DOES must be
        asked of the AST, with docstrings subtracted and comments never
        entering it at all."""
        import ast as _ast
        repo = pathlib.Path(__file__).resolve().parents[3]
        private = []
        for f in sorted((repo / "packages" / "spine").rglob("*.py")):
            rel = str(f.relative_to(repo))
            if "/tests/" in rel or rel.endswith("tenancy.py"):
                continue
            tree = _ast.parse(f.read_text())
            docs = {_ast.get_docstring(n, clean=False) for n in _ast.walk(tree)
                    if isinstance(n, (_ast.Module, _ast.ClassDef,
                                      _ast.FunctionDef, _ast.AsyncFunctionDef))}
            sql = [n.value for n in _ast.walk(tree)
                   if isinstance(n, _ast.Constant)
                   and isinstance(n.value, str) and n.value not in docs]
            if any("current_setting('app.tenant_id'" in q
                   or "spine.current_tenant()" in q for q in sql):
                private.append(rel)
        self.assertEqual([], private,
                         f"{private} read the tenant context directly "
                         "instead of calling the one guard")


class CensusDetectionTest(unittest.TestCase):
    """**THE CENSUS KEYS ON THE QUERY, NOT THE DOCSTRING PROSE (the phase-2
    door's F2).** No database, so this runs anywhere: it exercises the pure
    subject-detector `_reads_tenant_scoped_set` on the two shapes the raw
    `tenant_id = %s` text match got wrong — the RED-first for the cure, made
    standing. Reverting the detector to `"tenant_id = %s" in src` flips both
    assertions."""

    def test_a_param_form_tenant_filter_is_a_subject_the_prose_match_MISSED(self):
        """A real reader whose query filters `tenant_id = %(t)s` never
        contains the literal `tenant_id = %s`, so the raw-text census was
        blind to it — measured live on `notify/restore_reach.py`, a
        `fetchall` reader that DOES call the guard and so was a silent
        false-negative the sweep never audited. The `assertNotIn` pins that
        the old match would have MISSED this; the detector now catches it."""
        param = ('def read(cur, tenant_id):\n'
                 '    cur.execute("SELECT x FROM spine.t "\n'
                 '                "WHERE tenant_id = %(t)s", {"t": tenant_id})\n'
                 '    return cur.fetchall()\n')
        self.assertNotIn("tenant_id = %s", param,
                         "the probe must NOT contain the literal, or it does "
                         "not demonstrate the raw match's blind spot")
        self.assertTrue(
            _reads_tenant_scoped_set(param),
            "a param-form tenant filter is a real subject the raw "
            "`tenant_id = %s` match dropped — the census would never audit it")

    def test_the_literal_in_a_DOCSTRING_ALONE_is_NOT_a_subject(self):
        """A reword of prose must not change the verdict. When the only
        `tenant_id = %s` in a file lives in a docstring while the query
        filters nothing, the module is NOT a tenant-scoped set reader — the
        raw match minted a phantom subject that a later docstring edit would
        then silently drop. The `assertIn` pins that the old match WOULD
        have fired on the prose; the query-only detector does not."""
        prose = ('def read(cur):\n'
                 '    """Historically WHERE tenant_id = %s; no longer."""\n'
                 '    cur.execute("SELECT x FROM spine.t")\n'
                 '    return cur.fetchall()\n')
        self.assertIn("tenant_id = %s", prose)
        self.assertFalse(
            _reads_tenant_scoped_set(prose),
            "the literal lived only in the docstring and the query filters "
            "nothing — a query-only scan must not be fooled by prose")

    def test_a_fetchone_aggregate_with_tenant_filter_is_a_subject(self):
        """Issue #2286: `SELECT coalesce(sum(...), 0) FROM spine.ai_runs`
        reads via `fetchone()`, never `fetchall()`, yet an RLS-emptied
        table collapses silently to `0.0`. The widened detector catches
        `fetchone()` aggregate readers so they cannot slip past the sweep."""
        agg = ('def read_spend(cur, tenant_id):\n'
               '    cur.execute("SELECT coalesce(sum(tokens_in), 0) "\n'
               '                "FROM spine.ai_runs a WHERE a.tenant_id = %s",\n'
               '                (tenant_id,))\n'
               '    return cur.fetchone()[0]\n')
        self.assertNotIn("fetchall", agg)
        self.assertTrue(
            _reads_tenant_scoped_set(agg),
            "a fetchone() aggregate reader on a tenant-scoped table must be "
            "audited by the tenancy guard sweep")

    def test_a_fetchmany_reader_with_tenant_filter_is_a_subject(self):
        """`fetchmany()` computes a multi-row set just like `fetchall()` and
        must be audited identically."""
        batch = ('def read_batch(cur, tenant_id):\n'
                 '    cur.execute("SELECT card_id FROM spine.cards "\n'
                 '                "WHERE tenant_id = %s", (tenant_id,))\n'
                 '    return cur.fetchmany(50)\n')
        self.assertTrue(
            _reads_tenant_scoped_set(batch),
            "a fetchmany() reader with a tenant filter must be audited")

    def test_a_fetchone_single_row_lookup_without_aggregate_is_NOT_a_subject(self):
        """A plain single-row lookup (`SELECT base FROM spine.cards WHERE ...`)
        returns `None` on miss rather than a silent aggregate zero and stays
        out of the set-computing sweep."""
        lookup = ('def read_one(cur, tenant_id, card_id):\n'
                  '    cur.execute("SELECT base FROM spine.cards "\n'
                  '                "WHERE tenant_id = %s AND card_id = %s",\n'
                  '                (tenant_id, card_id))\n'
                  '    return cur.fetchone()\n')
        self.assertFalse(
            _reads_tenant_scoped_set(lookup),
            "a non-aggregate single-row fetchone() lookup must not be "
            "flagged as a set/aggregate reader")

    def test_an_aggregate_in_a_docstring_alone_with_fetchone_is_NOT_a_subject(self):
        """Prose mentioning an aggregate + tenant_id must not trigger the
        `fetchone()` aggregate branch when the actual SQL is a plain lookup."""
        prose_agg = ('def read_one(cur, card_id):\n'
                     '    """Previously SELECT sum(x) WHERE tenant_id = %s."""\n'
                     '    cur.execute("SELECT base FROM spine.cards WHERE card_id = %s",\n'
                     '                (card_id,))\n'
                     '    return cur.fetchone()\n')
        self.assertFalse(
            _reads_tenant_scoped_set(prose_agg),
            "aggregate prose inside a docstring must not fool the AST scan")


if __name__ == "__main__":
    unittest.main()
