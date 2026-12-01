"""Attack, round one, on issue 1075 (DD-021): the read of a standing
emergency handoff says what the next emergency would get.

DD-021: `GET /api/console/emergency-handoff/artifacts/{artifact_id}` says
`valid` (and `runtime_reason: null`) only when an emergency arriving now
would get an automated attempt. Each test below builds a state, reads the
artifact through that route, then drives a fictional web emergency through
the report door, its deflection, two worker beats with the enrolled fake,
and the console's read of the card's handoff, and asserts ONE property: the
read says `valid` exactly when the emergency got its accepted attempt.

Both are OPEN (REVIEW.md, "What you hand back"): each state is reached only
under a condition nobody has said the read supports, and is built by a
FIXTURE row write (the artifact table's immutability trigger disabled and
enabled ALWAYS again inside one transaction, the recipe of the change's own
`_expire`). No product act reaches either. No test sleeps. Fictional campus,
operator and 555-01xx endpoint only.
"""
import importlib
import unittest

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh


class HandoffReadAttack1075R1(unittest.TestCase):
    """OPEN: see the module's docstring."""
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    def _ratify(self, mode):
        gh.handoff_login(self)
        body = {**gh.handoff_body(self), 'mode': mode}
        response = self.client.post('/api/console/emergency-handoff/artifacts', json=body)
        self.assertEqual(response.status_code, 201, response.text)
        gh.handoff_fold(self)
        return response.json()['artifact_id']

    def _read(self, artifact):
        gh.handoff_login(self)
        response = self.client.get('/api/console/emergency-handoff/artifacts/' + artifact)
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def _fixture_rewrite(self, artifact, assignment):
        with self.conn.transaction():
            self.conn.execute('ALTER TABLE spine.emergency_handoff_artifacts '
                              'DISABLE TRIGGER eh_artifact_immutable')
            self.assertEqual(self.conn.execute(
                'UPDATE spine.emergency_handoff_artifacts SET ' + assignment +
                ' WHERE tenant_id=%s AND artifact_id=%s', (db_util.TENANT, artifact)).rowcount, 1)
            self.conn.execute('ALTER TABLE spine.emergency_handoff_artifacts '
                              'ENABLE ALWAYS TRIGGER eh_artifact_immutable')

    def _emergency(self, card):
        path, fake = gh.cutc_fake(self)
        for n in range(2):
            gh.cutc_beat(self, fake, f'fictional-attack-1075-{n}')
        gh.handoff_login(self)
        response = self.client.get('/api/console/cards/' + card + '/emergency-handoff')
        self.assertEqual(response.status_code, 200, response.text)
        episode = response.json()['episode']
        self.assertIsNotNone(episode, response.text)
        return episode, gh.cutc_store(path, db_util.TENANT)[1]

    def _read_agrees_with_the_runtime(self, read, episode, calls):
        attempts = [(a['contact_index'], a['outcome']) for a in episode['attempts']]
        handed_off = (0, 'accepted') in attempts
        self.assertEqual(calls, {'accepted': 1} if handed_off else {}, episode)
        self.assertEqual(
            {'read says valid': read['effective_status'] == 'valid',
             'runtime_reason is null': read['runtime_reason'] is None},
            {'read says valid': handed_off, 'runtime_reason is null': handed_off},
            f"the read says {read['effective_status']!r} / {read['runtime_reason']!r}; "
            f"the emergency got attempts {attempts}, phase {episode['phase']!r}, "
            f"reason {episode['manual_reason']!r}")

    @unittest.expectedFailure
    def test_an_artifact_not_yet_in_its_validity_window_is_not_read_as_valid(self):
        """The state a database clock that steps back across a sealed
        ratification leaves: the artifact's `valid_from` is later than the
        database's clock. The runtime's entry refuses it (`eh_current_epoch`,
        `a.valid_from>moment`, at the attempt's insert; `load_authority` reads
        it too), so the emergency is held with no attempt. The read does not
        judge `valid_from` and says `valid`.
        EXPECTED_FAILURE: #TBD-1075-not-yet-valid, the read judges the artifact's validity window as the runtime's entry does and does not say valid, with a runtime_reason decided for it, while valid_from is later than the read's moment
        EXPECTED_FAILURE_PATH: packages/spine/triage/handoff.py
        """
        _, card = gh.cutc_card(self)
        artifact = self._ratify('fake_auto')
        self._fixture_rewrite(artifact, "valid_from=valid_from+interval '3600 seconds'")
        read = self._read(artifact)
        episode, calls = self._emergency(card)
        self._read_agrees_with_the_runtime(read, episode, calls)

    @unittest.expectedFailure
    def test_an_artifact_rewritten_at_rest_is_not_read_as_valid(self):
        """A human-relay artifact (the change's own table reads it
        `shadow_relay`, as the runtime gives) whose `mode` column is rewritten at rest to `fake_auto`, its immutable
        snapshot and digest unchanged. The runtime's loader refuses it
        (`load_authority`: the columns and the snapshot disagree,
        `store_refused`), so the emergency gets no call. The read trusts the
        column and says `valid`.
        EXPECTED_FAILURE: #TBD-1075-at-rest, the read verifies the artifact's columns against its immutable snapshot as load_authority does and does not say valid for an artifact the loader refuses
        EXPECTED_FAILURE_PATH: packages/spine/triage/handoff.py
        """
        _, card = gh.cutc_card(self)
        artifact = self._ratify('human_relay')
        self._fixture_rewrite(artifact, "mode='fake_auto'")
        read = self._read(artifact)
        episode, calls = self._emergency(card)
        self._read_agrees_with_the_runtime(read, episode, calls)


if __name__ == '__main__':
    unittest.main()
