"""Door 4711's drive of AM2-W1's story (the plan's §3): what a person reads through the product's own
route after the seam returns on a second store. A drive, not a witness: it prints the reads; it asserts
nothing of its own. Runs only on the scratch worktree named by the caller's cwd."""
import importlib
import json

races = importlib.import_module('packages.spine.tests.test_governed_handoff_races')
gh, db_util = races.gh, races.db_util


def show(label, value):
    print('DRIVE ' + label + ' = ' + json.dumps(value, sort_keys=True, default=str), flush=True)


class Drive4711(races.GovernedHandoffCutCPerformerCure):
    def test_zz_drive_am2w1_story(self):
        gh.cutc_ratify(self, contacts=(gh.CUTC_DESK, gh.CUTC_SECOND))
        _, card = gh.cutc_card(self)
        self._oncall()
        path1, fake1 = gh.cutc_fake(self, refused=(gh.CUTC_DESK['contact_ref'],))
        gh.cutc_beat(self, fake1, 'fictional-drive-4711')
        attempts = gh.cutc_attempts(self, card)
        gh.cutc_after_entry(self, attempts[0]['attempt_id'])
        gh.cutc_beat(self, None, 'fictional-drive-4711')
        gh.handoff_login(self)
        before = self.client.get('/api/console/cards/' + card + '/emergency-handoff')
        show('before.status', before.status_code)
        ep = before.json()['episode']
        show('before.episode', {k: ep.get(k) for k in ('phase', 'manual_reason', 'contact_index', 'recovery_pending',
                                                       'attempts')})
        show('before.pages', [(p['subject_id'] == ep['episode_id'], p['channel'], p['contact_ref'])
                              for p in gh.cutc_pages(self)])
        path2, fake2 = gh.cutc_fake(self)
        back = gh.cutc_beat(self, fake2, 'fictional-drive-4711')
        organ = gh.cutc_organ(back)
        show('back.organ', {k: organ.get(k) for k in ('restored', 'claimed', 'entered', 'accepted', 'refused',
                                                     'failures', 'pages', 'manual', 'held')})
        after = self.client.get('/api/console/cards/' + card + '/emergency-handoff')
        show('after.status', after.status_code)
        body = after.json()
        show('after.keys', sorted(body))
        ep = body['episode']
        show('after.episode', ep)
        listing = self.client.get('/api/console/emergency-handoffs')
        show('list.status', listing.status_code)
        show('list.body', listing.json())
        show('operations', gh.cutc_operations(self, card))
        show('seam_restored', [(f['data'], f['attempt_id']) for f in gh.cutc_facts(self, card)
                               if f['operation'] == 'seam_restored'])
        show('pages', [(p['subject_id'] == ep['episode_id'], p['channel'], p['contact_ref'], p['acked_at'])
                       for p in gh.cutc_pages(self)])
        show('page_rows_campus', self.conn.execute(
            "SELECT count(*) FROM spine.pages WHERE tenant_id=%s", (db_util.TENANT,)).fetchone()[0])
        show('page_sent_facts', self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='page.sent'",
            (db_util.TENANT,)).fetchone()[0])
        show('store1', gh.cutc_store(path1, db_util.TENANT)[1])
        show('store2', gh.cutc_store(path2, db_util.TENANT)[1])
        show('stores_distinct', fake1.store_uuid != fake2.store_uuid)
        show('attempt_stores', [(a['contact_index'], a['expected_store_uuid'] == fake1.store_uuid,
                                 a['expected_store_uuid'] == fake2.store_uuid) for a in gh.cutc_attempts(self, card)])
