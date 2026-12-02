"""Witnesses for issue 1075 (pull request 1138): the gaps its review found,
written by that reviewer on the judged head (e4ec034c). Not findings.

Each test passes on main and goes red under a break of a rule main keeps
but the change's own tests would let pass:
  G1  the same artifact, read again after its ratifier is deactivated and
      reactivated, is read anew each time, and the next emergency gets the
      attempt the last read promised (killed: one artifact's answer kept
      for its next read);
  G2  a new seat given the ratifier's old handle after a rename does not
      arm the artifact, on the read and in the runtime alike (killed: the
      actors judged by handle lookup, not by the runtime's function);
  G3  the read follows the runtime's own actors function as the database
      holds it (killed: any copy of the actors' rule in its place).
Fictional seats and campuses only.
"""
import importlib
import unittest

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh


class HandoffReadGaps1075(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def _ratify(self, owner='dean-rivera'):
        gh.handoff_login(self)
        body = {**gh.handoff_body(self), 'owner_handle': owner}
        response = self.client.post('/api/console/emergency-handoff/artifacts', json=body)
        self.assertEqual(response.status_code, 201, response.text)
        gh.handoff_fold(self)
        return response.json()['artifact_id']

    def _read(self, artifact, reader='dean-rivera'):
        self.client.cookies.clear()
        response = self.client.post('/api/console/session/login',
                                    json={'handle': reader, 'password': 'meridian-sandbox'})
        self.assertEqual(response.status_code, 200, response.text)
        response = self.client.get('/api/console/emergency-handoff/artifacts/' + artifact)
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        return body['effective_status'], body['runtime_reason']

    def _seat(self, handle, like='dean-rivera'):
        self.assertEqual(self.conn.execute(
            'INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,active) '
            "SELECT %s,%s,'Fictional Seat',password_hash,true FROM spine.operators "
            'WHERE tenant_id=%s AND handle=%s', (db_util.TENANT, handle, db_util.TENANT, like)).rowcount, 1)

    def _set(self, handle, assignment):
        self.assertEqual(self.conn.execute('UPDATE spine.operators SET ' + assignment +
                                           ' WHERE tenant_id=%s AND handle=%s',
                                           (db_util.TENANT, handle)).rowcount, 1)

    def _emergency(self, card):
        path, fake = gh.cutc_fake(self)
        gh.cutc_beat(self, fake, 'fictional-gap-1075')
        gh.handoff_login(self)
        response = self.client.get('/api/console/cards/' + card + '/emergency-handoff')
        self.assertEqual(response.status_code, 200, response.text)
        episode = response.json()['episode']
        return ((episode['phase'], episode['manual_reason'],
                 [(a['contact_index'], a['outcome']) for a in episode['attempts']]),
                gh.cutc_store(path, db_util.TENANT)[1])

    def test_G1_the_same_artifact_read_again_after_a_change_is_read_anew(self):
        """Break: one artifact's answer is kept for its next read."""
        self._seat('fictional-ops-lead')
        _, card = gh.cutc_card(self)
        artifact = self._ratify(owner='fictional-ops-lead')
        self.assertEqual(self._read(artifact), ('valid', None))
        self._set('dean-rivera', 'active=false')
        self.assertEqual(self._read(artifact, reader='fictional-ops-lead'),
                         ('owner_unavailable', 'owner_unavailable'))
        self._set('dean-rivera', 'active=true')
        self.assertEqual(self._read(artifact), ('valid', None))
        self.assertEqual(self._emergency(card), (('awaiting_human', None, [(0, 'accepted')]), {'accepted': 1}))

    def test_G2_a_new_seat_under_the_ratifiers_old_handle_does_not_arm_it(self):
        """Break: the actors judged by handle, not by the runtime's function."""
        _, card = gh.cutc_card(self)
        artifact = self._ratify(owner='dean-rivera')
        self._seat('fictional-ops-lead')
        self._set('dean-rivera', "handle='fictional-dean-renamed'")
        self._seat('dean-rivera', like='fictional-ops-lead')
        self.assertEqual(self._read(artifact), ('owner_unavailable', 'owner_unavailable'))
        self.assertEqual(self._emergency(card), (('manual_required', 'owner_unavailable', []), {}))

    def test_G3_the_read_follows_the_runtimes_own_actors_function(self):
        """Break: any copy of the actors' rule in place of the function."""
        artifact = self._ratify()
        self.assertEqual(self._read(artifact), ('valid', None))
        original = self.conn.execute(
            "SELECT pg_get_functiondef('spine.eh_authority_actors(spine.emergency_handoff_artifacts,uuid)'"
            '::regprocedure)').fetchone()[0]
        self.conn.execute('CREATE OR REPLACE FUNCTION spine.eh_authority_actors('
                          'a spine.emergency_handoff_artifacts,task_owner uuid) RETURNS boolean '
                          'LANGUAGE sql STABLE AS $$ SELECT false $$')
        try:
            self.assertEqual(self._read(artifact), ('owner_unavailable', 'owner_unavailable'))
        finally:
            self.conn.execute(original)
        self.assertEqual(self._read(artifact), ('valid', None))


if __name__ == '__main__':
    unittest.main()
