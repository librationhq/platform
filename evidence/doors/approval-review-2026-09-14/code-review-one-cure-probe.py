"""Independent privacy-cure verification; fictional isolated worker 24130."""
import base64
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

folder = Path(__file__).parent
spec = importlib.util.spec_from_file_location('earlier_review_probes', folder / 'code-review-one-probe.py')
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
from packages.spine.tests.test_approval_review import fixtures, compose
from packages.spine.notify.draft import assess_and_draft
from packages.spine.store.fold import fold_staging
from packages.spine.store.anchor import checkpoint_card, local_tsa_signer
from packages.spine.tests.test_proof_export import _generate_local_tsa
import psycopg


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True,
                      allow_nan=False).encode('utf-8')


def independent_hash(payload, artifact, digest, opening):
    # Implement the recorded byte contract directly; do not call the maker's
    # opened_commitment or live rendering/digest/key reader to verify it.
    private = {**payload['review_terms'], 'artifact': artifact,
               'snapshot_digest': bytes(digest).hex()}
    return hashlib.sha256(b'libration/approval-review/commitment/v1\0'
                          + bytes(opening) + canonical(private)).hexdigest()


class CureReview(earlier.IndependentApprovalReview):
    def _retained(self, card):
        artifact, digest, opening = self.conn.execute(
            'SELECT artifact,snapshot_digest,review_opening FROM spine.approvals '
            'WHERE tenant_id=%s AND card_id=%s', (fixtures.T1,card)).fetchone()
        payload = self.conn.execute("SELECT payload FROM spine.event_staging WHERE "
                                    "tenant_id=%s AND card_id=%s AND literal='notice.approved'",
                                    (fixtures.T1,card)).fetchone()[0]
        return artifact, digest, opening, payload

    def test_independent_proof_rederives_from_retained_rows(self):
        card, notice = self._drafted()
        self._sign_in()
        review = self._review(notice)
        self.assertEqual(self._approve(notice,review).status_code,200)
        artifact,digest,opening,payload = self._retained(card)
        with patch.dict(os.environ, {'SPINE_SESSION_SECRET':'different-fictional-reviewer-key'}), \
             patch.object(compose,'rendering_artifact',side_effect=AssertionError('live rendering')):
            self.assertEqual(independent_hash(payload,artifact,digest,opening),review['commitment'])
            self.assertEqual(payload['review_commitment'],review['commitment'])
            modified = json.loads(json.dumps(artifact))
            modified['k_threshold'] = modified['k_threshold'] + 1
            self.assertNotEqual(independent_hash(payload,modified,digest,opening),review['commitment'])
            self.assertNotEqual(independent_hash(payload,artifact,digest,b'x'*32),review['commitment'])
        serialized = json.dumps(payload)
        for forbidden in ('opening','snapshot_digest','artifact','rendered_body',bytes(digest).hex(),bytes(opening).hex()):
            self.assertNotIn(forbidden,serialized)

    def test_independent_real_protected_audiences_and_export_secrecy(self):
        safe_keys = {'snapshot_id','recipient_count','criteria_version','template_release',
                     'template_id','template_slots','instruction','rendered_body','link_rule'}
        ordinary_card,ordinary_notice = self._drafted()
        self._sign_in()
        ordinary = self._review(ordinary_notice)
        signed = []
        for count in (1,6):
            target = f'space-cure-independent-{count}'
            self.conn.execute(
                'INSERT INTO spine.graph_nodes (tenant_id,release_id,ontology_release,node_id,'
                'node_type,label,epistemic_class,provenance) VALUES (%s,%s,%s,%s,'
                "'space','Cadwell Commons','asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (fixtures.T1,fixtures.RELEASE,self.ontology,target))
            card = str(self.conn.execute("INSERT INTO spine.cards (tenant_id,base) VALUES (%s,'triaged') "
                                         'RETURNING card_id',(fixtures.T1,)).fetchone()[0])
            references = []
            for i in range(count):
                references.append(str(self.conn.execute(
                    'INSERT INTO spine.declared_dependencies '
                    '(tenant_id,member_ref,target_ref,target_kind,relation,placed_at) '
                    "VALUES (%s,%s,%s,'space','I depend on this entrance',%s) RETURNING dep_id",
                    (fixtures.T1,f'cure-independent-person-{count}-{i}',target,fixtures.NOW)).fetchone()[0]))
            drafted = assess_and_draft(self.conn,tenant_id=fixtures.T1,card_id=card,
                                      entities=[target],owner_ref='ops-lead',now=fixtures.NOW)
            notice = drafted['notice_id']
            reviews = []
            for actor in ('ops-lead','dean-rivera'):
                self.assertEqual(self._sign_in(handle=actor).status_code,200)
                review = self._review(notice)
                reviews.append(review)
                self.assertEqual(set(review),set(ordinary))
                self.assertEqual(set(review['view']),safe_keys)
                self.assertEqual(review['view']['recipient_count'],count)
                for forbidden in ('declared','high_need','criteria_trace','sample',*references):
                    self.assertNotIn(forbidden,json.dumps(review))
            self.assertEqual(reviews[0]['view'],reviews[1]['view'])
            self.assertNotEqual(reviews[0]['commitment'],reviews[1]['commitment'])
            approval = self._approve(notice,reviews[-1])
            self.assertEqual(approval.status_code,200,approval.text)
            artifact,digest,opening,payload = self._retained(card)
            # Establish the actual private facts exist after signing; absence
            # from GET must not be an accidentally empty fixture.
            self.assertTrue(all(t['declared'] and t['high_need'] for t in artifact['criteria_trace']))
            self.assertEqual(sum(t['people'] for t in artifact['criteria_trace']),count)
            self.assertEqual(len(artifact['sample']),0 if count==1 else 5)
            self.assertEqual(independent_hash(payload,artifact,digest,opening),reviews[-1]['commitment'])
            signed.append((card,notice,artifact,digest,opening,payload,reviews,approval.text,references))
        fold_staging(self.conn,tenant_id=fixtures.T1)
        with tempfile.TemporaryDirectory(prefix='independent-cure-tsa-') as tsa:
            _generate_local_tsa(tsa)
            checkpoint_card(self.conn,tenant_id=fixtures.T1,card_id=signed[-1][0],
                            sign=local_tsa_signer(tsa))
        for card,notice,artifact,digest,opening,payload,reviews,approval_text,references in signed:
            exported = self.client.get(f'/api/console/cards/{card}/export')
            self.assertEqual(exported.status_code,200,exported.text)
            notices = self.client.get(f'/api/console/cards/{card}/notices')
            ledger = self.client.get(f'/api/console/cards/{card}/ledger')
            self.assertEqual(notices.status_code,200)
            self.assertEqual(ledger.status_code,200)
            texts = [json.dumps(reviews),approval_text,exported.text,notices.text,ledger.text]
            texts += [base64.b64decode(e['canonical_bytes']).decode('utf-8') for e in exported.json()['events']]
            for text in texts:
                for hidden in ('review_opening','snapshot_digest','"opening"',bytes(opening).hex(),
                               base64.b64encode(opening).decode(),bytes(digest).hex(),
                               base64.b64encode(digest).decode(),*references):
                    self.assertNotIn(hidden,text)
            matching = [e for e in exported.json()['events'] if e['literal']=='notice.approved'
                        and e['payload'].get('notice_id')==notice]
            self.assertEqual(len(matching),1)
            self.assertEqual(independent_hash(matching[0]['payload'],artifact,digest,opening),reviews[-1]['commitment'])
            print(json.dumps({'audience':artifact['recipient_count'],'tested_operators':2,
                              'safe_response_keys':sorted(reviews[-1]['view']),
                              'private_flags_retained':True,'export_opening_and_digest_absent':True,
                              'independent_offline_reconstruction':True}),flush=True)
        self._assert_unsigned(ordinary_card,ordinary_notice)

    def test_independent_opening_length_and_replica_immutability(self):
        card,notice = self._drafted()
        self._sign_in()
        self.assertEqual(self._approve(notice,self._review(notice)).status_code,200)
        for length in (0,31,33,64):
            with self.subTest(length=length),self.assertRaises(psycopg.errors.CheckViolation):
                self.conn.execute(
                    'INSERT INTO spine.approvals (tenant_id,card_id,approver_ref,reason,'
                    'rendering_hash,artifact,snapshot_digest,review_opening) '
                    'SELECT tenant_id,card_id,approver_ref,reason,rendering_hash,artifact,snapshot_digest,%s '
                    'FROM spine.approvals WHERE tenant_id=%s AND card_id=%s',
                    (b'z'*length,fixtures.T1,card))
        with self.conn.transaction():
            self.conn.execute("SET LOCAL session_replication_role='replica'")
            with self.assertRaises(psycopg.Error):
                with self.conn.transaction():
                    self.conn.execute('UPDATE spine.approvals SET review_opening=%s WHERE tenant_id=%s AND card_id=%s',
                                      (b'z'*32,fixtures.T1,card))
        artifact,digest,opening,payload = self._retained(card)
        self.assertEqual(independent_hash(payload,artifact,digest,opening),payload['review_commitment'])


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(CureReview))
    raise SystemExit(not result.wasSuccessful())
