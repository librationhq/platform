"""DOOR 4679 — re-check of maker 4680's cure (scratch apparatus, never product).

Run from the scratch worktree named by DOOR4679_WT on worker 4679. Reuses the
governed modules' fixtures and the maker's own apparatus (CutCWatch via
`cutc_watch`, CutCUnsentCommit via the cure class's `_unsent`). Fictional data
only; no clock override; no trigger disablement; no acceptance_ method.
DOOR4679_SIGMA=1 selects the σ-probe class (run only on a tree carrying the
door's fault hunk); otherwise the unmodified-tip class runs.
"""
import importlib, json, os, re, sys, threading, time, unittest
from unittest.mock import patch
from uuid import uuid4

WT = os.environ['DOOR4679_WT']
sys.path.insert(0, WT)

import psycopg
from psycopg.conninfo import make_conninfo

from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh
from packages.spine.tests import test_governed_handoff_races as gr

assert db_util.WORKER == 4679 and db_util.PORT == 10180, (db_util.WORKER, db_util.PORT)
NOT_FICTIONAL = 'HandoffRefused: This handoff unit serves the fictional enclosure only.'
UNPAGED_TEXT = "h.page_status='not_due'"          # only pass 5's owed nomination carries this
OWED_REREAD = 'SELECT h.card_id,h.page_status FROM spine.emergency_handoffs h'
SHAPES = []


def say(tag, value):
    print('DOOR4679 ' + tag + ' ' + json.dumps(value, default=str, sort_keys=True), flush=True)


def organ(out):
    return out.get('emergency_handoff') if isinstance(out, dict) else None


def shape_check(out):
    for f in (organ(out) or {}).get('failures', []):
        if (set(f) - {'episode_id', 'card_id', 'page_id', 'error'}) or not re.fullmatch(r'[A-Za-z_]+', str(f.get('error'))):
            SHAPES.append(f)


class _Base(unittest.TestCase):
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

    def _typed(self, card):
        with self.conn.transaction():
            self.conn.execute('SET LOCAL ROLE spine_app')
            return str(self.conn.execute('INSERT INTO spine.emergency_handoffs(tenant_id,card_id) VALUES(%s,%s) '
                                         'RETURNING episode_id', (db_util.TENANT, card)).fetchone()[0])

    def _oncall(self, ref='fictional-door-oncall-rc', tenant=None):
        self.side.execute('INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) VALUES(%s,%s)', (tenant or db_util.TENANT, ref))

    def _flag(self, value, tenant=None, conn=None):
        return (conn or self.side).execute('UPDATE spine.tenants SET synthetic=%s WHERE tenant_id=%s',
                                           (value, tenant or db_util.TENANT)).rowcount

    def _census(self, tenant=None):
        t = tenant or db_util.TENANT
        q = lambda sql: self.side.execute(sql, (t,)).fetchone()[0]
        return {'episodes': q('SELECT count(*) FROM spine.emergency_handoffs WHERE tenant_id=%s'),
                'pages': q("SELECT count(*) FROM spine.pages WHERE tenant_id=%s AND subject_kind='emergency_handoff'"),
                'page_sent': q("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='page.sent' AND payload->>'subject_kind'='emergency_handoff'"),
                'unconfigured': q("SELECT count(*) FROM spine.emergency_handoffs WHERE tenant_id=%s AND page_status='unconfigured_contact'"),
                'progress': q("SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND literal='redirect.handoff_progress'"),
                'attempts': q('SELECT count(*) FROM spine.emergency_handoff_attempts WHERE tenant_id=%s')}

    def _watch(self, **hooks):
        conn = gr.cutc_watch(db_util.DSN, db_util.TENANT, **hooks)
        self.addCleanup(conn.close)
        return conn

    def _beat_on(self, conn, adapter, claimant, tenant=None, **kw):
        from packages.spine.worker import beat
        out = beat(conn, tenant_id=tenant or db_util.TENANT, adapter=adapter, claimant=claimant, **kw)
        shape_check(out)
        return out

    def _first_due_far(self):
        return self.side.execute("SELECT bool_and(first_due_at>clock_timestamp()+interval '10 seconds') "
                                 'FROM spine.emergency_handoffs WHERE tenant_id=%s', (db_util.TENANT,)).fetchone()[0]


class RecheckOnTheTip(_Base):
    # ── (a) the enclosure at every flip point ────────────────────────────
    def test_F2_flag_flipped_after_entry_before_pass_one(self):
        self._oncall()
        _, card = gh.cutc_card(self)                       # undiscovered: pass 1 has work
        path, fake = gh.cutc_fake(self)
        fired = []

        def before(text):
            if not fired and "c.overlay='contact_attempted'" in text:   # pass 1's nomination; no lock held
                fired.append(self._flag(False))
        conn = self._watch(before_statement=before)
        c0 = self._census()
        out = self._beat_on(conn, fake, 'fictional-door-f2')
        say('F2.after_entry_before_pass1', {'fired': fired, 'err': out['errors'].get('emergency_handoff'),
                                            'organ': organ(out), 'census_before': c0, 'census_after': self._census()})
        self.assertEqual((fired, out['errors'].get('emergency_handoff'), self._census()), ([1], NOT_FICTIONAL, c0))

    def test_F3_flag_flipped_between_two_pass_five_rows(self):
        self._oncall()
        cards = [gh.cutc_card(self)[1] for _ in range(2)]
        eps = [self._typed(c) for c in cards]
        self.assertTrue(self._first_due_far())
        state = {'armed': False, 'begins': 0, 'fired': []}

        def before(text):
            if UNPAGED_TEXT in text:
                state['armed'] = True

        def begin():
            if state['armed']:
                state['begins'] += 1
                if state['begins'] == 2 and not state['fired']:   # between row 1's COMMIT and row 2's BEGIN
                    state['fired'].append(self._flag(False))
        conn = self._watch(before_statement=before, before_begin=begin)
        c0 = self._census()
        out = self._beat_on(conn, None, 'fictional-door-f3')
        paged = [r[0] for r in self.side.execute("SELECT subject_id::text FROM spine.pages WHERE tenant_id=%s AND subject_kind='emergency_handoff'", (db_util.TENANT,)).fetchall()]
        say('F3.between_two_pass5_rows', {'state': state, 'err': out['errors'].get('emergency_handoff'),
                                          'organ_pages': (organ(out) or {}).get('pages'), 'organ_failures': (organ(out) or {}).get('failures'),
                                          'census_before': c0, 'census_after': self._census(), 'paged': paged,
                                          'first_row_paged': paged == [self.side.execute('SELECT episode_id::text FROM spine.emergency_handoffs WHERE tenant_id=%s ORDER BY coalesce(first_due_at,origin_at),episode_id LIMIT 1', (db_util.TENANT,)).fetchone()[0]]})
        self.assertEqual((len(paged), out['errors'].get('emergency_handoff')), (1, NOT_FICTIONAL))

    def test_F5_flag_flipped_inside_a_pass_five_transaction_waits_for_it(self):
        self._oncall()
        cards = [gh.cutc_card(self)[1] for _ in range(2)]
        eps = [self._typed(c) for c in cards]
        flipper = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(flipper.close)
        watch = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(watch.close)
        state = {'started': False, 'waited': None, 'thread': None}

        def before(text):
            if OWED_REREAD in text and not state['started']:   # inside row 1's transaction, after PRE and ROWS
                state['started'] = True
                state['thread'] = threading.Thread(target=self._flag, args=(False, None, flipper))
                state['thread'].start()
                deadline = time.monotonic() + 5
                while time.monotonic() < deadline:
                    if watch.execute('SELECT EXISTS(SELECT 1 FROM pg_locks WHERE pid=%s AND NOT granted)',
                                     (flipper.info.backend_pid,)).fetchone()[0]:
                        state['waited'] = True
                        break
                    time.sleep(0.02)
        conn = self._watch(before_statement=before)
        out = self._beat_on(conn, None, 'fictional-door-f5')
        state['thread'].join(20)
        paged = [r[0] for r in self.side.execute("SELECT subject_id::text FROM spine.pages WHERE tenant_id=%s AND subject_kind='emergency_handoff'", (db_util.TENANT,)).fetchall()]
        say('F5.inside_a_pass5_transaction', {'flip_waited_on_the_transaction': state['waited'], 'flip_thread_done': not state['thread'].is_alive(),
                                              'synthetic_now': self.side.execute('SELECT synthetic FROM spine.tenants WHERE tenant_id=%s', (db_util.TENANT,)).fetchone()[0],
                                              'err': out['errors'].get('emergency_handoff'), 'organ_pages': (organ(out) or {}).get('pages'),
                                              'paged': len(paged), 'census_after': self._census()})
        self.assertEqual((state['waited'], len(paged), out['errors'].get('emergency_handoff')), (True, 1, NOT_FICTIONAL))

    # ── the entry check itself ──────────────────────────────────────────
    def test_E_the_entry_check_cannot_be_fooled(self):
        res = {}
        ghost = str(uuid4())                               # (i) no tenant row at all
        with gh.cutc_on(self, ghost):
            out = self._beat_on(self.conn, None, 'fictional-door-e1', tenant=ghost)
            res['i_no_tenant_row'] = {'err': out['errors'].get('emergency_handoff'), 'organ_present': 'emergency_handoff' in out}
        try:                                               # (ii) a NULL flag
            self.side.execute('UPDATE spine.tenants SET synthetic=NULL WHERE tenant_id=%s', (db_util.TENANT,))
            res['ii_null_flag'] = 'ACCEPTED'
        except psycopg.Error as exc:
            res['ii_null_flag'] = f'{type(exc).__name__} {exc.sqlstate}'
        # (iii) a session set to campus A asked to run campus B (both synthetic, both owing a page)
        self._oncall()
        _, card_a = gh.cutc_card(self)
        self._typed(card_a)
        b = self._second_tenant()
        with gh.cutc_on(self, b):
            _, card_b = gh.cutc_card(self)
            self._typed(card_b)
        self._oncall(tenant=b)
        ca, cb = self._census(), self._census(b)
        out = self._beat_on(self.conn, None, 'fictional-door-e3', tenant=b)      # GUC is A, tenant_id is B
        res['iii_session_is_A_beat_is_B'] = {'err': out['errors'].get('emergency_handoff'), 'organ_present': 'emergency_handoff' in out,
                                             'A_unchanged': self._census() == ca, 'B_unchanged': self._census(b) == cb}
        # (iv) an unreadable session tenant
        bad = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(bad.close)
        bad.execute("SELECT set_config('app.tenant_id','not-a-campus',false)")
        out = self._beat_on(bad, None, 'fictional-door-e4')
        res['iv_unreadable_guc'] = {'err': (out['errors'].get('emergency_handoff') or '')[:90], 'organ_present': 'emergency_handoff' in out,
                                    'A_unchanged': self._census() == ca}
        say('E.entry_check', res)

    # ── R3: one row contends, one is confirmed under the nomination, one is paged ──
    def test_R3a_contention_a_raced_confirmation_and_a_page(self):
        self._oncall()
        cards = [gh.cutc_card(self)[1] for _ in range(3)]
        eps = [self._typed(c) for c in cards]
        order = [r[0] for r in self.side.execute('SELECT episode_id::text FROM spine.emergency_handoffs WHERE tenant_id=%s '
                                                 'ORDER BY coalesce(first_due_at,origin_at),episode_id', (db_util.TENANT,)).fetchall()]
        x, y, z = order
        card_of = dict(zip(eps, cards))
        holder = psycopg.connect(db_util.DSN)
        self.addCleanup(holder.close)
        holder.execute('SELECT 1 FROM spine.emergency_handoffs WHERE tenant_id=%s AND episode_id=%s FOR UPDATE', (db_util.TENANT, x))
        released = threading.Event()

        def release():
            released.set()
            holder.close()
        timer = threading.Timer(15, release)
        timer.start()
        self.addCleanup(timer.cancel)
        state = {'armed': False, 'confirmed': None}

        def before(text):
            if UNPAGED_TEXT in text:
                state['armed'] = True

        def begin():
            if state['armed'] and state['confirmed'] is None:   # after the nomination, before row 1's BEGIN
                r = gh.cutc_post(self, '/cards/' + card_of[y] + '/handoff-confirmed', gh.CUTC_CONFIRM)
                state['confirmed'] = r.status_code
        conn = self._watch(before_statement=before, before_begin=begin)
        out = self._beat_on(conn, None, 'fictional-door-r3a')
        returned_before_release = not released.is_set()
        paged = [r[0] for r in self.side.execute("SELECT subject_id::text FROM spine.pages WHERE tenant_id=%s AND subject_kind='emergency_handoff'", (db_util.TENANT,)).fetchall()]
        phases = dict(self.side.execute('SELECT episode_id::text,phase FROM spine.emergency_handoffs WHERE tenant_id=%s', (db_util.TENANT,)).fetchall())
        o = organ(out) or {}
        say('R3a', {'returned_before_release': returned_before_release, 'confirm_status': state['confirmed'],
                    'contention': o.get('contention'), 'pages': o.get('pages'), 'failures': o.get('failures'),
                    'err': out['errors'].get('emergency_handoff'), 'paged_is_z_only': paged == [z],
                    'phase_x_y_z': [phases[x], phases[y], phases[z]]})
        self.assertEqual((returned_before_release, o.get('contention'), o.get('pages'), o.get('failures'), paged),
                         (True, 1, {'sent': 1, 'unconfigured': 0, 'stale': 0}, [], [z]))

    def test_R3b_a_guard_refusal_on_each_row_is_isolated_and_named(self):
        self._oncall('fictional-door-oncall-a')
        cards = [gh.cutc_card(self)[1] for _ in range(2)]
        eps = [self._typed(c) for c in cards]
        fired = []

        def before(text):
            if UNPAGED_TEXT in text and not fired:   # after the config read: the on-call contact changes
                fired.append(self.side.execute("UPDATE spine.oncall_contacts SET contact_ref='fictional-door-oncall-b' WHERE tenant_id=%s",
                                               (db_util.TENANT,)).rowcount)
        conn = self._watch(before_statement=before)
        out = self._beat_on(conn, None, 'fictional-door-r3b')
        o = organ(out) or {}
        again = self._beat_on(self.conn, None, 'fictional-door-r3b')
        say('R3b', {'fired': fired, 'failures': o.get('failures'), 'failure_ids_are_the_episodes': sorted(f.get('episode_id') for f in o.get('failures', [])) == sorted(eps),
                    'pages': o.get('pages'), 'contention': o.get('contention'), 'err': out['errors'].get('emergency_handoff'),
                    'next_beat_pages': (organ(again) or {}).get('pages'), 'census_after_next': self._census()})

    # ── R2: two workers on one campus, pass 4 and pass 5 on the same late episodes ──
    def test_R2_two_workers_one_campus_no_deadlock(self):
        self._oncall()
        gh.cutc_ratify(self)
        cards = [gh.cutc_card(self)[1] for _ in range(3)]
        for c in cards:
            self._typed(c)                                    # queued, due; nobody beats yet
        path, fake = gh.cutc_fake(self)
        gh.cutc_until(self, 'SELECT bool_and(first_due_at<clock_timestamp()) FROM spine.emergency_handoffs WHERE tenant_id=%s',
                      (db_util.TENANT,), 75, 'every first deadline passed')
        results, go = {}, threading.Barrier(2)

        def run(name):
            conn = gr.cutc_app(db_util.TENANT)
            try:
                go.wait(10)
                from packages.spine.worker import beat
                results[name] = beat(conn, tenant_id=db_util.TENANT, adapter=fake, claimant='fictional-door-' + name)
            except Exception as exc:  # noqa: BLE001
                results[name] = {'raised': f'{type(exc).__name__}: {exc}'}
            finally:
                conn.close()
        threads = [threading.Thread(target=run, args=(n,)) for n in ('w1', 'w2')]
        for t in threads:
            t.start()
        for t in threads:
            t.join(90)
        rec, calls = gh.cutc_store(path, db_util.TENANT)
        facts = self.side.execute("SELECT payload->>'operation',count(*) FROM spine.event_staging WHERE tenant_id=%s "
                                  "AND literal='redirect.handoff_progress' AND payload->>'operation' IN ('deadline_missed','outcome_observed') "
                                  'GROUP BY 1 ORDER BY 1', (db_util.TENANT,)).fetchall()
        view = {n: {'err': r.get('errors', {}).get('emergency_handoff') if 'errors' in r else r.get('raised'),
                    'o': {k: (organ(r) or {}).get(k) for k in ('claimed', 'entered', 'accepted', 'deadline_missed', 'contention', 'failures', 'pages', 'held')}}
                for n, r in results.items()}
        for r in results.values():
            shape_check(r)
        text = json.dumps(results, default=str)
        say('R2.two_workers', {'alive': [t.is_alive() for t in threads], 'workers': view, 'store_calls': calls, 'receipts': len(rec),
                               'census': self._census(), 'progress_ops': facts, 'deadlock_seen': '40P01' in text or 'eadlock' in text})

    # ── R6: the world path, driven through run_forever ──────────────────
    def test_R6_the_closed_connection_is_reconnected_by_run_forever(self):
        from packages.spine import worker
        from packages.spine.triage import handoff
        gh.cutc_ratify(self)
        _, card = gh.cutc_card(self)
        path, fake = gh.cutc_fake(self)
        counts = gh.cutc_counting(fake)
        idle_calls = []
        real_idle = handoff._unless_idle

        def counted_idle(conn):
            idle_calls.append(None if conn.closed else conn.info.transaction_status.name)
            return real_idle(conn)
        connects, beats = [], []
        real_connect, real_beat = worker._connect, worker.beat

        def connect(dsn, tenant_id):
            connects.append(len(connects))
            if len(connects) == 1:
                return gr.GovernedHandoffCutCPerformerCure._unsent(self, lambda seen: any('eh_validate_entry' in s for s in seen))
            return real_connect(dsn, tenant_id)

        def counted_beat(conn, **kw):
            try:
                out = real_beat(conn, **kw)
                beats.append({'returned': organ(out)})
                return out
            except Exception as exc:
                beats.append({'raised': f'{type(exc).__name__}: {exc}'})
                raise
            finally:
                if len(beats) >= 2:
                    worker._STOPPING = True
        started = time.monotonic()
        try:
            with patch.object(worker, '_connect', connect), patch.object(worker, 'beat', counted_beat), \
                    patch.object(handoff, '_unless_idle', counted_idle):
                last = worker.run_forever(db_util.DSN, tenant_id=db_util.TENANT, interval=1, adapter=fake, claimant='fictional-door-r6')
        finally:
            worker._STOPPING = False
        att = gh.cutc_attempts(self, card)
        say('R6.run_forever', {'connects': len(connects), 'beats': beats, 'unless_idle_saw': idle_calls, 'seconds': round(time.monotonic() - started, 1),
                               'python_calls': dict(counts), 'store_calls': gh.cutc_store(path, db_util.TENANT)[1],
                               'attempts': [(a['status'], a['outcome'], a['result_provenance'], a['outbox']['state']) for a in att],
                               'last_organ_err': last.get('errors', {}).get('emergency_handoff')})

    @classmethod
    def tearDownClass(cls):
        say('SHAPES', SHAPES)
        super().tearDownClass()


class SigmaFaultAtCommit(_Base):
    """Runs ONLY on a scratch tree carrying the door's `_door4679_fault` hunk:
    a genuine server-side refusal of the COMMIT of B, of the fence, or of a
    pass-5 page transaction — a deferred UNIQUE violation (23505), a deferred
    trigger outliving statement_timeout (57014), or one waiting on an
    advisory lock past lock_timeout (55P03)."""

    def _probe(self, site, kind, fake, card, path, counts):
        from packages.spine.triage import handoff
        calls = []
        real_idle = handoff._unless_idle

        def counted_idle(conn):
            calls.append(None if conn.closed else conn.info.transaction_status.name)
            return real_idle(conn)
        holder = None
        if kind == 'lock':
            holder = psycopg.connect(db_util.DSN, autocommit=True)
            holder.execute('SELECT pg_advisory_lock(4679467)')
        try:
            with patch.dict(os.environ, DOOR4679_FAULT=site + ':' + kind), patch.object(handoff, '_unless_idle', counted_idle):
                out = self._beat_on(self.conn, fake, 'fictional-door-sigma')
        finally:
            if holder is not None:
                holder.close()
        o = organ(out) or {}
        return {'conn_closed': self.conn.closed, 'conn_status': None if self.conn.closed else self.conn.info.transaction_status.name,
                'unless_idle_called': calls, 'err': out['errors'].get('emergency_handoff'),
                'other_organ_errors': sorted(k for k in out['errors'] if k != 'emergency_handoff'),
                'o': {k: o.get(k) for k in ('claimed', 'entered', 'accepted', 'contention', 'failures', 'pages')},
                'python_calls': dict(counts), 'store_calls': gh.cutc_store(path, db_util.TENANT)[1],
                'attempts': [(a['status'], a['uncertainty_cause'], a['outbox']['state']) for a in gh.cutc_attempts(self, card)]}

    def test_S1_commit_refusals_at_B(self):
        for kind in ('unique', 'timeout', 'lock'):
            campus = self._second_tenant()
            with gh.cutc_on(self, campus), self.subTest(kind=kind):
                gh.cutc_ratify(self)
                _, card = gh.cutc_card(self)
                path, fake = gh.cutc_fake(self)
                counts = gh.cutc_counting(fake)
                res = self._probe('intent', kind, fake, card, path, counts)
                nxt = self._beat_on(self.conn, fake, 'fictional-door-sigma')
                res['next_beat'] = {'store_calls': gh.cutc_store(path, campus)[1], 'python_calls': dict(counts), 'err': nxt['errors'].get('emergency_handoff')}
                say('S1.intent.' + kind, res)

    def test_S2_commit_refusals_at_the_fence(self):
        campuses = []
        for kind in ('unique', 'timeout', 'lock'):
            campus = self._second_tenant()
            with gh.cutc_on(self, campus):
                gh.cutc_ratify(self)
                _, card = gh.cutc_card(self)
                path, fake = gh.cutc_fake(self)
                counts = gh.cutc_counting(fake)
                res = self._probe('enter', kind, fake, card, path, counts)
                say('S2.enter.' + kind, res)
                campuses.append((kind, campus, card, path, fake, counts))
        gh.cutc_leases_expired(self, [c[1] for c in campuses])
        for kind, campus, card, path, fake, counts in campuses:
            with gh.cutc_on(self, campus):
                out = self._beat_on(self.conn, fake, 'fictional-door-sigma')
                say('S2.enter.' + kind + '.after_lease', {'python_calls': dict(counts), 'store_calls': gh.cutc_store(path, campus)[1],
                                                          'attempts': [(a['status'], a['outcome'], a['result_provenance']) for a in gh.cutc_attempts(self, card)],
                                                          'err': out['errors'].get('emergency_handoff')})

    def test_S3_a_page_whose_commit_is_refused_is_still_counted_sent(self):
        self._oncall()
        _, card = gh.cutc_card(self)
        self._typed(card)
        with patch.dict(os.environ, DOOR4679_FAULT='page:unique'):
            out = self._beat_on(self.conn, None, 'fictional-door-sigma')
        o = organ(out) or {}
        say('S3.page_commit_refused', {'pages_reported': o.get('pages'), 'failures': o.get('failures'), 'err': out['errors'].get('emergency_handoff'),
                                       'census': self._census()})

    @classmethod
    def tearDownClass(cls):
        say('SHAPES', SHAPES)
        super().tearDownClass()


if __name__ == '__main__':
    name = 'SigmaFaultAtCommit' if os.environ.get('DOOR4679_SIGMA') == '1' else 'RecheckOnTheTip'
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(globals()[name])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
