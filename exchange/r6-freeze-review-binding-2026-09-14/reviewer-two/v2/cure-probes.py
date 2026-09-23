"""UUID cure checks in addition to unchanged predecessor reviewer probes."""
import os,json
from pathlib import Path
from unittest.mock import patch
from uuid import UUID,uuid4
from fastapi.testclient import TestClient
from packages.spine.api import console_api
from packages.spine.api.app import app
from reviewer_two_probes import IndependentFreeze
from reviewer_two_uppercase import UppercaseTenant

extra=[]
class CureReview(IndependentFreeze):
    test_valid_uppercase_tenant_final_must_record_after_successful_review=UppercaseTenant.test_valid_uppercase_tenant_final_must_record_after_successful_review
    def test_wrong_episode_uuid_still_rolls_back_both_acts_and_actual_target_receipt_is_exact(self):
        tenant=self._new_campus();spelling=tenant.upper();wrong=uuid4();self.assertNotEqual(UUID(tenant),wrong)
        with patch.dict(os.environ,SPINE_TENANT_ID=spelling):
            self._sign_in()
            for act in ('freeze','lift'):
                review=self._review(act,reason='  Fictional unchanged receipt reason.  ')
                before=self.conn.execute('SELECT frozen,version FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant,)).fetchone()
                before_count=self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes WHERE tenant_id=%s',(tenant,)).fetchone()[0]
                actual=console_api.recorded_episode
                class AlteredEpisodeCursor:
                    def __init__(self,cur):self.cur=cur
                    def execute(self,*a,**kw):return self.cur.execute(*a,**kw)
                    def fetchone(self):return self.cur.fetchone()
                    def fetchall(self):
                        rows=self.cur.fetchall();assert len(rows)==1
                        row=list(rows[0]);row[2]=wrong
                        return [tuple(row)]
                def corrupt(cur,**kwargs):return actual(AlteredEpisodeCursor(cur),**kwargs)
                with TestClient(app,cookies=dict(self.client.cookies),raise_server_exceptions=False) as client,patch.object(console_api,'recorded_episode',corrupt):
                    path='/api/console/send-posture/freeze'+('/lift' if act=='lift' else '')
                    refused=client.post(path,json={'reason':review['proposal']['reason'],'review_commitment':review['commitment']})
                self.assertEqual(refused.status_code,500)
                self.assertEqual(self.conn.execute('SELECT frozen,version FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant,)).fetchone(),before)
                self.assertEqual(self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes WHERE tenant_id=%s',(tenant,)).fetchone()[0],before_count)
                response=self._confirm(review);self.assertEqual(response.status_code,200,response.text)
                result=response.json();episode=result['episode']
                self.assertEqual(episode['tenant_id'],spelling);self.assertEqual(result['target'],review['target'])
                stored=self.conn.execute('SELECT tenant_id,actor_ref,reason,action FROM spine.send_freeze_episodes WHERE episode_id=%s',(episode['episode_id'],)).fetchone()
                self.assertEqual(stored,(UUID(tenant),review['actor']['handle'],review['proposal']['reason'],'frozen' if act=='freeze' else 'unfrozen'))
                self.assertEqual(UUID(episode['tenant_id']),stored[0])
                extra.append({'case':'different-UUID-fault','act':act,'fault_status':500,'actual_rollback':True,'valid_status':200,'exact_reviewed_spelling':True,'actual_stored_uuid_matches':True})

    def test_equivalent_spelling_does_not_silently_rebind_cookie_or_old_review(self):
        tenant=self._new_campus()
        with patch.dict(os.environ,SPINE_TENANT_ID=tenant):
            self._sign_in();review=self._review();old_cookie=dict(self.client.cookies)
        with patch.dict(os.environ,SPINE_TENANT_ID=tenant.upper()):
            with TestClient(app,cookies=old_cookie) as client:
                invalid_cookie=client.post('/api/console/send-posture/freeze',json={'reason':review['proposal']['reason'],'review_commitment':review['commitment']})
            self.assertEqual(invalid_cookie.status_code,401)
            self._sign_in()
            stale=self._confirm(review);self.assertEqual(stale.status_code,409,stale.text)
            self.assertIsNone(self.conn.execute('SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant,)).fetchone())
            fresh=self._review();self.assertNotEqual(fresh['commitment'],review['commitment'])
            self.assertEqual(fresh['actor']['tenant_id'],tenant.upper())
            self.assertEqual(self._confirm(fresh).status_code,200)
            extra.append({'case':'changed-config-spelling','old_cookie':401,'fresh_cookie_old_review':409,'fresh_review':200})
    @classmethod
    def tearDownClass(cls):
        Path(__file__).with_name('cure-observations.json').write_text(json.dumps(extra,indent=2)+'\n')
        super().tearDownClass()
