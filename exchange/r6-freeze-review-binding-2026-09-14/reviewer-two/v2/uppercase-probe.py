"""Independent reproduction after root disclosed an uppercase tenant failure."""
import os,unittest,json
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from packages.spine.api.app import app
from packages.spine.tests.test_freeze_review import FreezeReview

class UppercaseTenant(unittest.TestCase):
    setUpClass=classmethod(FreezeReview.setUpClass.__func__)
    tearDownClass=classmethod(FreezeReview.tearDownClass.__func__)
    setUp=FreezeReview.setUp
    _switch=FreezeReview._switch
    _sign_in=FreezeReview._sign_in
    _new_campus=FreezeReview._new_campus
    def test_valid_uppercase_tenant_final_must_record_after_successful_review(self):
        tenant=self._new_campus();upper=tenant.upper();self.assertNotEqual(tenant,upper)
        with patch.dict(os.environ,SPINE_TENANT_ID=upper):
            self.assertEqual(self._sign_in().status_code,200)
            with TestClient(app,cookies=dict(self.client.cookies),raise_server_exceptions=False) as client:
                review_response=client.post('/api/console/send-posture/freeze-review',json={'reason':'Fictional uppercase tenant qualification.'})
                self.assertEqual(review_response.status_code,200,review_response.text)
                review=review_response.json()
                response=client.post('/api/console/send-posture/freeze',json={'reason':review['proposal']['reason'],'review_commitment':review['commitment']})
            row=self.conn.execute('SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id=%s',(tenant,)).fetchone()
            count=self.conn.execute('SELECT count(*) FROM spine.send_freeze_episodes WHERE tenant_id=%s',(tenant,)).fetchone()[0]
            Path(__file__).with_name('uppercase-observation.json').write_text(json.dumps({'configured':upper,'prepared_target':review['target']['tenant_id'],'review_status':review_response.status_code,'final_status':response.status_code,'final_body':response.text,'row_after':row,'episode_count_after':count},indent=2)+'\n')
            self.assertEqual(response.status_code,200,response.text)
