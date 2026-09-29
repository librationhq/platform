"""Door 4678's timing wrapper around the cure's witness class (report-only apparatus):
runs GovernedHandoffCutCPerformerCure UNCHANGED, with timing-only wrappers around
worker.beat, gh.cutc_until (every bounded wait) and _owed_unpaged (the 10-s margin
before the first deadline). Optional CPU load: N self-terminating busy processes.
Usage: measure_4678.py <tag> <burners>"""
import json, subprocess, sys, time, unittest
from packages.spine import worker
from packages.spine.tests import db_util
from packages.spine.tests import test_governed_handoff as gh
from packages.spine.tests import test_governed_handoff_races as gr

tag, burners = sys.argv[1], int(sys.argv[2])
CUR = ['?']
rec = []
real_until, real_beat = gh.cutc_until, worker.beat
real_owed = gr.GovernedHandoffCutCPerformerCure._owed_unpaged


def until(case, sql, args, bound, what):
    t0 = time.monotonic()
    try:
        return real_until(case, sql, args, bound, what)
    finally:
        rec.append({'test': CUR[0], 'kind': 'wait', 'what': what[:48], 'bound_s': bound,
                    'took_s': round(time.monotonic() - t0, 3)})


def beat(*a, **k):
    t0 = time.monotonic()
    try:
        return real_beat(*a, **k)
    finally:
        rec.append({'test': CUR[0], 'kind': 'beat', 'took_s': round(time.monotonic() - t0, 3)})


def owed(self, episode):
    left = self.conn.execute("SELECT extract(epoch FROM first_due_at-clock_timestamp()) FROM spine.emergency_handoffs "
                             "WHERE tenant_id=%s AND episode_id=%s", (db_util.TENANT, episode)).fetchone()[0]
    rec.append({'test': CUR[0], 'kind': 'first_due_margin', 'seconds_left': round(float(left), 3), 'needs_over_s': 10})
    return real_owed(self, episode)


gh.cutc_until, worker.beat = until, beat
gr.GovernedHandoffCutCPerformerCure._owed_unpaged = owed


class Result(unittest.TextTestResult):
    def startTest(self, test):
        CUR[0] = test.id().rsplit('.', 1)[-1][:12]
        super().startTest(test)


procs = [subprocess.Popen([sys.executable, '-c', 'import time\nend=time.time()+130\nwhile time.time()<end: pass'])
         for _ in range(burners)]
suite = unittest.defaultTestLoader.loadTestsFromTestCase(gr.GovernedHandoffCutCPerformerCure)
t0 = time.monotonic()
res = unittest.TextTestRunner(verbosity=2, resultclass=Result).run(suite)
for p in procs:
    p.wait(timeout=200)
print('MEASURE', tag, json.dumps({'burners': burners, 'wall_s': round(time.monotonic() - t0, 3),
      'ran': res.testsRun, 'failures': len(res.failures), 'errors': len(res.errors)}), flush=True)
for r in rec:
    print('MREC', tag, json.dumps(r), flush=True)
sys.exit(0 if res.wasSuccessful() else 1)
