"""Independent schedule: cancellation sealing refusal, durable primary, current-state retry."""
import json
from unittest import mock
import psycopg
from packages.spine.notify import send
from packages.spine.tests import db_util
from packages.spine.tests.test_delivery_receipt_matrix import DeliveryReceiptMatrix,T1

class Boundary(DeliveryReceiptMatrix):
 def test_cancellation_transaction_refusal_then_current_state_retry(self):
  observations=[]
  for intervening in ('still-queued','moved-to-sending'):
   card,notice,ref,_=self._notice()
   primary,receipt,_=self._insert(notice,'sms','gateway_accepted',ref=ref)
   sibling,_,_=self._insert(notice,'email','queued',ref=ref)
   before=self._events(card);real_seal=send._seal;faults=[]
   class CancellationRefused(RuntimeError):pass
   def refuse_cancel(cur,tenant,card_id,literal,payload):
    if literal=='delivery.endpoint_suppressed':
     faults.append({'literal':literal,'payload':payload});raise CancellationRefused('fictional cancellation staging refusal')
    return real_seal(cur,tenant,card_id,literal,payload)
   with mock.patch.object(send,'_seal',side_effect=refuse_cancel):
    with self.assertRaises(CancellationRefused):send.record_dlr(self.conn,tenant_id=T1,provider_ref=receipt,status='delivered')
   with psycopg.connect(db_util.DSN,autocommit=True) as reader:
    reader.execute("SELECT set_config('app.tenant_id',%s,false)",(T1,))
    durable=self._row(primary,reader);pending=self._row(sibling,reader);committed=self._events(card,reader)
   self.assertEqual(durable['state'],'carrier_delivered');self.assertEqual(pending['state'],'queued')
   delta=[e for e in committed if e not in before]
   self.assertEqual(len(delta),1);self.assertEqual(delta[0]['literal'],'delivery.state_changed');self.assertEqual(len(faults),1)
   if intervening=='moved-to-sending':
    send._move(self.conn,tenant_id=T1,card_id=card,delivery_id=sibling,expect='queued',to='sending',detail='fictional independent at-wire boundary')
   before_retry=self._events(card);sibling_before=self._row(sibling)
   answers=[]
   send.record_dlr(self.conn,tenant_id=T1,provider_ref=receipt,status='delivered');answers.append('returned')
   after=self._events(card);changed=[e for e in after if e not in before_retry]
   self.assertEqual(self._row(primary),durable)
   if intervening=='still-queued':
    self.assertEqual(self._row(sibling)['state'],'endpoint_suppressed');self.assertEqual(len(changed),1)
    self.assertEqual(changed[0]['literal'],'delivery.endpoint_suppressed');self.assertEqual(changed[0]['payload']['why'],'sibling_delivered')
   else:
    self.assertEqual(self._row(sibling),sibling_before);self.assertEqual(changed,[])
   stable=[self._row(primary),self._row(sibling),self._events(card)]
   send.record_dlr(self.conn,tenant_id=T1,provider_ref=receipt,status='delivered');answers.append('returned')
   self.assertEqual([self._row(primary),self._row(sibling),self._events(card)],stable)
   observations.append(dict(schedule=intervening,injected_refusal=faults,durable_primary=durable,rolled_back_sibling=pending,
                            primary_event_delta=delta,before_retry_sibling=sibling_before,after_sibling=self._row(sibling),
                            retry_event_delta=changed,answers=answers,further_retry_unchanged=True))
  print('INDEPENDENT_BOUNDARY '+json.dumps(observations,sort_keys=True),flush=True)
