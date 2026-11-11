"""THE FICTIONAL CAMPUS'S ROLES, AND THE ONE READER THAT ANSWERS FROM THEM
(REG-1; the founder's ruling 259 of 2026-10-13, class 5; ruling 140 of
2026-09-30 for the shield seats).

`db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md` is the registry the hand consults
to settle later campus-fact forks; migration 0135 seeds its first table into
`spine.operator_roles`; `packages/spine/roles.py` reads it. Written by maker
5103 (Claude Opus 5.5) before the table and the reader existed.

The failure modes each witness below is named for, written first:
  1. The seed drifts from the file: a row on one side only, a role or a zone
     spelled otherwise, a display name the directory spells otherwise. The
     hand would then fill a fork from a file that lies about the database.
  2. `holds` answers wrongly: a zoned grant answers for another zone or for
     no zone; a campus-wide grant misses a zone; a seat answers for a role it
     was never granted; a seat that has left (0092's `active`) still holds.
  3. `holders` names a seat that does not hold the role there, misses one
     that does, or names a seat that has left.
  4. The table admits a grant its laws refuse: a role outside the four, a
     seat the directory never had, a second shield officer on one campus, a
     shield seat scoped to a zone.
  5. Row-level security does not bind it: a second campus reads the first
     campus's grants as the application role, or the reader answers about a
     campus the session is not in.
  6. Ruling 140's enclosure fails: a shield seat is granted on a campus that
     is not fictional, or an existing grant is moved into one by an UPDATE of
     its role or of its campus (round 2, door 5108's A2).
  7. The reader answers a role outside the four as "nobody holds it", so a
     caller's typo reads as no approver or no shield officer (round 2, door
     5107's A4).

What this file does not witness: who CALLS the reader. No consumer is wired
in this unit (AC-2's cure 5 and AC-16's fork F-2 consume it in their own
rounds), so nothing here proves an approval or a shield resolution is
refused; and a non-synthetic tenant flipped from synthetic after a shield
seat exists keeps it (the enclosure's ceiling, 0135's header).

Disclosed 2026-10-13 (round 2; doors 5107 and 5108, each their A1): the
application role can create a shield seat on a non-synthetic campus by
flipping the flag. spine_app may UPDATE its own campus's `synthetic` (0116),
so in one session it can set it to true, seat a shield_officer, and set it
back; the enclosure fires on a write of a grant only, and nothing here
witnesses or refuses the flip. The cure (a trigger on spine.tenants refusing
the flip, or revoking spine_app's UPDATE on that column, allowing for the two
existing tests that set the fixture campus's flag to false) is a
precondition for AC-16's consumer and for any real campus, docketed by the
hand as FOLD-ROLE-1 with ruling 262's closures.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.roles import holders, holds  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
#: A second fictional campus, rowless: the RLS witness's other side.
T2 = "00000000-0000-4000-8000-0000000005b2"
#: A campus that is NOT fictional (synthetic false): ruling 140's other side.
REAL = "00000000-0000-4000-8000-0000000005c3"
REGISTRY = (pathlib.Path(__file__).resolve().parents[3]
            / "db" / "fixtures" / "FICTIONAL_CAMPUS_REGISTRY.md")


def _registry_rows():
    """Section 1's table, parsed: (handle, display name, role, zone) per
    row, `*` read as NULL. Only the first table after the section 1
    heading; section 2 is not seeded and is never compared."""
    lines = REGISTRY.read_text().splitlines()
    start = next(i for i, line in enumerate(lines)
                 if line.startswith("## 1 "))
    rows = []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        if not line.startswith("|"):
            if rows:
                break
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[0] in ("handle", "---"):
            continue
        handle, display, role, zone = cells[:4]
        rows.append((handle, display, role, None if zone == "*" else zone))
    return rows


class OperatorRoles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _grant(self, cur, handle, role, zone=None, tenant=T1):
        cur.execute("INSERT INTO spine.operator_roles (tenant_id, handle, "
                    "role, zone, granted_by) VALUES (%s, %s, %s, %s, "
                    "'reg1-witness')", (tenant, handle, role, zone))

    def test_the_SEED_matches_REGISTRY_handle_display_role_and_zone(self):
        """Failure mode 1: each seeded handle, display name, role and zone."""
        want = _registry_rows()
        self.assertGreaterEqual(len(want), 8, "the registry's first table "
                                "parsed to almost nothing, so this "
                                "comparison would be empty")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT o.handle, o.display_name, r.role, r.zone "
                "FROM spine.operator_roles r JOIN spine.operators o "
                "ON o.tenant_id = r.tenant_id AND o.handle = r.handle "
                "WHERE r.tenant_id = %s", (T1,))
            got = cur.fetchall()
        self.assertEqual(
            sorted(got, key=repr), sorted(want, key=repr),
            "migration 0135's seeded handle, display name, role or zone "
            "disagrees with section 1 of "
            "db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md")

    def test_HOLDS_reads_zone_campus_wide_and_a_seat_that_has_left(self):
        """Failure mode 2, on the seeded rows."""
        def h(handle, role, zone=None):
            return holds(self.conn, tenant_id=T1, handle=handle, role=role,
                         zone=zone)
        # a campus-wide grant answers for every zone and for none
        for zone in (None, "zone-north", "bldg-cedar", "space-loop-hall"):
            self.assertTrue(h("dean-rivera", "approver", zone), zone)
        # a zoned grant answers for its own zones only
        for zone in ("zone-north", "bldg-aspen", "bldg-cedar",
                     "floor-aspen-2"):
            self.assertTrue(h("ops-lead", "approver", zone), zone)
        for zone in (None, "space-loop-hall", "space-aspen-lobby"):
            self.assertFalse(h("ops-lead", "approver", zone),
                             f"a zoned approver answered for {zone!r}")
        # a seat holds the roles it was granted, and no other
        self.assertTrue(h("r-okafor", "on_call"))
        self.assertFalse(h("r-okafor", "approver", "zone-north"))
        self.assertTrue(h("shield-officer", "shield_officer"))
        self.assertFalse(h("shield-backup", "shield_officer"))
        self.assertTrue(h("shield-backup", "shield_backup"))
        self.assertFalse(h("loop-nobody", "approver"))
        # a seat that has left holds nothing (0092: disabled, never deleted)
        with self.conn.transaction(force_rollback=True), \
                self.conn.cursor() as cur:
            cur.execute("UPDATE spine.operators SET active = false "
                        "WHERE tenant_id = %s AND handle = 'dean-rivera'",
                        (T1,))
            self.assertFalse(h("dean-rivera", "approver", "zone-north"),
                             "a seat that has left still approves")

    def test_HOLDERS_names_exactly_the_seats_that_hold_there(self):
        """Failure mode 3."""
        def who(role, zone=None):
            return holders(self.conn, tenant_id=T1, role=role, zone=zone)
        self.assertEqual(who("approver", "bldg-aspen"),
                         ["dean-rivera", "ops-lead"])
        self.assertEqual(who("approver", "space-loop-hall"), ["dean-rivera"])
        self.assertEqual(who("approver"), ["dean-rivera"])
        self.assertEqual(who("on_call"), ["r-okafor"])
        self.assertEqual(who("shield_officer"), ["shield-officer"])
        self.assertEqual(who("shield_backup"), ["shield-backup"])
        with self.conn.transaction(force_rollback=True), \
                self.conn.cursor() as cur:
            cur.execute("UPDATE spine.operators SET active = false "
                        "WHERE tenant_id = %s AND handle = 'dean-rivera'",
                        (T1,))
            self.assertEqual(who("approver", "zone-north"), ["ops-lead"],
                             "a seat that has left is still named")

    def test_the_TABLE_REFUSES_what_its_laws_refuse(self):
        """Failure mode 4: each refusal checked by the constraint's own
        name, so a refusal for another reason is not counted."""
        cases = (
            (("ops-lead", "janitor"), psycopg.errors.CheckViolation,
             "operator_roles_role_is_known"),
            (("loop-nobody", "approver", "zone-north"),
             psycopg.errors.ForeignKeyViolation,
             "operator_roles_seat_is_in_the_directory"),
            (("ops-lead", "shield_officer"), psycopg.errors.UniqueViolation,
             "operator_roles_one_shield_seat_each"),
            (("shield-officer", "shield_officer", "zone-north"),
             psycopg.errors.CheckViolation,
             "operator_roles_shield_is_campus_wide"),
        )
        for args, error, name in cases:
            with self.subTest(constraint=name), \
                    self.conn.transaction(force_rollback=True), \
                    self.conn.cursor() as cur:
                with self.assertRaises(error) as caught:
                    self._grant(cur, *args)
                self.assertEqual(caught.exception.diag.constraint_name, name)

    def test_a_SECOND_CAMPUS_sees_NOTHING_and_the_reader_refuses_it(self):
        """Failure mode 5, as `spine_app` (0116), on which RLS binds;
        `test_rls_probe` covers the table's write rule the same way."""
        seeded = len(_registry_rows())
        with self.conn.transaction(force_rollback=True), \
                self.conn.cursor() as cur:
            cur.execute("SET LOCAL ROLE spine_app")
            for tenant, want in ((T1, seeded), (T2, 0), ("", 0)):
                cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                            (tenant,))
                cur.execute("SELECT count(*) FROM spine.operator_roles")
                self.assertEqual(cur.fetchone()[0], want, tenant or "none")
            cur.execute("SELECT set_config('app.tenant_id', %s, true)", (T2,))
            with self.assertRaises(ValueError):
                holds(self.conn, tenant_id=T1, handle="dean-rivera",
                      role="approver")
            with self.assertRaises(ValueError):
                holders(self.conn, tenant_id=T1, role="approver")

    def test_a_SHIELD_SEAT_outside_the_FICTIONAL_ENCLOSURE_is_REFUSED(self):
        """Failure mode 6 (ruling 140): on a campus that is not fictional
        the shield seats are refused, and an approver is not, so the
        refusal is the enclosure's and not a refusal of everything."""
        with self.conn.transaction(force_rollback=True), \
                self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name) VALUES (%s, 'reg1-not-fiction', "
                        "'Not Fiction (reg1 witness)')", (REAL,))
            cur.execute("SELECT set_config('app.tenant_id', %s, true)",
                        (REAL,))
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                        "display_name, password_hash) VALUES (%s, "
                        "'reg1-seat', 'Reg1 Seat', crypt('x', "
                        "gen_salt('bf')))", (REAL,))
            for role in ("shield_officer", "shield_backup"):
                with self.subTest(role=role):
                    with self.assertRaises(psycopg.errors.CheckViolation) \
                            as caught, \
                            self.conn.transaction(force_rollback=True):
                        self._grant(cur, "reg1-seat", role, tenant=REAL)
                    self.assertIn("fictional enclosure",
                                  str(caught.exception))
            self._grant(cur, "reg1-seat", "approver", "zone-north",
                        tenant=REAL)
            # the UPDATE half: that approver row made a shield seat, and a
            # fictional campus's shield seat moved onto this campus
            for label, stmt, args in (
                    ("role", "UPDATE spine.operator_roles SET role = "
                     "'shield_officer', zone = NULL WHERE tenant_id = %s "
                     "AND handle = 'reg1-seat'", (REAL,)),
                    ("campus", "UPDATE spine.operator_roles SET tenant_id "
                     "= %s, handle = 'reg1-seat' WHERE tenant_id = %s AND "
                     "role = 'shield_officer'", (REAL, T1))):
                with self.subTest(update=label):
                    with self.assertRaises(psycopg.errors.CheckViolation) \
                            as caught, \
                            self.conn.transaction(force_rollback=True):
                        cur.execute(stmt, args)
                    self.assertIn("fictional enclosure",
                                  str(caught.exception))

    def test_the_READER_REFUSES_a_role_outside_the_four(self):
        """Failure mode 7: a misspelt or unknown role is refused, never
        answered as False or as nobody."""
        for role in ("janitor", "Approver", "approvers"):
            with self.subTest(role=role):
                with self.assertRaises(ValueError):
                    holds(self.conn, tenant_id=T1, handle="dean-rivera",
                          role=role)
                with self.assertRaises(ValueError):
                    holders(self.conn, tenant_id=T1, role=role)


if __name__ == "__main__":
    unittest.main()
