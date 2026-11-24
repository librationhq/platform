"""THE COMPLETION WALK'S OBSERVER, ASKED OF THE FOLD'S OWN LOGIN (#640 under
#482; stage seven's attack, section 7, traps 3 and 4).

The walk asks every new connection who it is (`walk_case.Logins`, `WHO`). The
heartbeat's sealing socket is the fold's own login, which may read no part of
`spine.tenants` (0143); an observer that cannot ask it, and records the error
instead, would accept a socket of any identity. These witnesses open the real
sockets on the class's own database and read what the observer recorded:

- O1  the fold's socket, opened by `worker._connect_fold`, answers the fold's
      identity (its login, no superuser, no bypass, row security on, nothing
      visible with no campus set) and is lawful;
- O2  the worker's application socket answers the application's identity and
      is lawful; it is labelled apart from the fold's socket;
- O3  the fold's login opened anywhere but `worker._connect_fold` is NOT
      lawful."""
import unittest

import psycopg

from packages.spine.tests import db_util
from packages.spine.tests import walk_case as case
from packages.spine.tests.app_role_fixture import (
    APP_DSN, install_app_login, install_fold_login)

T1 = db_util.TENANT
FOLD = ["spine_fold", "spine_fold", False, False, "on", 0]
APP = ["spine_app", "spine_app", False, False, "on", 0]


class TheObserverAsksTheFold(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        install_app_login(cls)
        cls.fold_dsn = install_fold_login(cls)
        # a staged row on the campus, so "nothing visible with no campus
        # set" is asked of a relation that holds a row
        with psycopg.connect(db_util.DSN, autocommit=True) as owner:
            owner.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (T1,))
            card = owner.execute("INSERT INTO spine.cards (tenant_id) "
                                 "VALUES (%s) RETURNING card_id",
                                 (T1,)).fetchone()[0]
            owner.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'report.received', "
                "'{\"_actor\": {\"type\": \"human\", \"ref\": "
                "\"walk-observer@example.edu\"}}')", (T1, card))

    def _seen(self, opener_fn):
        logins = case.Logins().install()
        try:
            conn = opener_fn()
        finally:
            logins.uninstall()
        self.addCleanup(conn.close)
        [(_step, opener, who, _key)] = logins.seen
        return opener, who

    def test_O1_the_fold_s_socket_answers_the_fold_s_identity(self):
        from packages.spine import worker
        opener, who = self._seen(
            lambda: worker._connect_fold(self.fold_dsn, T1))
        self.assertEqual(who, FOLD, f"the observer could not ask the fold's "
                         f"socket who it is ({opener})")
        self.assertTrue(case.lawful(opener, who), opener)

    def test_O2_the_worker_s_application_socket_is_told_apart(self):
        from packages.spine import worker
        app_opener, app_who = self._seen(lambda: worker._connect(APP_DSN, T1))
        fold_opener, _ = self._seen(
            lambda: worker._connect_fold(self.fold_dsn, T1))
        self.assertEqual(app_who, APP)
        self.assertTrue(case.lawful(app_opener, app_who), app_opener)
        self.assertNotEqual(app_opener, fold_opener, "the application's and "
                            "the fold's sockets carry one label")

    def test_O3_the_fold_s_login_opened_elsewhere_is_not_lawful(self):
        opener, who = self._seen(
            lambda: psycopg.connect(self.fold_dsn, autocommit=True))
        self.assertEqual(who, FOLD)
        self.assertFalse(case.lawful(opener, who),
                         f"a fold socket the heartbeat did not open was "
                         f"taken as lawful ({opener})")
