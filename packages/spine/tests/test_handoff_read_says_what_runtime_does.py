"""Issue 1075 (DD-021, pull request 1120): the read of a standing emergency
handoff says what the next emergency would get.

`GET /api/console/emergency-handoff/artifacts/{artifact_id}` said
`effective_status: "valid"` while the runtime sent every emergency to the
manual path with no automated attempt: after the person who ratified the
artifact was deactivated, after a newer campus graph release was ratified,
and for a human-relay artifact. An operator who checks that the ladder is
armed was told it was; the next person in danger found it was not.

Ways it can fail, each driven below through the public doors (the console
read, the member's report door with its deflection, the worker's beat, the
console's read of the card's handoff):
  F1  the read says `valid` where the runtime makes no automated attempt
      (each reason of the table, one state or more each);
  F2  the read names a reason other than the one the runtime records, or
      is right for one reason and wrong when two hold (the pairs);
  F3  the read says something other than `valid` where the runtime does
      make an attempt (the converse rows: a replaced predecessor in the
      same campus, a newer release, a disabled operator and a disabled
      ratifier in ANOTHER campus, an unrelated disabled operator here);
  F4  an operator RENAMED, not deactivated, is missed (the runtime compares
      handles), for the ratifier and for the owner, and the ratifier
      inactive while the owner is active, and the reverse;
  F5  one artifact's answer is reused for the next read (two artifacts with
      different answers, read one after the other);
  F6  the read answers for an artifact of another campus, or for someone
      without a session (refused exactly as before);
  F7  a code the runtime declares later is silently left out of the read's
      table (the table is read from `pg_constraint`, never retyped);
  F8  the read speaks a sentence, or a field other than the ones named.

States are built by FIXTURE ROW WRITES where the product has no act: an
operator deactivated or renamed (`UPDATE spine.operators`), a newer graph
release (rows in `spine.releases` and `spine.graph_releases`, the recipe of
`test_governed_handoff_races.py`'s C-W16a), a forged second proof stage
(`spine.event_staging`), and an expired artifact (its two validity times
moved back by its own validity, inside one transaction that disables the
artifact table's immutability trigger and enables it ALWAYS again before
the commit). No test sleeps. Fictional campuses, operators and 555-01xx
endpoints only.
"""
import importlib
import json
import re
import unittest
from uuid import uuid4

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh

PASSWORD = 'meridian-sandbox'
RATIFIER = 'dean-rivera'
OWNER = 'fictional-ops-lead'
READER = 'fictional-desk-reader'
BYSTANDER = 'fictional-other-seat'
#: The loader's own refusal codes for a proof that is not sealed
#: (`handoff.load_authority`), the two rows the CHECK does not declare.
PROOF_CODES = ('artifact_proof_pending', 'artifact_proof_refused')

THE_ARTIFACTS = 'the artifact'
#: DECISION 5's table: every `manual_reason` the CHECK `eh_episode_shape`
#: declares, plus the loader's two proof codes. A row is either the
#: artifact's (the read names it; the value is the `effective_status` the
#: read gives in that state) or not the artifact's (the value says why the
#: read is silent about it).
TABLE = {
    'artifact_revoked': (THE_ARTIFACTS, 'revoked'),
    'artifact_expired': (THE_ARTIFACTS, 'expired'),
    'owner_unavailable': (THE_ARTIFACTS, 'owner_unavailable'),
    'shadow_relay': (THE_ARTIFACTS, 'shadow_relay'),
    'release_changed': (THE_ARTIFACTS, 'release_changed'),
    'artifact_proof_pending': (THE_ARTIFACTS, 'artifact_proof_pending'),
    'artifact_proof_refused': (THE_ARTIFACTS, 'artifact_proof_refused'),
    'artifact_missing': (None, 'the campus has no head; a read names an artifact that exists'),
    'source_incompatible': (None, "the report's callback, not the artifact"),
    'no_compatible_predecessor': (None, "the report's callback, not the artifact"),
    'ambiguous_predecessor': (None, "the report's callback, not the artifact"),
    'quarantined_predecessor': (None, "the report's callback, not the artifact"),
    'unsupported_occurrence': (None, "the report's callback, not the artifact"),
    'predecessor_changed': (None, "the report's callback, not the artifact"),
    'adapter_missing': (None, "the backend's seam, not the artifact"),
    'backend_unavailable': (None, "the backend's seam, not the artifact"),
    'backend_conflict': (None, "the backend's answer, not the artifact"),
    'outcome_unknown': (None, "the backend's answer, not the artifact"),
    'ladder_exhausted': (None, "an episode's own ladder, after its attempts"),
    'clock_uncertain': (None, "the database's clock under one episode"),
}


def declared_manual_reasons(conn):
    """The `manual_reason` codes the CHECK `eh_episode_shape` declares, read
    from the database (never retyped)."""
    definition = conn.execute(
        "SELECT pg_get_constraintdef(c.oid) FROM pg_constraint c WHERE c.conname='eh_episode_shape' "
        "AND c.conrelid='spine.emergency_handoffs'::regclass").fetchone()[0]
    found = re.search(r"manual_reason = ANY \(ARRAY\[([^\]]*)\]\)", definition)
    assert found, definition
    codes = re.findall(r"'([^']+)'::text", found.group(1))
    assert codes, definition
    return codes


class HandoffReadSaysWhatTheRuntimeDoes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)

    _second_tenant = gh.GovernedHandoffCutBRemaining._second_tenant

    # ── fixtures ────────────────────────────────────────────────────────
    def _campus(self):
        """A fresh fictional campus: the seed graph, its ratifier, a distinct
        owner, a reader and a bystander seat, all active."""
        campus = self._second_tenant()
        for handle in (OWNER, READER, BYSTANDER):
            self.assertEqual(self.conn.execute(
                'INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,active) '
                "SELECT %s,%s,'Fictional Seat',password_hash,true FROM spine.operators "
                'WHERE tenant_id=%s AND handle=%s', (campus, handle, campus, RATIFIER)).rowcount, 1)
        return campus

    def _login(self, handle):
        self.client.cookies.clear()
        response = self.client.post('/api/console/session/login',
                                    json={'handle': handle, 'password': PASSWORD})
        self.assertEqual(response.status_code, 200, response.text)

    def _ratify(self, *, mode='fake_auto', fold=True):
        self._login(RATIFIER)
        body = {**gh.handoff_body(self), 'owner_handle': OWNER, 'mode': mode,
                'contacts': [dict(gh.CUTC_DESK)]}
        response = self.client.post('/api/console/emergency-handoff/artifacts', json=body)
        self.assertEqual(response.status_code, 201, response.text)
        if fold:
            gh.handoff_fold(self)
        return response.json()['artifact_id']

    def _read(self, artifact_id):
        self._login(READER)
        response = self.client.get('/api/console/emergency-handoff/artifacts/' + artifact_id)
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def _expected(self, artifact_id, *, effective, reason, proof):
        """The whole read, built from the stored rows (not from the read)."""
        row = self.conn.execute('SELECT to_jsonb(a) FROM spine.emergency_handoff_artifacts a '
                                'WHERE tenant_id=%s AND artifact_id=%s',
                                (db_util.TENANT, artifact_id)).fetchone()[0]
        rev = self.conn.execute('SELECT to_jsonb(r) FROM spine.emergency_handoff_revocations r '
                                'WHERE tenant_id=%s AND artifact_id=%s',
                                (db_util.TENANT, artifact_id)).fetchone()
        revocation = None if rev is None else {
            'by': rev[0]['revoked_by'], 'reason': rev[0]['reason'], 'at': rev[0]['revoked_at'],
            'replacement_artifact_id': rev[0]['replacement_artifact_id']}
        names = ('artifact_id', 'request_id', 'mode', 'revision', 'artifact_sha256', 'ratified_by',
                 'owner_handle', 'valid_from', 'expires_at', 'settings_version',
                 'replaces_artifact_id', 'graph_release_ref')
        return {**{k: row[k] for k in names}, 'class': 'emergency_handoff', 'simulation': True,
                'contacts': row['artifact_snapshot']['contacts'],
                'template_text': ('Fictional emergency handoff for card {card_id}; report {report_id}. '
                                  'Use the campus manual safety protocol.'),
                'slot_types': {'card_id': 'uuid', 'report_id': 'uuid'},
                'revocation': revocation, 'effective_status': effective,
                'proof_status': proof, 'runtime_reason': reason}

    def _emergency(self, card, *, beats=1):
        """The runtime's answer, from the receiving side: the worker's beats
        with the enrolled fake, then the console's read of the card's
        handoff and the fake's own store."""
        path, fake = gh.cutc_fake(self)
        for n in range(beats):
            gh.cutc_beat(self, fake, f'fictional-read-1075-{n}')
        self._login(READER)
        response = self.client.get('/api/console/cards/' + card + '/emergency-handoff')
        self.assertEqual(response.status_code, 200, response.text)
        episode = response.json()['episode']
        self.assertIsNotNone(episode, response.text)
        return episode, gh.cutc_store(path, db_util.TENANT)[1]

    # The fixture row writes (no product act makes these states).
    def _deactivate(self, handle):
        self.assertEqual(self.conn.execute('UPDATE spine.operators SET active=false WHERE tenant_id=%s '
                                           'AND handle=%s', (db_util.TENANT, handle)).rowcount, 1)

    def _rename(self, handle):
        self.assertEqual(self.conn.execute("UPDATE spine.operators SET handle=handle||'-renamed' "
                                           'WHERE tenant_id=%s AND handle=%s',
                                           (db_util.TENANT, handle)).rowcount, 1)

    def _newer_release(self, campus=None):
        campus = campus or db_util.TENANT
        ref = 'fictional-graph-' + uuid4().hex[:12]
        self.conn.execute("INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) "
                          "SELECT %s,'graph','fictional-graph-fixture',max(ratified_at)+1,%s "
                          "FROM spine.releases WHERE kind='graph'",
                          (ref, 'Fixture for issue 1075: a newer fictional graph release.'))
        self.assertEqual(self.conn.execute(
            'INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) '
            'SELECT tenant_id,%s,ontology_release,compiled_from FROM spine.graph_releases '
            'WHERE tenant_id=%s ORDER BY release_id LIMIT 1', (ref, campus)).rowcount, 1)

    def _expire(self, artifact_id):
        with self.conn.transaction():
            self.conn.execute('ALTER TABLE spine.emergency_handoff_artifacts '
                              'DISABLE TRIGGER eh_artifact_immutable')
            self.assertEqual(self.conn.execute(
                "UPDATE spine.emergency_handoff_artifacts "
                "SET valid_from=valid_from-interval '604800 seconds',"
                "expires_at=expires_at-interval '604800 seconds',"
                "artifact_snapshot=artifact_snapshot||jsonb_build_object("
                "'valid_from',spine.eh_time(valid_from-interval '604800 seconds'),"
                "'expires_at',spine.eh_time(expires_at-interval '604800 seconds')) "
                "WHERE tenant_id=%s AND artifact_id=%s",
                (db_util.TENANT, artifact_id)).rowcount, 1)
            proof = self.conn.execute(
                "UPDATE spine.emergency_handoff_artifacts "
                "SET artifact_canonical_hex=encode(convert_to(spine.eh_canonical(artifact_snapshot),'UTF8'),'hex'),"
                "artifact_sha256=spine.eh_sha(artifact_snapshot),"
                "ratification_proof=ratification_proof||jsonb_build_object("
                "'artifact_sha256',spine.eh_sha(artifact_snapshot),"
                "'valid_from',artifact_snapshot->>'valid_from',"
                "'expires_at',artifact_snapshot->>'expires_at') "
                "WHERE tenant_id=%s AND artifact_id=%s RETURNING ratification_proof",
                (db_util.TENANT, artifact_id)).fetchone()[0]
            self.conn.execute('ALTER TABLE spine.emergency_handoff_artifacts '
                              'ENABLE ALWAYS TRIGGER eh_artifact_immutable')
            proof_json = json.dumps(proof)
            self.conn.execute('ALTER TABLE spine.event_staging DISABLE TRIGGER eh_staging_guard')
            self.conn.execute('ALTER TABLE spine.event_staging DISABLE TRIGGER staging_rows_are_kept')
            self.assertEqual(self.conn.execute(
                "UPDATE spine.event_staging SET payload=%s::jsonb "
                "WHERE tenant_id=%s AND literal='emergency_handoff.artifact_ratified' "
                "AND payload->>'artifact_id'=%s",
                (proof_json, db_util.TENANT, artifact_id)).rowcount, 1)
            self.conn.execute('ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER eh_staging_guard')
            self.conn.execute('ALTER TABLE spine.event_staging ENABLE ALWAYS TRIGGER staging_rows_are_kept')
            self.conn.execute('ALTER TABLE spine.events DISABLE TRIGGER events_insert_only')
            self.conn.execute(
                "UPDATE spine.events e SET payload=(%s::jsonb-'_actor'),"
                "canonical_bytes=convert_to(spine.eh_canonical(jsonb_build_object("
                "'tenant_id',e.tenant_id,'seq',e.seq,'card_id',e.card_id,'literal',e.literal,"
                "'actor',jsonb_build_object('type',e.actor_type,'ref',e.actor_ref),"
                "'payload',(%s::jsonb-'_actor'))),'UTF8') "
                "WHERE tenant_id=%s AND literal='emergency_handoff.artifact_ratified' "
                "AND payload->>'artifact_id'=%s",
                (proof_json, proof_json, db_util.TENANT, artifact_id))
            self.conn.execute(
                "UPDATE spine.events e SET row_hash=public.digest("
                "coalesce(e.prev_hash,''::bytea)||e.canonical_bytes,'sha256') "
                "WHERE tenant_id=%s AND literal='emergency_handoff.artifact_ratified' "
                "AND payload->>'artifact_id'=%s",
                (db_util.TENANT, artifact_id))
            self.conn.execute('ALTER TABLE spine.events ENABLE ALWAYS TRIGGER events_insert_only')

    def _revoke(self, artifact_id):
        self._login(RATIFIER)
        response = self.client.post('/api/console/emergency-handoff/artifacts/' + artifact_id + '/revoke',
                                    json={'request_id': str(uuid4()),
                                          'reason': 'Fictional standing authority withdrawn.'})
        self.assertEqual(response.status_code, 200, response.text)

    def _forge_second_proof(self, artifact_id):
        # 0161 (#2177) blocks duplicate/forged staging inserts; exercise the
        # refused-proof state via a quarantine entry referencing the staged row.
        sid, payload = self.conn.execute(
            "SELECT staging_id, payload FROM spine.event_staging "
            "WHERE tenant_id=%s AND literal='emergency_handoff.artifact_ratified' "
            "AND payload->>'artifact_id'=%s",
            (db_util.TENANT, artifact_id)).fetchone()
        self.conn.execute(
            "INSERT INTO spine.staging_quarantine(tenant_id, staging_row, reason) "
            "VALUES(%s, %s::jsonb, 'fictional-quarantined-proof')",
            (db_util.TENANT, json.dumps({
                'staging_id': str(sid),
                'literal': 'emergency_handoff.artifact_ratified',
                'payload': payload,
            })))

    # ── the states, by row of the table ─────────────────────────────────
    # (name, the code the runtime gives, the read's effective_status, the
    #  read's proof_status, mode, fold the proof?, fixture acts)
    STATES = {
        'artifact_revoked': [
            ('revoked by a named human', 'artifact_revoked', 'revoked', 'sealed', 'fake_auto', True,
             lambda s, a: s._revoke(a)),
        ],
        'artifact_expired': [
            ('past its expiry', 'artifact_expired', 'expired', 'sealed', 'fake_auto', True,
             lambda s, a: s._expire(a)),
        ],
        'owner_unavailable': [
            ('the ratifier deactivated, the owner active (the issue\'s case A)', 'owner_unavailable',
             'owner_unavailable', 'sealed', 'fake_auto', True, lambda s, a: s._deactivate(RATIFIER)),
            ('the owner deactivated, the ratifier active', 'owner_unavailable',
             'owner_unavailable', 'sealed', 'fake_auto', True, lambda s, a: s._deactivate(OWNER)),
            ('the ratifier renamed, still active', 'owner_unavailable',
             'owner_unavailable', 'sealed', 'fake_auto', True, lambda s, a: s._rename(RATIFIER)),
            ('the owner renamed, still active', 'owner_unavailable',
             'owner_unavailable', 'sealed', 'fake_auto', True, lambda s, a: s._rename(OWNER)),
        ],
        'shadow_relay': [
            ('a human-relay artifact', 'shadow_relay', 'shadow_relay', 'sealed', 'human_relay', True,
             lambda s, a: None),
        ],
        'release_changed': [
            ('a newer campus graph release (the issue\'s case B)', 'release_changed',
             'release_changed', 'sealed', 'fake_auto', True, lambda s, a: s._newer_release()),
        ],
        'artifact_proof_pending': [
            ('its proof staged, not yet folded', 'artifact_proof_pending',
             'artifact_proof_pending', 'pending', 'fake_auto', False, lambda s, a: None),
        ],
        'artifact_proof_refused': [
            ('a forged second proof stage', 'artifact_proof_refused',
             'artifact_proof_refused', 'refused', 'fake_auto', True,
             lambda s, a: s._forge_second_proof(a)),
        ],
    }

    #: Two reasons at once: the runtime's order, found by driving each pair.
    PAIRS = [
        ('revoked and expired', 'artifact_revoked', 'revoked', 'sealed', 'fake_auto', True,
         lambda s, a: (s._revoke(a), s._expire(a))),
        ('expired and the ratifier deactivated', 'artifact_expired', 'expired', 'sealed',
         'fake_auto', True, lambda s, a: (s._expire(a), s._deactivate(RATIFIER))),
        ('the owner deactivated and human relay', 'owner_unavailable', 'owner_unavailable', 'sealed',
         'human_relay', True, lambda s, a: s._deactivate(OWNER)),
        ('human relay and a newer release', 'shadow_relay', 'shadow_relay', 'sealed',
         'human_relay', True, lambda s, a: s._newer_release()),
        ('a newer release and the proof pending', 'release_changed', 'release_changed', 'pending',
         'fake_auto', False, lambda s, a: s._newer_release()),
        ('a newer release and the proof refused', 'release_changed', 'release_changed', 'refused',
         'fake_auto', True, lambda s, a: (s._forge_second_proof(a), s._newer_release())),
        ('the ratifier renamed and the proof pending', 'owner_unavailable', 'owner_unavailable',
         'pending', 'fake_auto', False, lambda s, a: s._rename(RATIFIER)),
        ('human relay and the proof pending', 'shadow_relay', 'shadow_relay', 'pending',
         'human_relay', False, lambda s, a: None),
    ]

    def _drive(self, name, code, effective, proof, mode, fold, act):
        """One state on a fresh campus: a member's emergency is rendered and
        folded first, the artifact ratified, the fixture applied, the read
        asserted whole, then the runtime asked through the beat."""
        campus = self._campus()
        with gh.cutc_on(self, campus), self.subTest(state=name):
            _, card = gh.cutc_card(self)
            artifact = self._ratify(mode=mode, fold=fold)
            act(self, artifact)
            read = self._read(artifact)
            self.assertEqual(read, self._expected(artifact, effective=effective, reason=code,
                                                  proof=proof), name)
            # One beat: its handoff organ runs before its fold, so a pending
            # proof is still pending when her episode is discovered.
            episode, calls = self._emergency(card)
            self.assertEqual(episode['attempts'], [], name)
            self.assertEqual(calls, {}, name)
            if code in PROOF_CODES:
                # What the runtime does while it waits, as on main: the
                # episode waits for the proof, with no reason recorded.
                self.assertEqual((episode['phase'], episode['manual_reason']),
                                 ('waiting_proof', None), name)
            else:
                self.assertEqual((episode['phase'], episode['manual_reason']),
                                 ('manual_required', code), name)

    # ── the table ───────────────────────────────────────────────────────
    def test_the_table_decides_every_reason_the_runtime_declares(self):
        """F7: every declared code has a decided row, and no row names a
        code the runtime does not declare; every row of the artifact's has
        at least one state driven below."""
        declared = declared_manual_reasons(self.conn)
        self.assertEqual(len(declared), len(set(declared)))
        self.assertEqual(sorted(TABLE), sorted(set(declared) | set(PROOF_CODES)))
        mine = sorted(code for code, (owner, _) in TABLE.items() if owner == THE_ARTIFACTS)
        self.assertEqual(sorted(self.STATES), mine)
        for code, states in self.STATES.items():
            self.assertTrue(states, code)
            for state in states:
                self.assertEqual((state[1], state[2]), (code, TABLE[code][1]), state[0])
        for code, (owner, why) in TABLE.items():
            if owner != THE_ARTIFACTS:
                self.assertIsNone(owner, code)
                self.assertTrue(why, code)

    def test_each_reason_of_the_artifact_is_read_as_the_runtime_gives_it(self):
        """F1, F4: for every row of the artifact's, each of its states: the
        read is not `valid` and names the runtime's code, and an emergency
        gets no automated attempt and that same reason."""
        for code in sorted(self.STATES):
            for state in self.STATES[code]:
                self._drive(*state)

    def test_two_reasons_at_once_are_read_in_the_runtimes_order(self):
        """F2: each pair, driven; the read names the one the runtime gives."""
        for pair in self.PAIRS:
            self._drive(*pair)

    # ── the converse ────────────────────────────────────────────────────
    def test_an_armed_artifact_reads_valid_and_the_emergency_gets_an_attempt(self):
        """F3, F5: a replaced predecessor in the same campus (revoked, read
        first), the head read next (valid); another campus with a newer
        release, its ratifier and owner deactivated; an unrelated disabled
        seat here. The emergency gets its automated attempt."""
        campus = self._campus()
        other = self._campus()
        with gh.cutc_on(self, other):
            other_artifact = self._ratify()
        with gh.cutc_on(self, campus):
            _, card = gh.cutc_card(self)
            first = self._ratify()
            head = self._ratify()
            self._deactivate(BYSTANDER)
        with gh.cutc_on(self, other):
            self._newer_release()
            self._deactivate(RATIFIER)
            self._deactivate(OWNER)
        with gh.cutc_on(self, campus):
            self.assertEqual(self._read(first), self._expected(
                first, effective='revoked', reason='artifact_revoked', proof='sealed'))
            self.assertEqual(self._read(head), self._expected(
                head, effective='valid', reason=None, proof='sealed'))
            episode, calls = self._emergency(card)
            self.assertEqual([(a['contact_index'], a['outcome']) for a in episode['attempts']],
                             [(0, 'accepted')])
            self.assertEqual(episode['artifact_id'], head)
            self.assertEqual(calls, {'accepted': 1})
        with gh.cutc_on(self, other):
            self.assertEqual(self._read(other_artifact), self._expected(
                other_artifact, effective='owner_unavailable', reason='owner_unavailable',
                proof='sealed'))

    # ── refused as before ───────────────────────────────────────────────
    def test_another_campus_and_no_session_are_refused_as_before(self):
        """F6: an artifact of another campus is `not_found`; no session and a
        deactivated reader's session are 401; nothing is read."""
        campus = self._campus()
        other = self._campus()
        with gh.cutc_on(self, other):
            foreign = self._ratify()
        with gh.cutc_on(self, campus):
            self._login(READER)
            response = self.client.get('/api/console/emergency-handoff/artifacts/' + foreign)
            self.assertEqual((response.status_code, response.json()), (404, {'detail': {
                'code': 'not_found', 'message': 'No handoff record is available.'}}))
            self._deactivate(READER)
            response = self.client.get('/api/console/emergency-handoff/artifacts/' + foreign)
            self.assertEqual(response.status_code, 401, response.text)
            self.client.cookies.clear()
            response = self.client.get('/api/console/emergency-handoff/artifacts/' + foreign)
            self.assertEqual(response.status_code, 401, response.text)
        with gh.cutc_on(self, other):
            self.assertEqual(self._read(foreign), self._expected(
                foreign, effective='valid', reason=None, proof='sealed'))


if __name__ == '__main__':
    unittest.main()
