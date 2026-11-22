"""Facts-only late disposition read, through the witnessed console.
Fixtures establish starting rows; subsequent discharge, endings and work orders
use their real stores. No provider, terminal performer or AC-1 claim.
"""
import json
import os
import unittest
import uuid
from datetime import datetime, timezone

import psycopg
from fastapi.testclient import TestClient

from packages.spine.api.app import app
from packages.spine.tests import db_util
from packages.spine.workorder.store import (OwnStore, close_work_order,
                                            draft_work_order)

T = db_util.TENANT


class DispositionPreflight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ['SPINE_DATABASE_URL'] = db_util.DSN
        os.environ['SPINE_TENANT_ID'] = T
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        with cls.conn.cursor() as c:
            c.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))

    def setUp(self):
        self.client.cookies.clear()
        r = self.client.post('/api/console/session/login', json={
            'handle': 'dean-rivera', 'password': 'meridian-sandbox'})
        self.assertEqual(r.status_code, 200, r.text)

    def card(self, base='active'):
        with self.conn.cursor() as c:
            c.execute("INSERT INTO spine.cards (tenant_id,base) VALUES (%s,%s) RETURNING card_id", (T,base))
            return str(c.fetchone()[0])

    def audience(self, card, idx):
        with self.conn.cursor() as c:
            c.execute('INSERT INTO spine.audiences (tenant_id,card_id,audience_idx) VALUES (%s,%s,%s)', (T,card,idx))

    def notice(self, card, idx, state='draft'):
        with self.conn.cursor() as c:
            c.execute("INSERT INTO spine.approvals (tenant_id,card_id,approver_ref,reason,rendering_hash,artifact) VALUES (%s,%s,'dean-rivera','fictional inspection','\\x00'::bytea,'{}') RETURNING approval_id", (T,card))
            approval = c.fetchone()[0]
            c.execute("INSERT INTO spine.notices (tenant_id,card_id,audience_idx,state,owner_ref,approval_id,expiry) VALUES (%s,%s,%s,%s,'facilities-day',%s,now()+interval '2 days') RETURNING notice_id", (T,card,idx,state,approval))
            return str(c.fetchone()[0])

    def read(self, card):
        r = self.client.get(f'/api/console/cards/{card}/late-disposition')
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def test_disposed_drafts_leave_the_audience_owed(self):
        card = self.card()
        self.audience(card,0)
        for ending in ('withdraw','reject'):
            n = self.notice(card,0,'approved' if ending == 'withdraw' else 'pending_approval')
            r = self.client.post(f'/api/console/notices/{n}/{ending}', json={'reason':'fictional draft ended'})
            self.assertEqual(r.status_code,200,r.text)
        facts = self.read(card)
        self.assertEqual(facts['holds']['unserved'], [{'audience_idx':0,'status':'unserved'}])
        self.assertEqual({n['state'] for n in facts['audiences'][0]['notices']}, {'withdrawn','rejected'})
        self.assertEqual(facts['audiences'][0]['dispatch_class'],'no_dispatch_recorded')
        self.assertEqual(facts['capabilities']['finalizer'],'unavailable')
        r = self.client.post(f'/api/console/cards/{card}/not-campus',json={'reason':'fictional scope review'})
        self.assertEqual(r.status_code,409,r.text)

    def test_served_history_still_needs_a_final_update(self):
        card = self.card()
        self.audience(card,0)
        n = self.notice(card,0,'notice_active')
        # A fixture already in flight, then its real human ending. This does
        # not claim this test drove a provider dispatch.
        r = self.client.post(f'/api/console/notices/{n}/resolve',json={'reason':'old guidance ended'})
        self.assertEqual(r.status_code,200,r.text)
        newer = self.notice(card,0)
        with self.conn.cursor() as c:
            for state in ('dispatched','outcome_ambiguous','endpoint_suppressed'):
                c.execute("INSERT INTO spine.delivery_projections (tenant_id,notice_id,recipient_ref,channel,state) VALUES (%s,%s,%s,'email',%s)",(T,n,'fictional-'+state,state))
        facts = self.read(card)['audiences'][0]
        self.assertEqual(facts['status'],'served')
        self.assertEqual(facts['dispatch_class'],'lifecycle_dispatched')
        self.assertEqual(facts['final_update'],'unavailable')
        self.assertEqual({x['notice_id'] for x in facts['notices']},{n,newer})
        old=next(x for x in facts['notices'] if x['notice_id']==n)
        self.assertEqual({d['state'] for d in old['deliveries']},{'dispatched','outcome_ambiguous','endpoint_suppressed'})
        self.assertTrue(all(d['count']==1 for d in old['deliveries']))
        self.assertNotIn('recipient_ref',str(facts))

    def test_named_discharge_and_all_work_order_generations(self):
        card = self.card()
        self.audience(card,0)
        r = self.client.post(f'/api/console/cards/{card}/audiences/0/discharge',json={'reason':'fictional obligation released'})
        self.assertEqual(r.status_code,200,r.text)
        wo1,_ = draft_work_order(self.conn,tenant_id=T,card_id=card,port=OwnStore(self.conn,T))
        close_work_order(self.conn,tenant_id=T,wo_id=wo1,cause='released',actor_ref='dean-rivera')
        wo2,_ = draft_work_order(self.conn,tenant_id=T,card_id=card,port=OwnStore(self.conn,T))
        # A different witnessed human reads the existing discharge. Nothing
        # adopts or rewrites the first operator's act.
        with self.conn.cursor() as c:
            c.execute("INSERT INTO spine.operators (tenant_id,handle,display_name,password_hash) VALUES (%s,'reviewer-two','Reviewer Two',crypt('meridian-sandbox',gen_salt('bf')))",(T,))
        self.client.cookies.clear()
        r=self.client.post('/api/console/session/login',json={'handle':'reviewer-two','password':'meridian-sandbox'})
        self.assertEqual(r.status_code,200,r.text)
        facts = self.read(card)
        a = facts['audiences'][0]
        self.assertEqual(a['discharged_by'],'dean-rivera')
        self.assertTrue(a['discharge_reason_recorded'])
        self.assertEqual(facts['capabilities']['same_human_evaluation'],'not_evaluated')
        self.assertEqual({w['wo_id'] for w in facts['work_orders']},{wo1,wo2})
        self.assertEqual(facts['work_orders'][0]['local_close_causes'],['released'])
        self.assertTrue(all(w['foreign_provenance']=='unknown' for w in facts['work_orders']))

    def test_last_inch_claim_is_not_a_receipt_and_each_read_only_logs_access(self):
        card=self.card()
        self.audience(card,0)
        n=self.notice(card,0)
        with self.conn.cursor() as c:
            ids=[]
            for person in ('fictional-a','fictional-b'):
                c.execute("INSERT INTO spine.restore_reach_tasks (tenant_id,notice_id,member_ref,reason,high_need) VALUES (%s,%s,%s,'unreached_timeout',true) RETURNING task_id",(T,n,person))
                ids.append(str(c.fetchone()[0]))
        r=self.client.post(f'/api/console/escalations/{ids[1]}/resolve',json={'reason':'fictional human walk'})
        self.assertEqual(r.status_code,200,r.text)
        subjects = {"card": [card], "notice": [n], "task": sorted(ids)}
        facts = self.read_with_audit(card, subjects)
        self.assertEqual(facts, self.read_with_audit(card, subjects))
        self.assertEqual(len(facts['last_inch']),2)
        self.assertTrue(all(t['high_need'] for t in facts['last_inch']))
        resolved=[t for t in facts['last_inch'] if t['resolved_at']]
        self.assertEqual(resolved[0]['resolved_by'],'dean-rivera')
        self.assertEqual(resolved[0]['evidence'],'human_claim')
        self.assertNotIn('fictional-a',str(facts))
        self.assertNotIn('member_ref',str(facts))
        self.assertEqual(facts['capabilities']['acceptance_transfer'],'unavailable')

    def test_the_reporters_status_opens_only_through_her_receipt(self):
        # Ordinary intake, then starting fixtures: the existing verdict-error
        # return, then a routed card, then one turned away. This is a reader
        # regression, not proof of the return performer. MB-1 (ruling 144;
        # maker 4766): her status opens at her receipt's door and says each
        # state whole; her report id opens nothing there.
        r=self.client.post('/api/reports',json={'content_text':'The fictional path light is out.'})
        self.assertEqual(r.status_code,200,r.text)
        receipt=r.json().get('receipt')
        self.assertIsNotNone(receipt,"the web receipt carries no key to her report's status")
        from packages.spine import ride_back
        from packages.spine.api import receipt_door as door
        from packages.spine.tests.test_journey_1_member_reports import _page_headers,_page_html,_page_texts
        import importlib
        api=importlib.import_module('packages.spine.api.app')
        card=r.json()['card_id']
        report=r.json()['report_id']
        page=lambda *said:[ride_back.SAFETY,door.TITLE,*said,ride_back.DRAFT_MARK]  # noqa: E731
        drafted=lambda words:f'{words} {door.NOT_SEATED}'  # noqa: E731
        private=drafted(door.ANYONE_WITH_THE_LINK)
        def status(path=f'/r/{receipt}'):
            got=self.client.get(path)
            # MB-1 round 2 (door 5088's A4): byte for byte the page its words
            # make, and its own headers only.
            self.assertEqual(got.text,_page_html(_page_texts(got.text)),"her status page carries bytes beyond its words")
            self.assertEqual(sorted(got.headers.multi_items()),_page_headers(api,got.text),"her status page carries a header beyond its own")
            return got.status_code,_page_texts(got.text)
        with self.conn.cursor() as c:
            c.execute("UPDATE spine.cards SET base='triaged' WHERE card_id=%s",(card,))
            c.execute("INSERT INTO spine.event_staging (tenant_id,card_id,literal,payload) VALUES (%s,%s,'card.reterminalized',%s)",(T,card,'{"verdict_error":true}'))
        self.assertEqual(status(),(200,page(door.REENTERED_TRIAGE,private)))
        self.read(card)
        self.assertEqual(status(),(200,page(door.REENTERED_TRIAGE,private)))
        with self.conn.cursor() as c:
            c.execute("UPDATE spine.cards SET base='active',resolve='owner_assigned' WHERE card_id=%s",(card,))
        self.read(card)
        self.assertEqual(status(),(200,page(drafted(door.DRAFTS['routed']),drafted(door.NO_NEED_TO_REPORT_AGAIN),private)))
        with self.conn.cursor() as c:
            c.execute("UPDATE spine.cards SET base='closed_not_campus' WHERE card_id=%s",(card,))
        self.read(card)
        self.assertEqual(status(),(200,page(door.SEATED['not_campus'],drafted(door.DRAFTS['not_campus']),private)))
        self.assertEqual(status(f'/r/{report}'),(404,page(door.REFUSED)))

    def read_with_audit(self, card, subjects):
        before = self.snapshot()
        start = datetime.now(timezone.utc)
        facts = self.read(card)
        end = datetime.now(timezone.utc)
        after = self.snapshot()

        old_rows = set(before.pop('event_staging'))
        new_rows = set(after.pop('event_staging'))
        self.assertEqual(after, before)
        self.assertLessEqual(old_rows, new_rows, "the read changed an existing staging row")
        added = new_rows - old_rows
        self.assertEqual(len(added), 1, "each read stages exactly one access record")
        row = json.loads(added.pop())
        self.assertEqual((row['tenant_id'], row['card_id'], row['literal'], row['folded']),
                         (T, None, 'access.member_view', False))
        payload = row['payload']
        at = datetime.fromisoformat(payload.pop('at'))
        self.assertEqual(at.tzinfo, timezone.utc)
        self.assertLessEqual(start, at)
        self.assertLessEqual(at, end)
        self.assertEqual(payload, {
            "scope": "console.late_disposition",
            "route": "GET /api/console/cards/{card_id}/late-disposition",
            "purpose": "read one card's disposition facts",
            "seat": "dean-rivera",
            "subjects": subjects,
            "count": sum(len(ids) for ids in subjects.values()),
            "_actor": {"type": "human", "ref": "dean-rivera"},
        })
        return facts

    def snapshot(self):
        # Complete tenant rows across the relevant domains, including leases
        # carried by work_orders/outbox, rather than counts alone.
        out={}
        with self.conn.cursor() as c:
            for table in ('cards','audiences','notices','work_orders','event_staging','outbox','restore_reach_tasks','escalation_tasks','pages','delivery_projections'):
                c.execute(f'SELECT row_to_json(t)::text FROM spine.{table} t WHERE tenant_id=%s ORDER BY row_to_json(t)::text',(T,))
                out[table] = [row for (row,) in c.fetchall()]
        return out

    def test_empty_and_nonactive_are_not_readiness_and_refusals_stay_flat(self):
        for base in ('active','received','closed_not_campus'):
            card=self.card(base)
            facts=self.read(card)
            self.assertEqual(facts['applicable'],base=='active')
            self.assertEqual(facts['base'],base)
            self.assertEqual(facts['capabilities']['finalizer'],'unavailable')
            self.assertEqual(facts['capabilities']['reporter_return'],'unavailable')
            # ruling 252 (door 5050's A10): the reporter appeals through the
            # report door; ~~'unavailable'~~
            self.assertEqual(facts['capabilities']['appeal'],'report_door')
            self.assertEqual(facts['capabilities']['late_proof'],'not_evaluated')
            self.assertNotIn('ready',facts)
        missing=self.client.get(f'/api/console/cards/{uuid.uuid4()}/late-disposition')
        self.assertEqual(missing.status_code,404)
        self.client.cookies.clear()
        self.assertEqual(self.client.get(f'/api/console/cards/{card}/late-disposition').status_code,401)


if __name__=='__main__':
    unittest.main()
