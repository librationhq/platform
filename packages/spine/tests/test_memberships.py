# G-19 piece 1 · THE MEMBERSHIPS MIRROR. RED-FIRST.
#
# §5.5's anti-locating guard is the gravest obligation in this slice, and
# it is graver than §5.4's worker restraint because of what the data is:
# *"residence + registration + meeting schedules are a
# where-will-this-person-be map"*. The law: membership data is queryable
# **only through the criteria engine's typed joins** — *"no ad-hoc
# person-location query surface exists anywhere in the system"*.
#
# **THE SHAPE IS DIFFERENT FROM §5.4's AND THAT MATTERS.** There, ONE
# column was restrained and I proved how that fails by restraining the
# column the law named and shipping its sibling. Here **neither column
# locates anyone alone** — `member_ref` is a person, `entity_ref` is a
# place — **it is the PAIR that is the map.** So the law is stated over
# the pair, and the witness that matters asks whether any query surface
# anywhere depends on BOTH.
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
NOW = datetime(2026, 8, 4, 4, 0, tzinfo=timezone.utc)

TABLE = "spine.memberships"

#: The two columns that TOGETHER are a where-will-this-person-be map.
#: Neither locates anyone alone; every witness below iterates this pair
#: rather than naming one, because naming one is exactly how §5.4's
#: restraint failed.
LOCATING = ("member_ref", "entity_ref")

#: PostgreSQL's predefined roles hold table-level SELECT that no schema
#: can deny. Named, with the residual DEPLOYMENT law, rather than
#: filtered out of sight by a `pg_%` pattern — the shape a door caught.
UNAVOIDABLE = {"pg_read_all_data", "pg_write_all_data"}

#: "not supplied" must stay distinguishable from an explicit
#: NULL, or the NOT NULL witness silently tests nothing.
_UNSET = object()


class MembershipsMirror(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, "
                        "'cedar-hollow', 'Cedar Hollow College', true) "
                        "ON CONFLICT DO NOTHING", (T2,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    _seq = 0

    def _mirror(self, *, tenant=T1, member=_UNSET,
                entity="space-aspen-hall-3f", relation="residence",
                valid_from=NOW - timedelta(days=30), valid_to=None,
                source="sis.housing", as_of=NOW, mirrored_at=NOW):
        if member is _UNSET:
            # DISTINCT per call: 0051's natural key makes a re-mirrored
            # assertion a UniqueViolation, which is the point — a test
            # that wants a duplicate passes the same `member` twice.
            type(self)._seq += 1
            member = f"auto-{type(self)._seq}"
        with self.conn.cursor() as cur:
            cur.execute(
                f"INSERT INTO {TABLE} (tenant_id, member_ref, entity_ref, "
                "relation, valid_from, valid_to, source, as_of, "
                "mirrored_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) "
                "RETURNING membership_id",
                (tenant, member, entity, relation, valid_from, valid_to,
                 source, as_of, mirrored_at))
            return str(cur.fetchone()[0])

    # ── the bitemporal shape §5.5 asks for ───────────────────────────
    def test_A_MEMBERSHIP_CARRIES_ITS_SOURCE_AND_ITS_AS_OF(self):
        """§5.5: *"each membership row carrying **source + as-of
        freshness** (bitemporal: resolved as-valid-in-the-impact-window)"*.
        Both are the difference between a fact and a rumour with a
        timestamp, so neither may be NULL."""
        self._mirror()  # the lawful row lands, or nothing below counts
        for missing in ("source", "as_of", "valid_from", "member",
                        "entity", "relation"):
            with self.subTest(missing=missing), self.assertRaises(
                    psycopg.errors.NotNullViolation):
                self._mirror(**{missing: None})

    def test_A_VALIDITY_WINDOW_RUNS_FORWARD(self):
        """An open window (`valid_to IS NULL`) is the common case — a
        current resident. A CLOSED one that ends before it starts is not
        a window, and the engine resolves memberships as-valid-in-the-
        impact-window, so a backwards one silently matches nothing or
        everything depending on the comparison."""
        self._mirror(valid_to=None)
        self._mirror(valid_to=NOW + timedelta(days=1))
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._mirror(valid_from=NOW, valid_to=NOW - timedelta(days=1))

    def test_A_SOURCE_CANNOT_CLAIM_FRESHNESS_FROM_THE_FUTURE(self):
        """**§5.5 makes staleness a DOUBT AXIS** — data stale past its
        freshness threshold triggers inclusion-bias. Freshness is
        `now - as_of`, so an `as_of` LATER than the moment we mirrored it
        makes stale data look infinitely fresh and **silently switches
        the doubt-expansion OFF**, which is the one direction that
        narrows an audience without anyone deciding to.

        **INTERPRETIVE CHOICE, STATED:** a source whose clock runs ahead
        of ours is REFUSED at mirror time rather than tolerated with a
        skew allowance. A tolerance would be a magic number I invented;
        a refusal is loud, and the alternative to loud here is an
        audience quietly narrowed by a clock fault."""
        self._mirror(as_of=NOW, mirrored_at=NOW)
        self._mirror(as_of=NOW - timedelta(hours=6), mirrored_at=NOW)
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._mirror(as_of=NOW + timedelta(seconds=1), mirrored_at=NOW)

    def test_THE_WORLD_CLOCKS_ARE_REAL_WORLD_CLOCKS(self):
        """`0045`'s lesson on a table whose clocks decide who is warned.
        The two BELIEF clocks have their own witness below, because a
        door proved they were alibiing each other here."""
        far = datetime(2999, 1, 1, tzinfo=timezone.utc)
        old = datetime(1900, 1, 1, tzinfo=timezone.utc)
        for bad in (far, old):
            with self.subTest(field="valid_from", year=bad.year):
                with self.assertRaises(psycopg.errors.CheckViolation):
                    self._mirror(valid_from=bad, valid_to=None)
            with self.subTest(field="valid_to", year=bad.year):
                with self.assertRaises(psycopg.errors.CheckViolation):
                    self._mirror(valid_from=old if bad is far else far,
                                 valid_to=bad)

    def test_THE_RELATION_IS_A_CLOSED_SET(self):
        """§5.5 names the SIS relations: residence, registration, roles.
        **Meeting times/locations are NOT modelled in v1 and that is
        declared, not forgotten** — they are the gravest half of the
        where-will-this-person-be map, and the catalog witness below is
        what stops one landing outside the restraint later."""
        for good in ("residence", "registration", "role"):
            self._mirror(relation=good)
        for bad in ("meeting", "schedule", "", "Residence"):
            with self.subTest(relation=bad), self.assertRaises(
                    psycopg.errors.CheckViolation):
                self._mirror(relation=bad)

    # **THERE IS NO CROSS-TENANT WITNESS IN THIS FILE, AND THAT IS A
    # DECISION.** I wrote one and it FAILED BY PASSING: a T2 row landed
    # while the session claimed T1. The reason is structural — this
    # suite connects as `postgres`, a SUPERUSER, and **a superuser
    # bypasses RLS entirely**, so the witness could never reach its own
    # condition. A witness that cannot fail is not a witness.
    #
    # Nor is the fix to grant a probe role INSERT here: this table
    # deliberately grants NOTHING, so such a probe would be refused for
    # PRIVILEGE and pass for the wrong reason — the empty-witness trap
    # `db/apply_harness.py` already names.
    #
    # The law IS proven, live and as a NON-SUPERUSER, in
    # `db/apply_harness.py` §4: it derives over EVERY non-global spine
    # table that RLS is enabled + FORCEd with a policy carrying the
    # tenant predicate ITSELF on both read and write, then reads two
    # tenants' rows back as `spine_app`. **This table is inside that
    # derivation the day it exists** — which is why the harness runs in
    # this slice's gate and not only the unit suite. Restating the law a
    # third time here is the restatement-shaped guard architecture G-17
    # was refused for.

    # ── §5.5's ANTI-LOCATING GUARD ───────────────────────────────────
    def test_NO_RELATION_ANYWHERE_DEPENDS_ON_THIS_TABLE_AT_ANY_DEPTH(self):
        """**THE LAW OF THIS TABLE, restated after a door built the
        forbidden map THREE WAYS past the first version.**

        `0050` asked: does any relation depend on BOTH `member_ref` and
        `entity_ref`? A door answered it with two SIBLING views —
        `v_person(membership_id, member_ref)` and
        `v_place(membership_id, entity_ref)` — joined on the row id I
        had handed out. Neither carries both, so neither half tripped.
        Then it built a view ON those views: `pg_depend` rows against
        `spine.memberships` were ZERO, because my query asked only for
        DIRECT dependents.

        **So the law is no longer about which columns.** §5.5's only
        lawful path is the criteria engine's typed joins — application
        code, not a view — so **NO RELATION ANYWHERE MAY DEPEND ON THIS
        TABLE AT ALL, at any depth, on any column.** That needs no list
        of shapes to enumerate, and every one of the door's relational
        attacks fails it. The closure is computed here, not assumed."""
        with self.conn.cursor() as cur:
            cur.execute(
                "WITH RECURSIVE reaches AS ("
                "  SELECT DISTINCT rw.ev_class AS rel "
                "  FROM pg_depend d JOIN pg_rewrite rw ON rw.oid = d.objid "
                f"  WHERE d.refobjid = '{TABLE}'::regclass "
                "    AND d.classid = 'pg_rewrite'::regclass "
                "  UNION "
                "  SELECT rw.ev_class "
                "  FROM reaches r "
                "  JOIN pg_depend d ON d.refobjid = r.rel "
                "  JOIN pg_rewrite rw ON rw.oid = d.objid "
                "  WHERE d.classid = 'pg_rewrite'::regclass "
                "    AND rw.ev_class <> r.rel) "
                "SELECT n.nspname || '.' || c.relname FROM reaches r "
                "JOIN pg_class c ON c.oid = r.rel "
                f"JOIN pg_namespace n ON n.oid = c.relnamespace "
                f"WHERE c.oid <> '{TABLE}'::regclass")
            self.assertEqual(
                [], [r[0] for r in cur.fetchall()],
                "a relation reaches the memberships mirror. §5.5: "
                "membership data is queryable ONLY through the criteria "
                "engine's typed joins — a view is not a typed join, and "
                "two views sharing a row id are a person-location map "
                "assembled at query time")

    # **WHAT THIS GUARD DOES NOT COVER, SAID PLAINLY RATHER THAN
    # IMPLIED.** The door's third attack was a `SECURITY INVOKER`
    # FUNCTION, and no catalog predicate here reaches it: a function is
    # not a relation, and an invoker function is indistinguishable in
    # the catalog from the criteria engine's own typed joins — both are
    # code that reads the table with the caller's privileges. The
    # harness bans `SECURITY DEFINER` in every non-system schema, which
    # closes the ELEVATING case; the non-elevating one is bounded only
    # by who may read the table at all.
    #
    # And that is the second thing `0050` got wrong: it said "no role is
    # granted anything on this table", which is FALSE of a real
    # deployment — the application role holds SELECT on every table in
    # `spine`, because that is how the engine reads it. `0051` corrects
    # the COMMENT rather than leaving it to be re-read as true. The
    # residual is honest and small: an operator who can already run
    # application code can already read the mirror; what CANNOT exist is
    # a stored surface a human queries ad hoc, and that is what the
    # closure above forbids.

    def test_NO_ROLE_A_DEPLOYMENT_CREATES_READS_THIS_TABLE_AT_ALL(self):
        """Derived over EVERY role the cluster has, `pg_` roles INCLUDED
        and named rather than filtered. The mirror has no console
        projection and no reader by design: the criteria engine reaches
        it as the application, and **the residual is a DEPLOYMENT law —
        never grant `pg_read_all_data` to a campus login.**"""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT rolname FROM pg_roles WHERE NOT rolsuper "
                f"AND rolname <> (SELECT relowner::regrole::text FROM "
                f"     pg_class WHERE oid = '{TABLE}'::regclass)")
            roles = [r[0] for r in cur.fetchall()]
            self.assertTrue(roles, "no unprivileged role exists, so this "
                                   "witness cannot fail")
            self.assertTrue(UNAVOIDABLE & set(roles),
                            "the pinned unavoidable roles are not in the "
                            "swept set, so pinning them proves nothing")
            exposed = []
            for role in roles:
                if role in UNAVOIDABLE:
                    continue
                if role == "spine_app":
                    # **THE COMMENT ABOVE PREDICTED THIS DAY** — 0051's
                    # correction: "the application role holds SELECT on
                    # every table in spine, BECAUSE THAT IS HOW THE
                    # ENGINE READS IT." 0116 made that role real
                    # (Q8's ruled arc), so the criteria engine's own
                    # identity may reach the mirror — RLS-bound, campus-
                    # scoped, proven live in the harness. What this
                    # witness still forbids is unchanged and is the
                    # law's whole point: any OTHER deployment role — a
                    # console reader, an analyst login, an ad-hoc human
                    # surface — reading where a person will be.
                    continue
                for col in LOCATING:
                    cur.execute(f"SELECT has_column_privilege(%s, '{TABLE}', "
                                "%s, 'SELECT')", (role, col))
                    if cur.fetchone()[0]:
                        exposed.append((role, col))
            self.assertEqual([], exposed,
                             "a deployment role can read the mirror — the "
                             "only lawful reader is the criteria engine's "
                             "typed joins")

    def test_EVERY_COLUMN_ON_THIS_TABLE_IS_RULED_ON_WHATEVER_ITS_TYPE(self):
        """**`0050`'s version filtered `format_type(...) = 'text'`, and a
        door landed both of the examples its own docstring named.**
        `meeting_at timestamptz`, `schedule jsonb`, `room_id uuid`,
        `room_ref varchar(64)` and `rooms text[]` all passed clean, and
        `SELECT member_ref, meeting_at FROM spine.memberships` was a
        literal where-will-this-person-be surface that satisfied both
        guards. **My sabotage had picked the one type the filter
        covered** — which is what a sabotage written by the same hand
        that wrote the filter will do.

        So the column set is now pinned WHOLE and TYPE-BLIND: every
        column, whatever its type, must be listed here, which forces a
        human to rule on any addition — a schedule column most of
        all."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT a.attname FROM pg_attribute a "
                f"WHERE a.attrelid = '{TABLE}'::regclass AND a.attnum > 0 "
                "  AND NOT a.attisdropped ORDER BY a.attnum")
            columns = [r[0] for r in cur.fetchall()]
        self.assertEqual(
            columns,
            ["membership_id", "tenant_id", "member_ref", "entity_ref",
             "relation", "valid_from", "valid_to", "source", "as_of",
             "mirrored_at", "superseded_at"],
            "a column landed on the memberships mirror. If it names, "
            "places or SCHEDULES a person it belongs in LOCATING and the "
            "guard above must cover it — §5.5 calls residence + "
            "registration + meeting schedules a where-will-this-person-be "
            "map, and v1 models no schedules")

    # ── the laws a door found unwitnessed ────────────────────────────
    def test_EACH_ASSERTION_CLOCK_IS_WITNESSED_ALONE(self):
        """A door proved `0050`'s clock witness let either belief clock
        be dropped: each subtest set the SIBLING field to the same bad
        value, so one surviving constraint satisfied a generic
        `assertRaises`. **The two alibied each other.** Each is driven
        here with its sibling LAWFUL and every other invariant
        satisfiable, so only the named constraint can refuse."""
        far = datetime(2999, 1, 1, tzinfo=timezone.utc)
        old = datetime(1900, 1, 1, tzinfo=timezone.utc)
        # `mirrored_at` alone: far future keeps `as_of <= mirrored_at`
        # true and `as_of <= now()` true, so only its own clock can fire.
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._mirror(as_of=NOW, mirrored_at=far)
        # `as_of` alone: 1900 is in the past, so 0051's future-freshness
        # trigger cannot intercept, and `as_of <= mirrored_at` holds.
        with self.assertRaises(psycopg.errors.CheckViolation):
            self._mirror(as_of=old, mirrored_at=NOW)

    def test_THE_ALPHABET_LAW_BINDS_ALL_THREE_NAME_COLUMNS(self):
        """A door dropped all three `_is_a_name` CHECKs and every test
        stayed green — the ledger listed them under BUILT beside "8
        witnesses". Enforcing a law and witnessing it are two acts."""
        for field in ("member", "entity", "source"):
            for bad in ("has a space", "x" * 65, "", "tab\there"):
                with self.subTest(field=field, value=bad[:12]):
                    with self.assertRaises(psycopg.errors.CheckViolation):
                        self._mirror(**{field: bad})

    def test_A_RE_RUN_BATCH_DOES_NOT_DOUBLE_COUNT_A_PERSON(self):
        """§5.5's magnitude-anomaly bands (>5% / >25 members) are counted
        against this data, and **a re-run batch is the ORDINARY case for
        an SIS mirror** — a door found nothing at rest preventing the
        same membership from landing twice and inflating an audience."""
        self._mirror(member="member-2201", entity="space-aspen-hall-3f")
        with self.assertRaises(psycopg.errors.UniqueViolation):
            self._mirror(member="member-2201", entity="space-aspen-hall-3f")
        # …a DIFFERENT source asserting the same fact is a distinct
        # belief, not a duplicate, and must still land.
        self._mirror(member="member-2201", entity="space-aspen-hall-3f",
                     source="sis.registrar")

    def test_A_BELIEF_IS_SUPERSEDED_NEVER_REWRITTEN_OR_DELETED(self):
        """`impact_snapshots.memberships_digest` is sealed IMMUTABLE
        (`0006`), so an audience must stay reproducible against what we
        BELIEVED. A door found rows freely UPDATE-able and DELETE-able,
        under a comment saying BITEMPORAL — which promises exactly the
        belief history an overwrite destroys."""
        mid = self._mirror(member="member-3301")
        with self.conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute(f"UPDATE {TABLE} SET entity_ref = 'space-elsewhere' "
                            "WHERE membership_id = %s", (mid,))
        with self.conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute(f"DELETE FROM {TABLE} WHERE membership_id = %s",
                            (mid,))
        # the lawful correction: supersede, then mirror the new belief.
        with self.conn.cursor() as cur:
            cur.execute(f"UPDATE {TABLE} SET superseded_at = %s WHERE "
                        "membership_id = %s", (NOW, mid))
            self.assertEqual(cur.rowcount, 1)
        self._mirror(member="member-3301", entity="space-elsewhere")

    def test_A_SOURCE_CANNOT_CLAIM_FRESHNESS_FROM_THE_FUTURE_FOR_REAL(self):
        """`0050` wrote `CHECK (as_of <= mirrored_at)` and a header
        arguing the COST of refusing a fast clock. **Both values are
        writer-supplied**, so a door landed `as_of = mirrored_at =
        2099` — the refusal refused nothing and the cost passage argued
        for a restraint that was not there. The law is `as_of <= now()`."""
        soon = datetime.now(timezone.utc) + timedelta(days=30)
        with self.assertRaises(psycopg.errors.RaiseException):
            self._mirror(as_of=soon, mirrored_at=soon)
        # and the lawful backfill — historical belief-time — still lands.
        old = datetime.now(timezone.utc) - timedelta(days=400)
        self._mirror(member="member-4401", as_of=old, mirrored_at=old)


if __name__ == "__main__":
    unittest.main()
