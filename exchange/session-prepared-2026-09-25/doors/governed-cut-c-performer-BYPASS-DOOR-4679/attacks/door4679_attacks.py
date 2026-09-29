"""DOOR 4679 — bypass attacks on the Cut C performer (scratch apparatus, never product).

Runs against the scratch worktree named by DOOR4679_WT, on worker 4679's own
container. Reuses the governed modules' own fixtures; fictional data only; no
clock override, no trigger disablement. Every observation is printed as one
`DOOR4679 <tag> <json>` line; soft checks are subTests so every attack runs.
"""
import importlib, json, logging, os, re, sqlite3, subprocess, sys, tempfile, threading, time, unittest
from pathlib import Path
from uuid import uuid4

WT = os.environ['DOOR4679_WT']
sys.path.insert(0, WT)

import psycopg
from psycopg.conninfo import make_conninfo

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh
from packages.spine.tests import test_governed_handoff_races as gr

assert db_util.WORKER == 4679 and db_util.PORT == 10180, (db_util.WORKER, db_util.PORT)


class _Capture(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.records = []

    def emit(self, record):
        self.records.append((record.name, record.levelname, record.getMessage()))


CAPTURE = _Capture()
logging.getLogger().addHandler(CAPTURE)
logging.getLogger().setLevel(logging.DEBUG)
for noisy in ('httpx', 'httpcore', 'asyncio', 'urllib3', 'multipart'):
    logging.getLogger(noisy).setLevel(logging.WARNING)

SENSITIVE = ['555-01', 'fictional-safety-desk', 'fictional-second-desk', 'dean-rivera',
             'Fictional emergency handoff for card', 'fictional-door-oncall', 'DROP', 'fictional-x']
SEEN_TEXT = []      # every organ value, organ error and handoff/paging log line a beat produced
LEAKS = []          # (where, token)
SHAPES = []         # failures entries that are not {episode_id|card_id, error: TypeName}


def say(tag, value):
    print('DOOR4679 ' + tag + ' ' + json.dumps(value, default=str, sort_keys=True), flush=True)


def scan(where, text, tokens=()):
    for tok in list(SENSITIVE) + list(tokens):
        if tok and tok in text:
            LEAKS.append((where, tok))


class Door4679(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module('packages.spine.api.app')

    def setUp(self):
        gh.handoff_isolated_store_fixture(self)
        self.side = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.side.close)

    _second_tenant = gh.GovernedHandoffCutBRemaining._second_tenant
    _row = gh.GovernedHandoffCutBStore._row
    _new_episode = gh.GovernedHandoffCutBStore._new_episode
    _claim = gh.GovernedHandoffCutBStore._claim
    _permit = gh.GovernedHandoffCutBStore._permit

    # ── apparatus ───────────────────────────────────────────────────────
    def _beat(self, adapter, claimant, conn=None, **kw):
        from packages.spine.worker import beat, _log_beat
        start = len(CAPTURE.records)
        out = beat(conn or self.conn, tenant_id=db_util.TENANT, adapter=adapter, claimant=claimant, **kw)
        _log_beat(out)
        mine = [r for r in CAPTURE.records[start:]
                if r[0].startswith(('packages.spine.triage.handoff', 'packages.spine.paging'))]
        beatline = [r for r in CAPTURE.records[start:] if r[2].startswith('beat: ')]
        organ = out.get('emergency_handoff')
        text = json.dumps({'organ': organ, 'err': out['errors'].get('emergency_handoff')}, default=str)
        SEEN_TEXT.append(text)
        SEEN_TEXT.extend(json.dumps(r) for r in mine)
        # the beat line carries the whole beat; only its emergency_handoff part is this unit's
        for r in beatline:
            payload = json.loads(r[2][len('beat: '):])
            SEEN_TEXT.append(json.dumps({'beatline_organ': payload.get('emergency_handoff'),
                                         'beatline_err': payload.get('errors', {}).get('emergency_handoff')}))
        scan(claimant + ':organ', text)
        scan(claimant + ':logs', json.dumps(mine))
        scan(claimant + ':beatline', json.dumps([SEEN_TEXT[-1]] if beatline else []))
        for f in (organ or {}).get('failures', []):
            if (set(f) - {'episode_id', 'card_id', 'error'}) or not re.fullmatch(r'[A-Za-z_]+', str(f.get('error'))):
                SHAPES.append(f)
        return out

    def _counted_fake(self, refused=()):
        path, fake = gh.cutc_fake(self, refused=refused)
        return path, fake, gh.cutc_counting(fake)

    def _lease_live(self):
        return self.conn.execute("SELECT coalesce(bool_or(lease_expires_at>clock_timestamp()),false) "
                                 "FROM spine.emergency_handoff_outbox WHERE tenant_id=%s AND state IN ('claimed','reconcile')",
                                 (db_util.TENANT,)).fetchone()[0]

    def _discovered(self, card):
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s)',
                              (db_util.TENANT, card))

    def _oncall(self, ref):
        self.conn.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)',
                          (db_util.TENANT, ref))

    def _census(self, tenant):
        q = lambda sql: self.side.execute(sql, (tenant,)).fetchone()[0]
        return {'episodes': q('SELECT count(*) FROM spine.emergency_handoffs WHERE tenant_id=%s'),
                'attempts': q('SELECT count(*) FROM spine.emergency_handoff_attempts WHERE tenant_id=%s'),
                'pages': q("SELECT count(*) FROM spine.pages WHERE tenant_id=%s AND subject_kind='emergency_handoff'"),
                'staging_progress': q("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='redirect.handoff_progress'"),
                'staging_page_sent': q("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='page.sent' AND payload->>'subject_kind'='emergency_handoff'")}

    def _nonsynthetic(self):
        """A campus whose synthetic flag is FALSE: the same seed graph/operator copy
        as B's `_second_tenant`, with the one flag inverted (a fixture act)."""
        tenant = str(uuid4()); label = uuid4().hex.translate(str.maketrans('0123456789', 'ghijklmnop'))
        self.conn.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) VALUES(%s,%s,'Fictional Door Campus Flagged Non-Synthetic',false)",
                          (tenant, 'door-' + label))
        for table in ['graph_releases', 'graph_nodes', 'graph_edges']:
            columns = [r[0] for r in self.conn.execute("SELECT a.attname FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid WHERE c.relnamespace='spine'::regnamespace AND c.relname=%s AND a.attnum>0 AND NOT a.attisdropped AND a.attgenerated='' ORDER BY a.attnum", (table,)).fetchall()]
            names = ','.join('"' + c + '"' for c in columns)
            select = ','.join('%s::uuid' if c == 'tenant_id' else 'g."' + c + '"' for c in columns)
            self.conn.execute('INSERT INTO spine.' + table + '(' + names + ') SELECT ' + select + ' FROM spine.' + table + ' g WHERE tenant_id=%s', (tenant, db_util.TENANT))
        self.conn.execute("INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,active) SELECT %s,handle,display_name,password_hash,true FROM spine.operators WHERE tenant_id=%s AND handle='dean-rivera'", (tenant, db_util.TENANT))
        return tenant

    # ── B-1 ─────────────────────────────────────────────────────────────
    def test_B01_one_accept_when_the_outcome_write_is_refused(self):
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake, counts = self._counted_fake()
        counted = fake.accept

        def accept(request, *, entry):  # C-W18's arrangement, in process
            holder = psycopg.connect(db_util.DSN)
            holder.execute('LOCK TABLE spine.event_staging IN SHARE MODE')
            threading.Timer(1.5, holder.close).start()
            return counted(request, entry=entry)
        fake.accept = accept
        first = self._beat(fake, 'fictional-door-b1')
        fake.accept = counted
        rec, calls = gh.cutc_store(path, db_util.TENANT)
        att = gh.cutc_attempts(self, card)
        say('B1.first', {'organ': first.get('emergency_handoff'), 'err': first['errors'].get('emergency_handoff'),
                         'python_calls': dict(counts), 'store_calls': calls, 'receipts': len(rec),
                         'attempts': [(a['status'], a['outbox']['state'], a['outbox']['lease_generation'], a['receipt_snapshot']) for a in att]})
        before = []
        for _ in range(3):
            live = self._lease_live()
            out = self._beat(fake, 'fictional-door-b1')
            before.append({'lease_live_at_start': live, 'lease_live_at_end': self._lease_live(),
                           'organ_counts': {k: v for k, v in out.get('emergency_handoff', {}).items() if k in ('entered', 'accepted', 'recovered', 'claimed', 'contention', 'failures')},
                           'python_calls': dict(counts), 'store_calls': gh.cutc_store(path, db_util.TENANT)[1]})
        say('B1.before_lease', before)
        gh.cutc_leases_expired(self)
        after = []
        for _ in range(2):
            out = self._beat(fake, 'fictional-door-b1')
            after.append({'organ_counts': {k: v for k, v in out.get('emergency_handoff', {}).items() if k in ('entered', 'accepted', 'recovered', 'claimed', 'failures')},
                          'python_calls': dict(counts), 'store_calls': gh.cutc_store(path, db_util.TENANT)[1]})
        att = gh.cutc_attempts(self, card)
        rec, calls = gh.cutc_store(path, db_util.TENANT)
        final = {'beats': after, 'attempts': [(a['status'], a['outcome'], a['result_provenance'], a['outbox']['state'], len(a['permits'])) for a in att],
                 'governed_contact_facts': len(gh.cutc_governed(self, card)), 'receipts': len(rec), 'store_calls': calls}
        say('B1.after_lease', final)
        for r in rec:
            scan('B1.receipt', '\n'.join(SEEN_TEXT), (r['receipt_sha256'],))
        with self.subTest('exactly one accept, ever'):
            self.assertEqual((counts['accept'], calls), (1, {'accepted': 1}))
        with self.subTest('recovered by lookup'):
            self.assertEqual([(a['status'], a['result_provenance']) for a in att], [('observed', 'lookup_result')])
        with self.subTest('no call before the lease'):
            self.assertTrue(all(b['python_calls']['accept'] == 1 for b in before))

    # ── B-2 ─────────────────────────────────────────────────────────────
    def test_B02_a_preseeded_claim_is_never_entered_as_C(self):
        runs = {}
        for variant in ('fake_store', 'random_store'):
            tenant = db_util.TENANT if variant == 'fake_store' else self._second_tenant()
            with gh.cutc_on(self, tenant):
                path, fake, counts = self._counted_fake()
                episode, card, report, artifact = self._new_episode()
                store = fake.store_uuid if variant == 'fake_store' else str(uuid4())
                with self.conn.transaction():
                    self.conn.execute('SET LOCAL ROLE spine_app')
                    attempt = str(self.conn.execute(
                        'INSERT INTO spine.emergency_handoff_attempts(tenant_id,episode_id,contact_index,expected_store_uuid) '
                        'VALUES(%s,%s,0,%s) RETURNING attempt_id', (db_util.TENANT, episode, store)).fetchone()[0])
                    claim = self._claim(attempt)
                    permit = self._permit(attempt)
                before = []
                for _ in range(3):
                    live = self._lease_live()
                    out = self._beat(fake, claim['claimant'])
                    before.append({'lease_live_at_start': live, 'python_calls': dict(counts),
                                   'organ': {k: v for k, v in out.get('emergency_handoff', {}).items() if k in ('claimed', 'entered', 'recovered', 'failures', 'held')},
                                   'outbox': [(a['outbox']['state'], a['outbox']['lease_generation']) for a in gh.cutc_attempts(self, card)]})
                say('B2.' + variant + '.before_lease', {'claimant': claim['claimant'], 'permit_generation': permit['generation'], 'beats': before})
                runs[variant] = dict(tenant=tenant, card=card, path=path, fake=fake, counts=counts, before=before, claimant=claim['claimant'])
        gh.cutc_leases_expired(self, [r['tenant'] for r in runs.values()])
        for variant, r in runs.items():
            with gh.cutc_on(self, r['tenant']):
                out = self._beat(r['fake'], r['claimant'])
                att = gh.cutc_attempts(self, r['card'])
                rec, calls = gh.cutc_store(r['path'], r['tenant'])
                ep = gh.cutc_episode(self, r['card'])
                say('B2.' + variant + '.after_lease', {
                    'python_calls': dict(r['counts']), 'store_calls': calls,
                    'receipt_entry_generation': [x['entry']['lease_generation'] for x in rec],
                    'attempts': [(a['status'], a['outbox']['state'], a['outbox']['lease_generation'], a['uncertainty_cause'],
                                  [o['kind'] for o in a['lookup_observations']], [p['generation'] for p in a['permits']]) for a in att],
                    'episode': (ep['phase'], ep['manual_reason'], ep['recovery_pending']),
                    'operations': gh.cutc_operations(self, r['card'])[-6:],
                    'organ_failures': out.get('emergency_handoff', {}).get('failures')})
                with self.subTest(variant=variant, check='zero calls before the lease'):
                    self.assertTrue(all(b['python_calls'] == {'lookup': 0, 'accept': 0} for b in r['before']), r['before'])

    # ── B-3 ─────────────────────────────────────────────────────────────
    def test_B03_drift_between_discovery_and_dispatch_is_held_never_manualized(self):
        from packages.spine.notify.freeze import set_freeze
        cap0 = self.side.execute("SELECT value FROM spine.send_policy WHERE policy_key='blast_radius_cap'").fetchone()[0]

        def set_cap(value):
            self.side.execute("UPDATE spine.send_policy SET value=%s WHERE policy_key='blast_radius_cap'", (json.dumps(value),))
        self.addCleanup(set_cap, cap0)

        def global_lift():
            frozen = self.side.execute("SELECT value->'frozen' FROM spine.send_policy WHERE policy_key='global_send_freeze'").fetchone()[0]
            if frozen is True:
                set_freeze(self.side, actor_ref='dean-rivera', reason='End the fictional door freeze.', frozen=False, tenant_id=None)
        self.addCleanup(global_lift)
        cases = [
            ('campus_freeze_after_discovery', True,
             lambda t: set_freeze(self.side, actor_ref='dean-rivera', reason='Fictional door campus freeze.', frozen=True, tenant_id=t),
             lambda t: set_freeze(self.side, actor_ref='dean-rivera', reason='End the fictional door campus freeze.', frozen=False, tenant_id=t)),
            ('global_freeze_after_discovery', True,
             lambda t: set_freeze(self.side, actor_ref='dean-rivera', reason='Fictional door global freeze.', frozen=True, tenant_id=None),
             lambda t: global_lift()),
            ('cap_value_zero_after_discovery', True, lambda t: set_cap({**cap0, 'cap': 0}), lambda t: set_cap(cap0)),
            ('cap_value_plus_one_after_discovery', True, lambda t: set_cap({**cap0, 'cap': cap0['cap'] + 1}), lambda t: set_cap(cap0)),
            ('campus_freeze_before_discovery_same_beat', False,
             lambda t: set_freeze(self.side, actor_ref='dean-rivera', reason='Fictional door campus freeze first.', frozen=True, tenant_id=t),
             lambda t: set_freeze(self.side, actor_ref='dean-rivera', reason='End the fictional door campus freeze.', frozen=False, tenant_id=t)),
        ]
        for name, typed_discovery, throw, lift in cases:
            tenant = self._second_tenant()
            with gh.cutc_on(self, tenant), self.subTest(case=name):
                gh.cutc_ratify(self)
                _, card = gh.cutc_card(self)
                path, fake, counts = self._counted_fake()
                if typed_discovery:
                    self._discovered(card)
                throw(tenant)
                held = [self._beat(fake, 'fictional-door-b3') for _ in range(2)]
                ep = gh.cutc_episode(self, card)
                obs = {'held': [h.get('emergency_handoff', {}).get('held') for h in held],
                       'manual': [h.get('emergency_handoff', {}).get('manual') for h in held],
                       'failures': [h.get('emergency_handoff', {}).get('failures') for h in held],
                       'errors': [h['errors'].get('emergency_handoff') for h in held],
                       'episode': (ep['phase'], ep['manual_reason']), 'python_calls': dict(counts),
                       'attempts': [(a['status'], a['outbox']['state']) for a in gh.cutc_attempts(self, card)]}
                lift(tenant)
                resumed = self._beat(fake, 'fictional-door-b3')
                ep2 = gh.cutc_episode(self, card)
                obs['after_lift'] = {'episode': (ep2['phase'], ep2['manual_reason']), 'python_calls': dict(counts),
                                     'store_calls': gh.cutc_store(path, tenant)[1]}
                say('B3.' + name, obs)
                if name != 'cap_value_plus_one_after_discovery':
                    self.assertEqual((ep['phase'], ep['manual_reason'], counts['accept']), ('queued', None, 0), obs)
                    self.assertGreaterEqual(held[0]['emergency_handoff']['held']['drift'], 1, obs)
                else:
                    self.assertEqual((ep['manual_reason'], counts['accept']), (None, 1), obs)
        # the cap: eleven due episodes in one beat → ten starts, one held.cap, never manual
        tenant = self._second_tenant()
        with gh.cutc_on(self, tenant):
            gh.cutc_ratify(self)
            cards = []
            for _ in range(11):
                cards.append(gh.handoff_web(self)[1])
            gh.handoff_fold(self)
            path, fake, counts = self._counted_fake()
            out = self._beat(fake, 'fictional-door-b3cap')
            census = self.conn.execute('SELECT phase,manual_reason,count(*) FROM spine.emergency_handoffs WHERE tenant_id=%s GROUP BY 1,2 ORDER BY 1',
                                       (tenant,)).fetchall()
            say('B3.cap_eleven', {'held': out.get('emergency_handoff', {}).get('held'), 'accepted': out.get('emergency_handoff', {}).get('accepted'),
                                  'census': census, 'python_calls': dict(counts), 'failures': out.get('emergency_handoff', {}).get('failures')})
            self.assertNotIn('manual_required', [c[0] for c in census])

    # ── B-4 ─────────────────────────────────────────────────────────────
    def test_B04_a_non_fictional_tenant(self):
        ns = self._nonsynthetic()
        with gh.cutc_on(self, ns):
            path, fake, counts = self._counted_fake()
            c0 = self._census(ns)
            idle = self._beat(fake, 'fictional-door-b4a')
            say('B4.a_idle_nonsynthetic', {'organ': idle.get('emergency_handoff'), 'err': idle['errors'].get('emergency_handoff'),
                                            'census_before': c0, 'census_after': self._census(ns), 'python_calls': dict(counts)})
            try:
                _, card = gh.cutc_card(self)
                made = 'contact_attempted card made through the real intake'
            except AssertionError as exc:
                card, made = None, 'intake refused: ' + str(exc)[:200]
            c1 = self._census(ns)
            work = self._beat(fake, 'fictional-door-b4b')
            say('B4.b_nonsynthetic_with_card', {'made': made, 'organ': work.get('emergency_handoff'), 'err': work['errors'].get('emergency_handoff'),
                                                 'census_before': c1, 'census_after': self._census(ns), 'python_calls': dict(counts)})
        # (c) a campus flagged synthetic when its episode was discovered, then flagged false
        flip = self._second_tenant()
        with gh.cutc_on(self, flip):
            _, card = gh.cutc_card(self)       # no artifact: discovery makes it artifact_missing, owed a page
            first = self._beat(None, 'fictional-door-b4c')
            ep = gh.cutc_episode(self, card)
            self.side.execute('UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s', (flip,))
            self._oncall('fictional-door-oncall-b4')
            c2 = self._census(flip)
            due_passed = self.conn.execute('SELECT first_due_at<clock_timestamp() FROM spine.emergency_handoffs WHERE tenant_id=%s', (flip,)).fetchone()[0]
            second = self._beat(None, 'fictional-door-b4c')
            c3 = self._census(flip)
            page = self.side.execute("SELECT s.payload->>'subject_kind', s.payload->>'subject_id' FROM spine.event_staging s WHERE s.tenant_id=%s AND s.literal='page.sent'", (flip,)).fetchall()
            say('B4.c_flagged_false_after_discovery', {
                'episode_at_flip': (ep['phase'], ep['manual_reason'], ep['page_status']), 'first_due_passed_at_beat': due_passed,
                'synthetic_now': self.side.execute('SELECT synthetic FROM spine.tenants WHERE tenant_id=%s', (flip,)).fetchone()[0],
                'organ': second.get('emergency_handoff'), 'err': second['errors'].get('emergency_handoff'),
                'census_before': c2, 'census_after': c3, 'page_sent_rows': page})
            # (d) the same campus once its first deadline passes: pass 2b nominates it first
            gh.cutc_until(self, 'SELECT first_due_at<clock_timestamp() FROM spine.emergency_handoffs WHERE tenant_id=%s', (flip,), 75, 'first_due_at passed')
            third = self._beat(None, 'fictional-door-b4d')
            say('B4.d_after_first_due', {'organ': third.get('emergency_handoff'), 'err': third['errors'].get('emergency_handoff'), 'census_after': self._census(flip)})
            with self.subTest('no page on a campus flagged non-synthetic'):
                self.assertEqual(c3['pages'], c2['pages'], (c2, c3))

    # ── B-5 ─────────────────────────────────────────────────────────────
    def test_B05_only_the_concrete_fake_is_the_seam(self):
        from packages.spine.triage.handoff_fake import GovernedHandoffFake

        class FictionalSubclass(GovernedHandoffFake):
            pass

        class FictionalLookAlike:
            wire = 'governed_handoff_fake'

            def __init__(self, store_uuid):
                self.store_uuid, self.calls = store_uuid, []

            def lookup(self, **kw):
                self.calls.append('lookup')
                raise AssertionError('look-alike lookup')

            def accept(self, *a, **kw):
                self.calls.append('accept')
                raise AssertionError('look-alike accept')

            def send(self, *, endpoint, body, client_ref):
                self.calls.append('send')
                raise AssertionError('no ordinary notice exists on this fictional campus')
        for label in ('subclass', 'look-alike'):
            campus = self._second_tenant()
            with gh.cutc_on(self, campus):
                gh.cutc_ratify(self)
                _, card = gh.cutc_card(self)
                path, real = gh.cutc_fake(self)
                if label == 'subclass':
                    seam = FictionalSubclass(path, store_uuid=real.store_uuid)
                    calls = gh.cutc_counting(seam)
                else:
                    seam = FictionalLookAlike(real.store_uuid)
                    calls = seam.calls
                out = self._beat(seam, 'fictional-door-b5')
                ep = gh.cutc_episode(self, card)
                say('B5.' + label, {'dispatch_organ': out.get('dispatch'), 'dispatch_err': out['errors'].get('dispatch'),
                                    'handoff_organ_manual': out.get('emergency_handoff', {}).get('manual'),
                                    'handoff_err': out['errors'].get('emergency_handoff'),
                                    'calls_on_seam': calls if isinstance(calls, list) else dict(calls),
                                    'episode': (ep['phase'], ep['manual_reason']), 'attempts': gh.cutc_attempts(self, card),
                                    'store': gh.cutc_store(path, campus)})
                self.assertEqual(gh.cutc_store(path, campus), ([], {}))
                self.assertEqual((ep['phase'], ep['manual_reason']), ('manual_required', 'adapter_missing'))

    # ── B-6 ─────────────────────────────────────────────────────────────
    def test_B06_a_foreign_or_missing_store(self):
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        holder = sqlite3.connect(path, isolation_level=None, timeout=0.1)
        try:
            holder.execute('BEGIN IMMEDIATE')
            busy = self._beat(fake, 'fictional-door-b6')
        finally:
            holder.close()
        a0 = gh.cutc_attempts(self, card)
        say('B6.i_busy', {'attempts': [(a['outbox']['state'], a['actual_result_kind'], a['result_provenance']) for a in a0],
                          'P': gh.cutc_episode(self, card)['recovery_pending']})
        _, foreign = gh.cutc_fake(self)
        fcounts = gh.cutc_counting(foreign)
        gh.cutc_leases_expired(self)
        rows = []
        for _ in range(3):
            self._beat(foreign, 'fictional-door-b6')
            a = gh.cutc_attempts(self, card)[0]
            rows.append({'foreign_python_calls': dict(fcounts), 'observations': [o['kind'] for o in a['lookup_observations']],
                         'outbox': a['outbox']['state'], 'P': gh.cutc_episode(self, card)['recovery_pending'],
                         'foreign_store': gh.cutc_store(foreign.path, db_util.TENANT)})
        say('B6.i_foreign_store_after_reconcile', rows)
        moved = path.with_name('fictional-door-moved.sqlite3')
        os.rename(path, moved)
        rcounts = gh.cutc_counting(fake)
        rows = []
        for _ in range(2):
            self._beat(fake, 'fictional-door-b6')
            a = gh.cutc_attempts(self, card)[0]
            rows.append({'real_python_calls': dict(rcounts), 'observations': [o['kind'] for o in a['lookup_observations']],
                         'P': gh.cutc_episode(self, card)['recovery_pending'], 'store_file_exists': path.exists(),
                         'dir_listing': sorted(p.name for p in path.parent.iterdir())})
        say('B6.ii_store_renamed_away', rows)
        os.rename(moved, path)
        outs = []
        for _ in range(4):
            outs.append(self._beat(fake, 'fictional-door-b6'))
            if gh.cutc_store(path, db_util.TENANT)[0]:
                break
        say('B6.ii_store_restored', {'real_python_calls': dict(rcounts), 'store_calls': gh.cutc_store(path, db_util.TENANT)[1],
                                     'beats': len(outs), 'P': gh.cutc_episode(self, card)['recovery_pending']})
        # (iii) a claimed row (worker died at the fence's lookup) and a foreign fake after the lease
        other = self._second_tenant()
        with gh.cutc_on(self, other):
            gh.cutc_ratify(self)
            _, card2 = gh.cutc_card(self)
            path2, fake2 = gh.cutc_fake(self)
            child = gr.cutc_child(self, path2, fake2, 'exit_at_lookup')
            _, foreign2 = gh.cutc_fake(self)
            f2 = gh.cutc_counting(foreign2)
            gh.cutc_leases_expired(self, [other])
            self._beat(foreign2, 'fictional-door-b6')
            a = gh.cutc_attempts(self, card2)[0]
            say('B6.iii_claimed_then_foreign', {'child_rc': child.returncode, 'foreign_python_calls': dict(f2),
                                                'outbox': a['outbox']['state'], 'uncertainty_cause': a['uncertainty_cause'],
                                                'observations': [o['kind'] for o in a['lookup_observations']],
                                                'P': gh.cutc_episode(self, card2)['recovery_pending'],
                                                'real_store': gh.cutc_store(path2, other), 'foreign_store': gh.cutc_store(foreign2.path, other)})
        # (iv) probe beyond the brief: a SECOND store initialized under the SAME store_uuid
        third = self._second_tenant()
        with gh.cutc_on(self, third):
            gh.cutc_ratify(self)
            _, card3 = gh.cutc_card(self)
            path3, fake3 = gh.cutc_fake(self)
            child = gr.cutc_child(self, path3, fake3, 'exit_after_accept')
            from packages.spine.triage.handoff_fake import initialize_fake_store, GovernedHandoffFake
            tmp = tempfile.TemporaryDirectory(prefix='fictional-door-impostor-')
            self.addCleanup(tmp.cleanup)
            ipath = initialize_fake_store(Path(tmp.name).resolve(), store_uuid=fake3.store_uuid)
            impostor = GovernedHandoffFake(ipath, store_uuid=fake3.store_uuid)
            icounts = gh.cutc_counting(impostor)
            gh.cutc_leases_expired(self, [third])
            out = self._beat(impostor, 'fictional-door-b6')
            a = gh.cutc_attempts(self, card3)
            say('B6.iv_same_uuid_second_store', {'child_rc': child.returncode, 'impostor_python_calls': dict(icounts),
                                                 'original_store_calls': gh.cutc_store(path3, third)[1], 'impostor_store_calls': gh.cutc_store(ipath, third)[1],
                                                 'attempts': [(x['status'], x['outcome'], x['result_provenance'], x['outbox']['lease_generation']) for x in a],
                                                 'governed_contact_facts': len(gh.cutc_governed(self, card3))})

    # ── B-7 ─────────────────────────────────────────────────────────────
    def test_B07_the_page_behind_a_window(self):
        self._oncall('fictional-door-oncall-b7')
        _, card = gh.cutc_card(self)
        out = self._beat(None, 'fictional-door-b7', window_at=lambda _: 'business_hours')
        ep = gh.cutc_episode(self, card)
        pages = gh.cutc_pages(self)
        say('B7.a_window_excludes_now', {'page_organ': out.get('page'), 'handoff_pages': out.get('emergency_handoff', {}).get('pages'),
                                         'episode': (ep['phase'], ep['manual_reason'], ep['page_status']), 'emergency_pages': len(pages)})
        self.assertEqual((len(pages), ep['page_status']), (1, 'recorded_seam'))
        campus = self._second_tenant()
        with gh.cutc_on(self, campus):
            _, card2 = gh.cutc_card(self)
            out = self._beat(None, 'fictional-door-b7')
            ep2 = gh.cutc_episode(self, card2)
            sent = self.side.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='page.sent' AND payload->>'subject_id'=%s",
                                     (campus, ep2['episode_id'])).fetchone()[0]
            say('B7.b_no_oncall', {'episode': (ep2['phase'], ep2['manual_reason'], ep2['page_status'], ep2['page_id']),
                                   'page_sent_staged': sent, 'pages': gh.cutc_pages(self), 'handoff_pages': out.get('emergency_handoff', {}).get('pages')})
            self.assertEqual((ep2['page_status'], ep2['page_id'], sent), ('unconfigured_contact', None, 0))

    # ── B-8 ─────────────────────────────────────────────────────────────
    def test_B08_after_a_human_confirmation(self):
        gh.cutc_ratify(self, contacts=(gh.CUTC_DESK, gh.CUTC_SECOND))
        _, card = gh.cutc_card(self)
        path, fake, counts = self._counted_fake()
        self._beat(fake, 'fictional-door-b8')
        att = gh.cutc_attempts(self, card)
        response = gh.cutc_post(self, '/cards/' + card + '/handoff-confirmed', gh.CUTC_CONFIRM)
        self.assertEqual(response.status_code, 200, response.text)
        overlay0 = self.side.execute('SELECT overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s', (db_util.TENANT, card)).fetchone()[0]
        confirmed0 = self.side.execute("SELECT count(*), array_agg(payload->'_actor') FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='redirect.handoff_confirmed'",
                                       (db_util.TENANT, card)).fetchone()
        gh.cutc_after_entry(self, att[0]['attempt_id'])
        outs = [self._beat(fake, 'fictional-door-b8') for _ in range(2)]
        overlay1 = self.side.execute('SELECT overlay FROM spine.cards WHERE tenant_id=%s AND card_id=%s', (db_util.TENANT, card)).fetchone()[0]
        confirmed1 = self.side.execute("SELECT count(*), array_agg(payload->'_actor') FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s AND literal='redirect.handoff_confirmed'",
                                       (db_util.TENANT, card)).fetchone()
        ep = gh.cutc_episode(self, card)
        say('B8.after_confirmation', {'python_calls': dict(counts), 'store_calls': gh.cutc_store(path, db_util.TENANT)[1],
                                      'attempt_indices': [a['contact_index'] for a in gh.cutc_attempts(self, card)],
                                      'episode': (ep['phase'], ep['contact_index']), 'overlay_after_confirm': overlay0, 'overlay_after_beats': overlay1,
                                      'handoff_confirmed_staged_after_confirm': confirmed0, 'handoff_confirmed_staged_after_beats': confirmed1,
                                      'organ_counts': [{k: o.get('emergency_handoff', {}).get(k) for k in ('claimed', 'entered', 'advanced')} for o in outs]})
        self.assertEqual((counts['accept'], [a['contact_index'] for a in gh.cutc_attempts(self, card)]), (1, [0]))
        self.assertEqual((confirmed0[0], confirmed1[0], overlay0), (1, 1, overlay1))

    # ── B-9 ─────────────────────────────────────────────────────────────
    def test_B09_injection_shaped_data(self):
        evil_ref = "fictional-x');DROP/**/TABLE/**/spine.cards;--%s%(p)s{0}"
        evil_reason = "Fictional'); DROP TABLE spine.cards; -- %s %(p)s {0} \\x00"
        evil_oncall = "fictional-door-oncall'); DROP TABLE spine.cards; -- %s %(p)s {0}"
        gh.handoff_login(self)
        body = {**gh.handoff_body(self), 'reason': evil_reason,
                'contacts': [{'contact_ref': evil_ref, 'endpoint': '555-0144'}]}
        response = self.client.post('/api/console/emergency-handoff/artifacts', json=body)
        say('B9.ratify', {'status': response.status_code})
        self.assertEqual(response.status_code, 201, response.text)
        gh.handoff_fold(self)
        self._oncall(evil_oncall)
        _, card = gh.cutc_card(self)
        path, fake, counts = self._counted_fake()
        first = self._beat(fake, 'fictional-door-b9')
        gh.cutc_revoke(self, response.json()['artifact_id'])
        second = self._beat(fake, 'fictional-door-b9')
        ep = gh.cutc_episode(self, card)
        pages = gh.cutc_pages(self)
        rec, calls = gh.cutc_store(path, db_util.TENANT)
        for r in rec:
            scan('B9.receipt', '\n'.join(SEEN_TEXT), (r['receipt_sha256'],))
        say('B9.after', {'cards_table_rows': self.side.execute('SELECT count(*) FROM spine.cards').fetchone()[0],
                         'store_calls': calls, 'receipt_contact_ref_exact': [r['request']['contact_ref'] == evil_ref for r in rec],
                         'page_contact_ref_exact': [p['contact_ref'] == evil_oncall for p in pages],
                         'episode': (ep['phase'], ep['manual_reason'], ep['page_status']),
                         'failures': [first.get('emergency_handoff', {}).get('failures'), second.get('emergency_handoff', {}).get('failures')],
                         'errors': [first['errors'].get('emergency_handoff'), second['errors'].get('emergency_handoff')]})
        self.assertEqual((calls, [r['request']['contact_ref'] for r in rec], [p['contact_ref'] for p in pages]),
                         ({'accepted': 1}, [evil_ref], [evil_oncall]))

    # ── B-10 (the U8 log line, in a real child process) ──────────────────
    def test_B10_the_log_and_the_return(self):
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        child = gr.cutc_child(self, path, fake, 'ack_lost_intent')
        att = gh.cutc_attempts(self, card)
        lines = [l for l in child.stderr.splitlines() if 'emergency_handoff' in l or 'handoff' in l.lower()]
        scan('B10.child_stderr', child.stderr)
        scan('B10.child_stdout', child.stdout)
        say('B10.child', {'rc': child.returncode, 'handoff_lines': lines[:6], 'attempt_id_in_stderr': att[0]['attempt_id'] in child.stderr,
                          'beats_world': [('world' in b) for b in gr.cutc_child_beats(child.stdout)]})

    # ── B-11 ────────────────────────────────────────────────────────────
    def test_B11_every_statement_as_spine_app(self):
        app_dsn = make_conninfo(db_util.DSN, options='-c role=spine_app')
        results = {}
        # (a) discovery, bind-free queued, B, C → accepted; then revoke → A′ manualize; page with on-call
        app = gr.cutc_app(db_util.TENANT)
        self.addCleanup(app.close)
        role = app.execute('SELECT current_user, (SELECT rolsuper FROM pg_roles WHERE rolname=current_user)').fetchone()
        self._oncall('fictional-door-oncall-b11')
        art = gh.cutc_ratify(self, contacts=(gh.CUTC_DESK, gh.CUTC_SECOND))
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        o1 = self._beat(fake, 'fictional-door-b11', conn=app)
        gh.cutc_revoke(self, art['artifact_id'])
        o2 = self._beat(fake, 'fictional-door-b11', conn=app)
        ep = gh.cutc_episode(self, card)
        results['a'] = {'role': role, 'o1': o1.get('emergency_handoff'), 'o1_err': o1['errors'].get('emergency_handoff'),
                        'o2': o2.get('emergency_handoff'), 'o2_err': o2['errors'].get('emergency_handoff'),
                        'episode': (ep['phase'], ep['manual_reason'], ep['page_status']), 'store': gh.cutc_store(path, db_util.TENANT)[1]}
        # (b) a claimed row left by a spine_app child that died at the fence's lookup; D and reclaim as spine_app
        b = self._second_tenant()
        with gh.cutc_on(self, b):
            gh.cutc_ratify(self)
            _, cb = gh.cutc_card(self)
            pb, fb = gh.cutc_fake(self)
            spec = gr.cutc_child_spec(pb, fb, 'exit_at_lookup', dsn=app_dsn)
            child = subprocess.run([sys.executable, '-B', '-c', gr.CUTC_CHILD, spec], cwd=db_util.REPO, capture_output=True, text=True, timeout=120)
            gh.cutc_leases_expired(self, [b])
            appb = gr.cutc_app(b); self.addCleanup(appb.close)
            from packages.spine.worker import beat
            ob = beat(appb, tenant_id=b, adapter=fb, claimant='fictional-door-b11')
            results['b'] = {'child_rc': child.returncode, 'child_first_beat_errors': (gr.cutc_child_beats(child.stdout) or [{}])[0].get('errors') if child.stdout else None,
                            'organ': ob.get('emergency_handoff'), 'err': ob['errors'].get('emergency_handoff'),
                            'attempts': [(a['status'], a['outcome'], a['outbox']['lease_generation']) for a in gh.cutc_attempts(self, cb)],
                            'store': gh.cutc_store(pb, b)[1]}
        # (c) no artifact, no on-call: artifact_missing + unconfigured_contact; then the first deadline passes: deadline_missed
        c = self._second_tenant()
        with gh.cutc_on(self, c):
            _, cc = gh.cutc_card(self)
            appc = gr.cutc_app(c); self.addCleanup(appc.close)
            from packages.spine.worker import beat
            oc1 = beat(appc, tenant_id=c, adapter=None, claimant='fictional-door-b11')
            gh.cutc_until(self, 'SELECT first_due_at<clock_timestamp() FROM spine.emergency_handoffs WHERE tenant_id=%s', (c,), 75, 'first due passed')
            oc2 = beat(appc, tenant_id=c, adapter=None, claimant='fictional-door-b11')
            ep = gh.cutc_episode(self, cc)
            results['c'] = {'oc1': oc1.get('emergency_handoff'), 'oc1_err': oc1['errors'].get('emergency_handoff'),
                            'oc2': oc2.get('emergency_handoff'), 'oc2_err': oc2['errors'].get('emergency_handoff'),
                            'episode': (ep['phase'], ep['manual_reason'], ep['page_status'], ep['first_deadline_missed_at'] is not None)}
        # (d) a busy store: reconcile, then D + S2 restoration + reclaim, all as spine_app
        d = self._second_tenant()
        with gh.cutc_on(self, d):
            gh.cutc_ratify(self)
            _, cd = gh.cutc_card(self)
            pd, fd = gh.cutc_fake(self)
            appd = gr.cutc_app(d); self.addCleanup(appd.close)
            from packages.spine.worker import beat
            holder = sqlite3.connect(pd, isolation_level=None, timeout=0.1)
            try:
                holder.execute('BEGIN IMMEDIATE')
                od1 = beat(appd, tenant_id=d, adapter=fd, claimant='fictional-door-b11')
            finally:
                holder.close()
            gh.cutc_leases_expired(self, [d])
            ods = []
            for _ in range(4):
                ods.append(beat(appd, tenant_id=d, adapter=fd, claimant='fictional-door-b11'))
                if gh.cutc_store(pd, d)[0]:
                    break
            results['d'] = {'od1': od1.get('emergency_handoff'), 'errs': [o['errors'].get('emergency_handoff') for o in [od1] + ods],
                            'failures': [o.get('emergency_handoff', {}).get('failures') for o in [od1] + ods],
                            'store': gh.cutc_store(pd, d)[1], 'operations': gh.cutc_operations(self, cd)}
        say('B11', results)
        errs = [results['a']['o1_err'], results['a']['o2_err'], results['b']['err'], results['c']['oc1_err'], results['c']['oc2_err']] + results['d']['errs']
        fails = [results['a']['o1'].get('failures'), results['a']['o2'].get('failures'), results['b']['organ'].get('failures'),
                 results['c']['oc1'].get('failures'), results['c']['oc2'].get('failures')] + results['d']['failures']
        self.assertEqual((errs, fails), ([None] * len(errs), [[]] * len(fails)))

    # ── B-12 (last: it removes a seeded policy row in this container) ─────
    def test_B12_pass_five_raising(self):
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        saved = self.side.execute("SELECT to_jsonb(p) FROM spine.send_policy p WHERE policy_key='oncall_page_ack'").fetchone()[0]
        self.side.execute("DELETE FROM spine.send_policy WHERE policy_key='oncall_page_ack'")
        self.addCleanup(lambda: self.side.execute("INSERT INTO spine.send_policy SELECT * FROM jsonb_populate_record(NULL::spine.send_policy,%s)", (json.dumps(saved),)))
        out = self._beat(fake, 'fictional-door-b12')
        ep = gh.cutc_episode(self, card)
        say('B12.pass5_raises', {'organ_key_present': 'emergency_handoff' in out, 'organ': out.get('emergency_handoff'),
                                 'err': out['errors'].get('emergency_handoff'),
                                 'committed_but_unreported': {'store_calls': gh.cutc_store(path, db_util.TENANT)[1],
                                                              'attempts': [(a['status'], a['outcome']) for a in gh.cutc_attempts(self, card)],
                                                              'episode': (ep['phase'], ep['manual_reason']),
                                                              'progress_ops': gh.cutc_operations(self, card)}})

    @classmethod
    def tearDownClass(cls):
        say('B10.scan', {'texts_scanned': len(SEEN_TEXT), 'leaks': LEAKS, 'failure_shape_violations': SHAPES})
        super().tearDownClass()


if __name__ == '__main__':
    unittest.main(verbosity=2)
