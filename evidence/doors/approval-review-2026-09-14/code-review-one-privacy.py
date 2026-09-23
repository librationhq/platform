"""Independent, fictional reproduction of the new restricted-flag read."""
import json
import sys
import unittest
sys.path.insert(0, '/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform')
from packages.spine.tests.test_approval_review import ApprovalReview, fixtures
from packages.spine.notify.draft import assess_and_draft

class PrivacyProbe(ApprovalReview):
    def test_new_read_discloses_declaration_flags_without_a_role_grant(self):
        for count in (1, 6):
            with self.subTest(count=count):
                target = f'space-private-review-{count}'
                self.conn.execute(
                    'INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, node_id, '
                    'node_type, label, epistemic_class, provenance) VALUES (%s,%s,%s,%s,'
                    "'space','Cadwell Commons','asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                    (fixtures.T1, fixtures.RELEASE, self.ontology, target))
                card = self.conn.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s,'triaged') "
                                         'RETURNING card_id', (fixtures.T1,)).fetchone()[0]
                for i in range(count):
                    self.conn.execute(
                        'INSERT INTO spine.declared_dependencies '
                        '(tenant_id,member_ref,target_ref,target_kind,relation,placed_at) '
                        "VALUES (%s,%s,%s,'space','I depend on this entrance',%s)",
                        (fixtures.T1, f'privacy-review-{count}-{i}', target, fixtures.NOW))
                drafted = assess_and_draft(self.conn, tenant_id=fixtures.T1, card_id=str(card),
                                          entities=[target], owner_ref='ops-lead', now=fixtures.NOW)
                notice = drafted['notice_id']
                for actor in ('ops-lead', 'dean-rivera'):
                    self.assertEqual(self._sign_in(handle=actor).status_code, 200)
                    response = self.client.get(f'/api/console/notices/{notice}/approval-review')
                    self.assertEqual(response.status_code, 200, response.text)
                    artifact = response.json()['artifact']
                    self.assertEqual(artifact['recipient_count'], count)
                    self.assertEqual(artifact['criteria_trace'][0]['people'], count)
                    self.assertTrue(artifact['criteria_trace'][0]['declared'])
                    self.assertTrue(artifact['criteria_trace'][0]['high_need'])
                    print(json.dumps({'fixture_audience_count': count, 'operator': actor,
                                      'http_status': response.status_code,
                                      'criteria_trace': artifact['criteria_trace'],
                                      'sample_count': len(artifact['sample']),
                                      'sample_suppressed': artifact['sample_suppressed']}), flush=True)
                public = self.client.get(f'/api/console/cards/{card}/notices')
                self.assertNotIn('criteria_trace', public.text)
                self.assertNotIn('high_need', public.text)

suite = unittest.TestSuite([PrivacyProbe('test_new_read_discloses_declaration_flags_without_a_role_grant')])
result = unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(not result.wasSuccessful())
