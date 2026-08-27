# G-19 piece 4 · §5.5 STEP 4 — UNION THE DECLARED DEPENDENCIES.
#
# **AND THE DECISION DOCKETED SINCE PIECE 1.**
# `spine.declared_dependencies` carries the SAME person↔place pair as
# the memberships mirror — and until `0054` it had no guard, no CHECK,
# no reader and no witness. `0051`'s two laws are asserted here for it
# too, because the pair is identical and the data is graver: D-047 holds
# THE DEPENDENCY AND NEVER THE DIAGNOSIS, which is exactly why the pair
# must not lie around — a pair the system refuses to explain is a pair
# it may not leave queryable.
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.criteria.expand import Expansion, Reached  # noqa: E402
from packages.spine.criteria.people import (  # noqa: E402
    Audience, union_declared_dependencies)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
CARD = "00000000-0000-4000-8000-00000000d001"
NOW = datetime(2026, 8, 4, 12, 0, tzinfo=timezone.utc)

#: The pair §5.5's anti-locating guard is about, on this table.
LOCATING = ("member_ref", "target_ref")


class DeclaredDependencies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, card_id, base) "
                        "VALUES (%s, %s, 'triaged')", (T1, CARD))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    _seq = 0

    def _declare(self, target, *, relation="I depend on this elevator",
                 revoked=None, member=None, kind="asset"):
        type(self)._seq += 1
        ref = member or f"member-d{type(self)._seq}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at, "
                "revoked_at) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                (T1, ref, target, kind, relation, NOW - timedelta(days=5),
                 revoked))
        return ref

    def _reach(self, *nodes):
        return Expansion(
            reached=tuple(Reached(node=n, depth=1,
                                  path=((n, "contains", n),)) for n in nodes),
            truncated_at_depth=False)

    def _union(self, expansion, audience=None):
        with self.conn.cursor() as cur:
            return union_declared_dependencies(
                cur, tenant_id=T1, card_id=CARD, expansion=expansion,
                audience=audience or Audience(recipients=()),
                ontology_release=self.ontology)

    # ── §5.5 step 4 ──────────────────────────────────────────────────
    def test_A_MEMBERS_OWN_DECLARATION_PUTS_THEM_IN_THE_AUDIENCE(self):
        who = self._declare("asset-elevator-a")
        got = self._union(self._reach("asset-elevator-a"))
        self.assertEqual([r.member_ref for r in got.recipients], [who])
        r = got.recipients[0]
        self.assertTrue(r.declared, "the audience cannot tell a member's "
                                    "own request from a registrar row")
        self.assertEqual(r.source, "member.declaration")
        self.assertEqual(r.entity_path, (("asset-elevator-a", "contains",
                                          "asset-elevator-a"),))

    def test_HIGH_NEED_COMES_FROM_THE_ONTOLOGY_NOT_FROM_THIS_CODE(self):
        """§5.5: holders are flagged *"where the declaration says the
        failure blocks them"*, and the ratified `declared_depends_on`
        rule carries `high_need_on_blocks`. The declaration's own
        `relation` is FREE TEXT — D-047's phrasings are illustrations
        and **no ratified relation vocabulary exists** — so inferring
        "blocks" from a member's wording would decide their urgency by a
        rule nobody wrote."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT meta->>'high_need_on_blocks' FROM "
                        "spine.ontology_types WHERE kind = 'edge' AND "
                        "name = 'declared_depends_on' AND release_id = %s",
                        (self.ontology,))
            ratified = cur.fetchone()[0]
        self.assertEqual(ratified, "true",
                         "the ontology no longer ratifies the flag, so "
                         "this witness is measuring a constant")
        self._declare("asset-elevator-b", relation="cover me on this route")
        self._declare("asset-elevator-b", relation="this freezer holds my work")
        got = self._union(self._reach("asset-elevator-b"))
        self.assertEqual([r.high_need for r in got.recipients], [True, True],
                         "high_need varies with the member's PHRASING — "
                         "that is a rule nobody ratified")

    def test_A_REVOKED_DECLARATION_DOES_NOT_NOTIFY(self):
        """E10.6: the member's own to see and REVOKE. A revoked
        declaration that still notifies puts a person back into an
        audience they removed themselves from."""
        live = self._declare("asset-elevator-c")
        gone = self._declare("asset-elevator-c", revoked=NOW)
        got = {r.member_ref for r in
               self._union(self._reach("asset-elevator-c")).recipients}
        self.assertIn(live, got)
        self.assertNotIn(gone, got)

    def test_THE_UNION_ADDS_TO_WHAT_STEP_3_FOUND(self):
        """§5.5 UNIONS — it does not replace. And it does not dedupe:
        step 5 is unbuilt and a door already pinned that a person
        reached twice appears twice."""
        # **THE PRIOR AUDIENCE MUST CONTAIN SOMEONE**, or "adds" and
        # "replaces" are indistinguishable — my first version passed an
        # EMPTY tuple and the REPLACE sabotage survived it. A sabotage
        # is only a proof if a fixture exists that could show it.
        from packages.spine.criteria.people import Recipient
        already = Recipient(member_ref="member-from-step-3",
                            entity_ref="asset-elevator-d", entity_path=(),
                            relation="residence", source="sis.housing",
                            as_of=NOW)
        prior = Audience(recipients=(already,),
                         coverage_gap=(("role", None),))
        self._declare("asset-elevator-d")
        got = self._union(self._reach("asset-elevator-d"), audience=prior)
        self.assertEqual(len(got.recipients), 2,
                         "the union dropped the people step 3 had already "
                         "found — §5.5 UNIONS, it does not replace")
        self.assertIn("member-from-step-3",
                      {r.member_ref for r in got.recipients})
        self.assertEqual(got.coverage_gap, (("role", None),),
                         "the union discarded what step 3 had already "
                         "found out")

    def test_AN_UNRATIFIED_ONTOLOGY_REFUSES_RATHER_THAN_FLAGGING_NOBODY(self):
        """If the rule carrying `high_need_on_blocks` is absent, every
        holder would be silently flagged NOT high-need — a person's
        urgency quietly downgraded by a missing law."""
        self._declare("asset-elevator-e")
        with self.conn.cursor() as cur:
            with self.assertRaises(ValueError):
                union_declared_dependencies(
                    cur, tenant_id=T1, card_id=CARD,
                    expansion=self._reach("asset-elevator-e"),
                    audience=Audience(recipients=()),
                    ontology_release="no-such-ontology/v0")

    def test_THE_INPUT_BOUNDARY_REFUSES_EVERY_SILENT_ZERO(self):
        """**ITS NAME SAYS EVERY AND IT TESTED ONE.** A door passed
        `'not-a-card-at-all'` and a CLOSED card and both were accepted —
        because this function checked that a string was non-blank while
        its sibling ONE HUNDRED LINES UP, in the same file, already
        checked existence, tenant and terminal state. **I wrote the cure
        and then wrote the defect again.** Both call one referee now."""
        exp = self._reach("asset-elevator-f")
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base, resolve, "
                        "protect) VALUES (%s,'merged','none','none') "
                        "RETURNING card_id", (T1,))
            closed = str(cur.fetchone()[0])
        for bad, why in ((" ", "blank"),
                         ("not-a-card-at-all", "not a card id at all"),
                         ("00000000-0000-4000-8000-0000dead0002", "no such card"),
                         (closed, "a §5.9 TERMINAL card")):
            with self.subTest(card=why), self.assertRaises(ValueError):
                with self.conn.cursor() as cur:
                    union_declared_dependencies(
                        cur, tenant_id=T1, card_id=bad, expansion=exp,
                        audience=Audience(recipients=()),
                        ontology_release=self.ontology)
        with self.conn.cursor() as cur:
            with self.assertRaises(ValueError):          # nothing reached
                union_declared_dependencies(
                    cur, tenant_id=T1, card_id=CARD,
                    expansion=Expansion(reached=(), truncated_at_depth=False),
                    audience=Audience(recipients=()),
                    ontology_release=self.ontology)

    def test_STEP_4_INVALIDATES_A_DEDUPED_SET_IT_ADDS_TO(self):
        """A door ran `dedupe()` and then step 4's `replace()`, and
        `people` stayed silently STALE — missing exactly the declaration
        holder, the `high_need` class §5.5 calls the people most at
        risk.

        **THIS WITNESS LIVES HERE BECAUSE MY FIRST ONE COULD NOT SEE.**
        It was in the dedupe suite and passed `people=None` ITSELF, so
        it exercised its own argument rather than step 4's code — the
        sabotage survived it. A witness must call the thing it judges."""
        from packages.spine.criteria.people import dedupe, Recipient
        self._declare("asset-invalidate")
        # BOUND, because `dedupe()` refuses an audience that names no
        # assessment — a person-set spliced from two cards would tell an
        # operator how many people a campus has, not how many this
        # failure reached. (Sweeping the law and not its callers is a
        # defect this campaign has now paid for three times.)
        step3 = Recipient(
            member_ref="member-from-step-3", entity_ref="asset-invalidate",
            entity_path=(), relation="residence", source="sis.housing",
            as_of=NOW)
        prior = dedupe(Audience(tenant_id=T1, card_id=CARD,
                                recipients=(step3,)))
        self.assertEqual(len(prior.people), 1)
        after = self._union(self._reach("asset-invalidate"), audience=prior)
        self.assertEqual(len(after.recipients), 2)
        self.assertIsNone(
            after.people,
            "step 4 added a person and left the deduped set claiming the "
            "old count — and the one it drops is the declaration holder")

    def test_A_CASE_SKEWED_DECLARATION_IS_A_NAMED_MISS(self):
        """A member who placed their OWN standing request was dropped
        with zero signal on a case-skewed ref — on the class §5.5 flags
        `high_need`. The sibling already reports this; step 4 did not."""
        self._declare("ASSET-CASE")
        got = self._union(self._reach("asset-case"))
        self.assertEqual(got.recipients, ())
        self.assertEqual(got.possible_ref_case_mismatch, ("asset-case",))

    def test_A_REVOCATION_IS_MADE_ONCE_AND_NEVER_MOVED(self):
        """A door moved a revocation BACKWARD — manufacturing the alibi
        that the member had already withdrawn before an incident they
        were not warned about — and FORWARD to 2099, which drops them
        from today's audience because the reader filters
        `revoked_at IS NULL`."""
        ref = self._declare("asset-elevator-i")
        with self.conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.RaiseException) as c:
                cur.execute("UPDATE spine.declared_dependencies SET "
                            "revoked_at = %s WHERE member_ref = %s",
                            (datetime(2099, 1, 1, tzinfo=timezone.utc), ref))
            self.assertIn("future-dated", str(c.exception))
        with self.conn.cursor() as cur:   # the member's real revocation
            cur.execute("UPDATE spine.declared_dependencies SET revoked_at "
                        "= now() WHERE member_ref = %s", (ref,))
            self.assertEqual(cur.rowcount, 1)
        with self.conn.cursor() as cur:   # …and it is CLOSED
            with self.assertRaises(psycopg.errors.RaiseException) as c:
                cur.execute("UPDATE spine.declared_dependencies SET "
                            "revoked_at = %s WHERE member_ref = %s",
                            (NOW - timedelta(days=30), ref))
            self.assertIn("already revoked", str(c.exception))

    def test_TARGET_KIND_IS_HALF_THE_TARGET_AND_IS_NOT_REWRITABLE(self):
        """`0006` calls it *"D-047's descended type domain"*. `0054`'s
        immutability tuple omitted it — in the commit that confessed
        *"GREP FOR THE INCUMBENT MEANS THE ALTERs TOO"*."""
        ref = self._declare("asset-elevator-j", kind="asset")
        with self.conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.RaiseException) as c:
                cur.execute("UPDATE spine.declared_dependencies SET "
                            "target_kind = 'space' WHERE member_ref = %s",
                            (ref,))
            self.assertIn("not rewritable", str(c.exception))

    def test_A_DECLARATION_CANNOT_BE_TRUNCATED_AWAY(self):
        """`0054`'s trigger was FOR EACH ROW, which TRUNCATE does not
        fire — `0006` already knew to write the statement-level half."""
        self._declare("asset-elevator-k")
        with self.conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute("TRUNCATE spine.declared_dependencies")

    def test_A_RULE_WITHOUT_THE_FLAG_REFUSES(self):
        """The refusal was one branch short: it fired only when the RULE
        was absent. `ontology_types.meta` is `jsonb NOT NULL DEFAULT
        '{}'` with no key constraint, so a release may lawfully ratify
        `declared_depends_on` WITHOUT `high_need_on_blocks` — and every
        holder would be silently flagged not-high-need by a MISSING DICT
        KEY. Witnessed on a probe ontology of its own, because
        `ontology_types` is INSERT-ONLY and mutating the ratified one
        poisons the suite."""
        probe = "probe-ontology-no-highneed/v0"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'ontology','founder (G-19)',"
                "'2026-08-05','probe: the flag omitted') "
                "ON CONFLICT DO NOTHING", (probe,))
            cur.execute("INSERT INTO spine.ontology_types (release_id, kind, "
                        "name, meta) VALUES (%s,'edge',"
                        "'declared_depends_on','{\"expands\": \"terminal\"}')",
                        (probe,))
        self._declare("asset-elevator-l")
        with self.conn.cursor() as cur:
            with self.assertRaises(ValueError) as c:
                union_declared_dependencies(
                    cur, tenant_id=T1, card_id=CARD,
                    expansion=self._reach("asset-elevator-l"),
                    audience=Audience(recipients=()),
                    ontology_release=probe)
            self.assertIn("high_need_on_blocks", str(c.exception))

    # ── THE DOCKETED DECISION: 0051's laws, applied here too ─────────
    def test_NO_RELATION_ANYWHERE_DEPENDS_ON_THE_DECLARATIONS(self):
        """`0051` forbids any relation from depending on the memberships
        mirror at any depth. **This table carries the identical
        person↔place pair and had no such law.** Same transitive
        closure, same reason — and a door built that map three ways past
        a one-hop predicate, so one hop is not asked here either."""
        with self.conn.cursor() as cur:
            cur.execute(
                "WITH RECURSIVE reaches AS ("
                "  SELECT DISTINCT rw.ev_class AS rel FROM pg_depend d "
                "  JOIN pg_rewrite rw ON rw.oid = d.objid "
                "  WHERE d.refobjid = 'spine.declared_dependencies'::regclass "
                "    AND d.classid = 'pg_rewrite'::regclass "
                "  UNION SELECT rw.ev_class FROM reaches r "
                "  JOIN pg_depend d ON d.refobjid = r.rel "
                "  JOIN pg_rewrite rw ON rw.oid = d.objid "
                "  WHERE d.classid = 'pg_rewrite'::regclass "
                "    AND rw.ev_class <> r.rel) "
                "SELECT n.nspname || '.' || c.relname FROM reaches r "
                "JOIN pg_class c ON c.oid = r.rel "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE c.oid <> 'spine.declared_dependencies'::regclass")
            self.assertEqual(
                [], [r[0] for r in cur.fetchall()],
                "a relation reaches the declarations — D-047 holds the "
                "dependency and never the diagnosis precisely because "
                "the pair implies one; it may not be queryable")

    # **WHAT THIS GUARD DOES NOT COVER, SAID PLAINLY RATHER THAN
    # IMPLIED.** The mirror's copy of this witness carries a 17-line
    # disclosure naming the residual: a `SECURITY INVOKER` FUNCTION is
    # not a relation, so no `pg_depend` predicate reaches it — and a
    # door rebuilt exactly that attack here and it was NOT caught.
    # **I copied the query and not one word of the disclosure, and the
    # migration comment then stated the law as settled.** That is
    # `0051`'s own stated horror: *"the next reviewer reads the label
    # and stops looking."* The residual is part of the law; a witness
    # copied without it is a smaller law wearing a bigger name.
    #
    # The ELEVATING case is closed by a different gate (the apply
    # harness refuses `SECURITY DEFINER` in every non-system schema);
    # the non-elevating one is bounded only by who may read the table,
    # which is the witness below.

    def test_NO_DEPLOYMENT_ROLE_READS_A_DECLARATION(self):
        with self.conn.cursor() as cur:
            # **NAMED, NOT FILTERED.** The mirror's witness sweeps EVERY
            # role, skips a pinned set, and asserts the pin is IN the
            # swept set — otherwise the exclusion could go vacuous and
            # nobody would know. My copy filtered them out in SQL, so it
            # could not have told me if `pg_read_all_data` stopped being
            # the residual. `0051` makes that role the named DEPLOYMENT
            # law: it must never be conferred on a campus login.
            unavoidable = {"pg_read_all_data", "pg_write_all_data"}
            cur.execute("SELECT rolname FROM pg_roles WHERE NOT rolsuper "
                        "AND rolname <> (SELECT "
                        "relowner::regrole::text FROM pg_class WHERE oid = "
                        "'spine.declared_dependencies'::regclass)")
            roles = [r[0] for r in cur.fetchall()]
            self.assertTrue(roles, "no unprivileged role exists, so this "
                                   "witness cannot fail")
            self.assertTrue(unavoidable & set(roles),
                            "the pinned unavoidable roles are not in the "
                            "swept set, so pinning them proves nothing")
            exposed = []
            for role in roles:
                if role in unavoidable:
                    continue
                if role == "spine_app":
                    # THE RUNTIME ROLE (0116, Q8's ruled arc) — the same
                    # succession test_memberships encodes, and the FIRST
                    # cure went to that twin alone: this table's law
                    # fired the M3 landing gate TWICE under the same
                    # assertion shape because the two locating-column
                    # laws are siblings and the cure was misdiagnosed as
                    # one. The criteria engine's declared-union reads
                    # THIS table as the application's own identity, so
                    # the engine's role may reach it — RLS-bound, campus-
                    # scoped, proven live in the harness. Every OTHER
                    # deployment role reading where a person says they
                    # will be remains forbidden, unchanged.
                    continue
                for col in LOCATING:
                    cur.execute("SELECT has_column_privilege(%s, "
                                "'spine.declared_dependencies', %s, "
                                "'SELECT')", (role, col))
                    if cur.fetchone()[0]:
                        exposed.append((role, col))
            self.assertEqual([], exposed)

    # ── `0054`: the promise `0006` made and nothing kept ─────────────
    def test_A_REVOCATION_CANNOT_BE_UNDONE_BY_THE_SYSTEM(self):
        """E10.6 makes it the member's act. Un-revoking would put a
        person back into an audience they removed themselves from."""
        ref = self._declare("asset-elevator-g", revoked=NOW)
        with self.conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute("UPDATE spine.declared_dependencies SET "
                            "revoked_at = NULL WHERE member_ref = %s", (ref,))

    def test_WHAT_A_MEMBER_DECLARED_IS_NOT_REWRITABLE_NOR_DELETABLE(self):
        ref = self._declare("asset-elevator-h")
        with self.conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute("UPDATE spine.declared_dependencies SET "
                            "target_ref = 'asset-elsewhere' WHERE "
                            "member_ref = %s", (ref,))
        with self.conn.cursor() as cur:
            # **THE MESSAGE, NOT JUST THE EXCEPTION.** Removing the
            # DELETE branch left this green: `NEW` is NULL in a DELETE
            # trigger, so the REWRITABILITY branch fired instead and the
            # test passed for the wrong reason. A refusal that arrives
            # from somewhere other than the law it claims is an empty
            # witness — the harness's own `named=` discipline, applied.
            with self.assertRaises(psycopg.errors.RaiseException) as caught:
                cur.execute("DELETE FROM spine.declared_dependencies "
                            "WHERE member_ref = %s", (ref,))
            self.assertIn("revoked, never deleted", str(caught.exception))
        # …and the member's OWN revocation still lands.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.declared_dependencies SET revoked_at "
                        "= %s WHERE member_ref = %s", (NOW, ref))
            self.assertEqual(cur.rowcount, 1)

    def test_THE_DECLARATION_CARRIES_NO_DIAGNOSIS_COLUMN(self):
        """D-047, asked of the CATALOG: *"the dependency, NEVER the
        diagnosis — no reason/condition/diagnosis column exists by
        design"*. A promise in a comment is not a promise."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT a.attname FROM pg_attribute a WHERE a.attrelid = "
                "'spine.declared_dependencies'::regclass AND a.attnum > 0 "
                "AND NOT a.attisdropped ORDER BY a.attnum")
            columns = [r[0] for r in cur.fetchall()]
        # MEASURED, not read off `0006`: `target_kind` was added by a
        # LATER statement in that same migration and I missed it —
        # **grep for the incumbent means the ALTERs too.**
        self.assertEqual(columns, ["dep_id", "tenant_id", "member_ref",
                                   "target_ref", "relation", "placed_at",
                                   "revoked_at", "target_kind"],
                         "a column landed on the declarations: if it "
                         "records WHY a member depends on something, "
                         "D-047 forbids it outright")


    # ── `0054`'s CHECKs, which had NO witness at all ─────────────────
    def test_EVERY_CONSTRAINT_0054_ADDED_IS_WITNESSED(self):
        """A door deleted `0054`'s entire five-constraint block and the
        suite stayed green. **Enforcing a law and witnessing it are two
        acts** — and the mirror witnesses its equivalents."""
        far = datetime(2999, 1, 1, tzinfo=timezone.utc)
        old = datetime(1900, 1, 1, tzinfo=timezone.utc)
        cases = [
            ("member has a space", dict(member="not an identifier")),
            ("target has a space", dict(target_bad="not an identifier")),
            ("placed_at in 1900", dict(placed=old)),
            ("placed_at in 2999", dict(placed=far)),
            ("revoked before placed", dict(revoked_before=True)),
        ]
        for why, kw in cases:
            with self.subTest(case=why), self.assertRaises(
                    psycopg.errors.CheckViolation):
                with self.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.declared_dependencies "
                        "(tenant_id, member_ref, target_ref, target_kind, "
                        "relation, placed_at, revoked_at) VALUES "
                        "(%s,%s,%s,'asset','I depend on this',%s,%s)",
                        (T1,
                         kw.get("member", "member-chk"),
                         kw.get("target_bad", "asset-chk"),
                         kw.get("placed", NOW - timedelta(days=5)),
                         (NOW - timedelta(days=9))
                         if kw.get("revoked_before") else None))
        # …and a 2999 REVOCATION is refused by 0055's trigger, not by a
        # CHECK — the coarse bound admits it and the trigger is where
        # the real law lives, exactly as `0051` placed its own.
        ref = self._declare("asset-chk-live")
        with self.conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute("UPDATE spine.declared_dependencies SET "
                            "revoked_at = %s WHERE member_ref = %s",
                            (far, ref))

    def test_ONE_LIVE_DECLARATION_PER_THING_BUT_REVOKE_AND_REPLACE_WORKS(self):
        """`0051` gave the mirror a natural key because a duplicate
        double-counts a recipient against §5.5's >5%/>25 magnitude
        bands. This table had only its surrogate `dep_id`. **Partial on
        the LIVE rows**, because a member may lawfully revoke and place
        again — a full key would refuse their second act."""
        ref = self._declare("asset-dup", member="member-dup")
        with self.assertRaises(psycopg.errors.UniqueViolation):
            self._declare("asset-dup", member="member-dup")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.declared_dependencies SET revoked_at "
                        "= now() WHERE member_ref = %s", ("member-dup",))
        # …and now they may place it again. E10.6 working.
        self._declare("asset-dup", member="member-dup")
        got = self._union(self._reach("asset-dup"))
        self.assertEqual(len(got.recipients), 1,
                         "the re-placed declaration double-counted the "
                         "member the anomaly bands are measured against")

    def test_STEP_4_APPLIES_THE_RELEASE_THE_EXPANSION_PINNED(self):
        """§5.5 pins the release for the whole assessment. A door ran
        step 4 under one ontology while the expansion had pinned
        another — so `high_need` would come from a law the reached set
        was never computed under."""
        self._declare("asset-pinned")
        other = Expansion(
            reached=(Reached(node="asset-pinned", depth=1,
                             path=(("asset-pinned", "contains",
                                    "asset-pinned"),)),),
            truncated_at_depth=False,
            ontology_release="a-totally-different-ontology/v9")
        with self.conn.cursor() as cur:
            with self.assertRaises(ValueError) as caught:
                union_declared_dependencies(
                    cur, tenant_id=T1, card_id=CARD, expansion=other,
                    audience=Audience(recipients=()),
                    ontology_release=self.ontology)
            self.assertIn("pinned", str(caught.exception))

    def test_AN_ENTITY_WHOSE_DECLARATIONS_WERE_ALL_REVOKED_IS_NAMED(self):
        """"Nobody declared a dependency on this elevator" and "everyone
        who did has withdrawn" are different facts. The sibling already
        had this third case; step 4 did not."""
        self._declare("asset-allgone", revoked=NOW)
        got = self._union(self._reach("asset-allgone", "asset-never"))
        self.assertEqual(got.recipients, ())
        self.assertEqual(got.entities_whose_declarations_were_all_revoked,
                         ("asset-allgone",))

    def test_A_DECLARATION_CARRIES_ITS_OWN_PLACED_AT(self):
        """`placed_at` was thrown away for a hardcoded `None`. `stale`
        stays False and that is STATED: a member's own standing
        statement does not age out the way a batch mirror does — only
        they revoke it."""
        self._declare("asset-stamp")
        r = self._union(self._reach("asset-stamp")).recipients[0]
        # **THIS ASSERTION IS `is not None` AND THAT IS ALL IT IS.** It
        # cannot tell the declaration's own stamp from ANY stamp — see
        # `THE_STAMP_IS_THE_DECLARATIONS_OWN_NOT_MERELY_PRESENT` below,
        # which was written because substituting a hardcoded datetime
        # here left this line green. Kept, and now labelled.
        self.assertIsNotNone(r.as_of, "the declaration's own currency "
                                      "stamp is discarded")
        self.assertFalse(r.stale)

    # ── THE THIRD SWEEP'S CURES ──────────────────────────────────────
    def test_THE_STAMP_IS_THE_DECLARATIONS_OWN_NOT_MERELY_PRESENT(self):
        """**A HARDCODED `datetime` PASSES THE SIBLING ABOVE.** Its
        assertion is `assertIsNotNone`, so replacing `as_of=placed_at`
        with a constant — the same class of substitution its own
        docstring says was the original defect, one value over — left
        the whole criteria family green.

        `seal_assessment` digests `_as_of_utc(r)` for every recipient,
        so a substituted stamp makes two declarations placed months
        apart digest IDENTICALLY, and §5.6's byte-reproducibility claim
        becomes a claim about a constant. Two declarations, two stamps,
        asserted against the rows they came from."""
        early, late = NOW - timedelta(days=200), NOW - timedelta(days=2)
        with self.conn.cursor() as cur:
            for who, when in (("member-stamp-early", early),
                              ("member-stamp-late", late)):
                cur.execute(
                    "INSERT INTO spine.declared_dependencies (tenant_id, "
                    "member_ref, target_ref, target_kind, relation, "
                    "placed_at) VALUES (%s,%s,'asset-two-stamps','asset',"
                    "'I depend on this elevator',%s)", (T1, who, when))
        got = {r.member_ref: r.as_of
               for r in self._union(self._reach("asset-two-stamps")).recipients}
        self.assertEqual(got, {"member-stamp-early": early,
                               "member-stamp-late": late},
                         "the recipients carry a stamp that is not the "
                         "one the member's own declaration was placed at")

    def test_THE_DOUBT_MARGIN_RIDES_INTO_THE_DECLARED_UNION(self):
        """**NO FIXTURE IN THIS FILE HAS EVER SET `under_doubt`.**
        `union_declared_dependencies` copies it from the reached entity,
        and that line could be replaced with a literal `False` with this
        family green — so a declaration holder reached only through
        §5.5's doubt margin was presented to an operator as a CERTAIN
        inclusion, on the class §5.5 flags `high_need`.

        Both directions, because a literal `True` is the same defect
        mirrored."""
        self._declare("asset-doubtful", member="member-doubtful")
        self._declare("asset-certain", member="member-certain")
        margin = Expansion(
            reached=(Reached(node="asset-doubtful", depth=2,
                             path=(("space-a", "adjacent_to",
                                    "asset-doubtful"),), under_doubt=True),
                     Reached(node="asset-certain", depth=1,
                             path=(("space-a", "contains", "asset-certain"),),
                             under_doubt=False)),
            truncated_at_depth=False)
        got = {r.member_ref: r.under_doubt
               for r in self._union(margin).recipients}
        self.assertEqual(got, {"member-doubtful": True,
                               "member-certain": False},
                         "step 4 lost the doubt margin, so a cautious "
                         "inclusion and a ratified one are the same fact "
                         "to every reader downstream")

    def test_A_SESSION_THAT_CANNOT_SEE_THIS_TENANT_REFUSES_THE_UNION(self):
        """Deleting `assert_session_tenant` from step 4 leaves this
        family and eleven neighbouring modules GREEN, so the line holds
        nothing today. **But not for the reason the first record of
        this witness gave.** `tenancy.py`'s class claim — **where RLS
        binds** (its post-D-122 conditional form; the unconditional
        wording first cited here was retired 2026-08-25, the census arc)
        RLS matches nothing, the set comes back empty, empty reads as
        *"nobody is affected"* — was driven against THIS shape by a door on a real
        NOSUPERUSER NOBYPASSRLS role, and `assert_active_card` on the
        very next line fails closed under the same RLS (`spine.cards`
        is FORCE RLS too). Step 4 still REFUSES.

        What the deleted line costs is the operator-legible REASON, not
        the audience: *"card does not exist in this tenant"* instead of
        *"the session's tenant is X and this work is for Y"*. Belt and
        braces. The "nobody notified" consequence is true one module
        over, at `assign/store.py::stale_assignments`, and is witnessed
        there rather than claimed here."""
        self._declare("asset-session")
        exp = self._reach("asset-session")
        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            ("00000000-0000-4000-8000-000000000002",))
            with self.assertRaises(ValueError) as caught:
                self._union(exp)
            self.assertIn("different campus", str(caught.exception))
            with self.conn.cursor() as cur:   # `nullif(…, '')` ⇒ NULL
                cur.execute("SELECT set_config('app.tenant_id', '', false)")
            with self.assertRaises(ValueError) as caught:
                self._union(exp)
            self.assertIn("no tenant context", str(caught.exception))
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
        # POSITIVE CONTROL: restored, the same union finds the holder.
        self.assertTrue(self._union(exp).recipients)

    def test_THE_SEALED_REASONS_KEEP_THEIR_ORDER_WHEN_THE_PLAN_CHANGES(self):
        """**A CURE THIS SWEEP WROTE, WITHDREW ON A WRONG MECHANISM, AND
        A DOOR RE-INSTATED — recorded rather than quietly re-landed.**

        `target_kind` is in step 4's `ORDER BY` and nothing witnessed it.
        My first witness could not fail, and I withdrew it saying the
        index supplied the order anyway. **That reasoning was wrong**:
        `declared_one_live_per_target` is keyed member-before-target, so
        Postgres always adds an explicit `Sort` — what I had seen was
        index-scan INPUT order surviving a small unstable sort, not the
        index providing the answer. And I concluded no plan that
        reorders the table had been built, when `SET enable_indexscan =
        off` is that plan and the sibling witness one file over already
        uses the lever.

        Forced onto a bitmap heap scan the input arrives in heap order,
        and a sort key that omits `target_kind` ties on the whole key:
        the four reasons come back `space, service, route, asset`
        instead of `asset, route, service, space`. That order is sealed
        into `inclusion_traces.reason_refs`, INSERT-only under an
        `ENABLE ALWAYS` trigger. A proof whose order is a query plan is
        not replayable."""
        deps = {}
        with self.conn.cursor() as cur:
            # Inserted in REVERSE of the sort, so heap order disagrees.
            for kind in ("space", "service", "route", "asset"):
                cur.execute(
                    "INSERT INTO spine.declared_dependencies (tenant_id, "
                    "member_ref, target_ref, target_kind, relation, "
                    "placed_at) VALUES (%s,'member-plan-4','asset-plan-4',"
                    "%s,'I depend on this',%s) RETURNING dep_id",
                    (T1, kind, NOW - timedelta(days=5)))
                deps[kind] = str(cur.fetchone()[0])
        expected = [deps[k] for k in sorted(deps)]
        self.assertEqual(len(expected), 4, "the tie was not built, so this "
                                           "witness sees nothing")
        # A SEQ SCAN, not merely "no index scan": with an index still
        # reachable the planner may choose a shape whose input already
        # arrives in the sort's order, and the missing key column then
        # costs nothing. The sibling witness in `test_criteria_people`
        # was measured doing exactly that. A seq scan supplies no order,
        # so only the sort key can.
        try:
            with self.conn.cursor() as cur:
                cur.execute("SET enable_indexscan = off")
                cur.execute("SET enable_indexonlyscan = off")
                cur.execute("SET enable_bitmapscan = off")
            got = [r.membership_ref
                   for r in self._union(self._reach("asset-plan-4")).recipients]
        finally:
            with self.conn.cursor() as cur:
                cur.execute("RESET enable_indexscan")
                cur.execute("RESET enable_indexonlyscan")
                cur.execute("RESET enable_bitmapscan")
        self.assertEqual(
            got, expected,
            "under a different plan the same union recorded the same "
            "member's reasons in a DIFFERENT order — sealed into "
            "`inclusion_traces` in a row nothing can correct")


if __name__ == "__main__":
    unittest.main()
