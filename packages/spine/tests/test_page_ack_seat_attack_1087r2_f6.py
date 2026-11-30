"""THE ATTACK ON PULL REQUEST 1087, ROUND TWO (issue 547), FINDING 1 (OPEN):
round two's cure took F6 of `test_correction_pages_the_declared` off the
roster's own seat and put it on a seat that a second source names on call.

F6 says "the page goes to the rostered primary": it asserts the page's
`contact_ref` equals the module's `ONCALL`, the seat the roster route was
given. Before the cure `ONCALL` was `dp560-oncall`, a seat nothing else in
the tree names, so a page sent anywhere but the roster's seat failed F6. The
cure moved `ONCALL` to `r-okafor`, which migration 0137 seats as the
campus-wide `on_call` role, the registry `roles.py` reads and the appeal's
routing ranks first. So a page lane that took its contact from that registry
instead of the roster now passes F6, and all twelve of the module's tests.

Measured on head 308e9ff7, the break applied once and restored byte for
byte (sha256 before = after): `paging.sweep_pages` reads its contact as the
registry's `on_call` holder, else the roster's contact. Head: `Ran 12
tests`, `OK`. The module's three pre-cure lines, same break: `FAILED
(failures=2)`, F6 `'r-okafor' != 'dp560-oncall'` (and F9's refusal, which
is why the cure exists).

The witness here is the fixture fact F6 depends on: the seat the roster was
given must be one no other source names on call, and neither of the walk's
two signed-in seats. It fails on the head by construction.

Fictional data only: the seeded fictional seats of 0092 and 0137.
"""
import os
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import roles  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# Modules, not their classes: a TestCase imported here would be run here too.
from packages.spine.tests import test_correction_pages_the_declared as cpd  # noqa: E402,E501
from packages.spine.tests import test_living_loop as loop  # noqa: E402


class F6TellsTheRostersSeatApart(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (db_util.TENANT,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    @unittest.expectedFailure
    def test_F6s_roster_seat_is_named_on_call_by_nothing_but_the_roster(self):
        """EXPECTED_FAILURE: test_correction_pages_the_declared's ONCALL is again a seat no row of spine.operator_roles names on call and neither of the walk's two signed-in seats (as dp560-oncall was, given an operator row of its own so F9 can still sign in as it), so F6 again fails when a page goes anywhere but the roster's seat.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_correction_pages_the_declared.py
        """
        on_call = roles.holders(self.conn, tenant_id=db_util.TENANT,
                                role="on_call")
        self.assertTrue(on_call, "FIXTURE: the registry names nobody on call")
        self.assertNotIn(
            cpd.ONCALL, on_call + [loop.SEAT, loop.OTHER_SEAT],
            "F6 cannot tell the roster's seat from the campus's on_call role "
            "holder: a page sent to the role holder passes it")


if __name__ == "__main__":
    unittest.main()
