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

    def _mirror(self, *, tenant=T1, member="member-2201",
                entity="space-aspen-hall-3f", relation="residence",
                valid_from=NOW - timedelta(days=30), valid_to=None,
                source="sis.housing", as_of=NOW, mirrored_at=NOW):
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

    def test_EVERY_CLOCK_ON_THIS_TABLE_IS_A_REAL_WORLD_CLOCK(self):
        """`0045`'s lesson, on a table whose clocks decide who is warned:
        a requirement without a law behind it is a crash waiting for
        lawful data."""
        far = datetime(2999, 1, 1, tzinfo=timezone.utc)
        old = datetime(1900, 1, 1, tzinfo=timezone.utc)
        for field in ("valid_from", "valid_to", "as_of", "mirrored_at"):
            for bad in (far, old):
                with self.subTest(field=field, year=bad.year):
                    with self.assertRaises(psycopg.errors.CheckViolation):
                        kw = {field: bad}
                        # keep the other invariants satisfiable
                        if field == "valid_from":
                            kw["valid_to"] = None
                        if field == "as_of":
                            kw["mirrored_at"] = bad
                        if field == "mirrored_at":
                            kw["as_of"] = old
                        self._mirror(**kw)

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
    def test_NO_QUERY_SURFACE_ANYWHERE_JOINS_A_PERSON_TO_A_PLACE(self):
        """**THE LAW OF THIS TABLE.** §5.5: membership data is queryable
        *"only through the criteria engine's typed joins"* — *"no ad-hoc
        person-location query surface exists anywhere in the system"*.

        Neither column locates anyone alone; **a relation depending on
        BOTH is the map.** Asked of `pg_depend`, which records a view's
        rewrite dependency per COLUMN, so `SELECT member_ref AS who,
        entity_ref AS where` is caught where a scan for column NAMES
        would not be. Any schema, any name, any time."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT dependent.relname, "
                "       array_agg(DISTINCT a.attname ORDER BY a.attname) "
                "FROM pg_depend d "
                "JOIN pg_rewrite rw ON rw.oid = d.objid "
                "JOIN pg_class dependent ON dependent.oid = rw.ev_class "
                "JOIN pg_attribute a ON a.attrelid = d.refobjid "
                "                   AND a.attnum = d.refobjsubid "
                f"WHERE d.refobjid = '{TABLE}'::regclass "
                "  AND d.classid = 'pg_rewrite'::regclass "
                "  AND a.attname = ANY (%s) "
                "GROUP BY 1", (list(LOCATING),))
            locating = [rel for rel, cols in cur.fetchall()
                        if set(cols) == set(LOCATING)]
        self.assertEqual(
            [], locating,
            "a query surface joins a person to a place — that is the "
            "where-will-this-person-be map §5.5 says exists nowhere in "
            "this system")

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
                for col in LOCATING:
                    cur.execute(f"SELECT has_column_privilege(%s, '{TABLE}', "
                                "%s, 'SELECT')", (role, col))
                    if cur.fetchone()[0]:
                        exposed.append((role, col))
            self.assertEqual([], exposed,
                             "a deployment role can read the mirror — the "
                             "only lawful reader is the criteria engine's "
                             "typed joins")

    def test_THE_LOCATING_SET_COVERS_EVERY_COLUMN_THAT_COULD_LOCATE(self):
        """**The gap this file's shape leaves, named — G-18's lesson
        applied in advance.** `LOCATING` is a literal pair, and §5.4's
        restraint failed exactly because a person-column landed outside
        such a literal. So the CATALOG is asked which text columns this
        table actually has: a new one must be ruled here, by a human,
        before it can land. `meeting_at` / `room_ref` / any schedule
        column is the case this exists to stop."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT a.attname FROM pg_attribute a "
                f"WHERE a.attrelid = '{TABLE}'::regclass AND a.attnum > 0 "
                "  AND NOT a.attisdropped "
                "  AND format_type(a.atttypid, a.atttypmod) = 'text'")
            text_columns = {r[0] for r in cur.fetchall()}
        self.assertEqual(
            text_columns, {"relation", "source", *LOCATING},
            "a new text column landed on the memberships mirror: if it "
            "names, places or SCHEDULES a person it belongs in LOCATING "
            "— §5.5 calls residence + registration + meeting schedules a "
            "where-will-this-person-be map, and v1 models no schedules")


if __name__ == "__main__":
    unittest.main()
