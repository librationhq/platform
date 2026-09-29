"""Maker 4686's σ apparatus (scratch; never committed). Applies ONE exact
replacement to packages/spine/triage/handoff.py in the scratch worktree,
runs the witness, then journey 1 and the living loop (the E* pair), then
restores the file and proves it clean. Usage: python3 sigma.py <name>"""
import pathlib
import subprocess
import sys
import time

S = pathlib.Path(__file__).resolve().parent
WT = S / 'wt'
F = 'packages/spine/triage/handoff.py'
CLS = 'packages.spine.tests.test_governed_handoff_races.GovernedHandoffCutCDrivenPaths.'
SIGMAS = {
    'w1': ('test_P_W1_an_earlier_callback_stage_corrects_a_discovery_only_origin_once_through_the_beat',
           'if basis == "discovery_only" and earlier is not None and earlier < origin:',
           'if basis == "discovery_only" and earlier is not None and earlier > origin:'),
    'w2': ('test_P_W2_an_exception_out_of_accept_before_any_receipt_is_reconciled_and_accepted_once',
           '        _uncertain(conn, t, attempt, "callback_error")\n', ''),
    'w3': ('test_P_W3_an_exception_after_the_fake_committed_is_closed_by_lookup_in_one_commit',
           '            cur.execute("UPDATE spine.emergency_handoffs SET recovery_pending=false"\n'
           '                        " WHERE tenant_id=%s AND episode_id=%s", (t, ep))\n',
           '            pass\n'),
    'w4': ('test_P_W4_a_lost_fence_acknowledgment_after_commit_on_a_live_connection_calls_nothing_more',
           'if refused.diag.constraint_name != "eh_attempt_immutable":',
           'if refused.diag.constraint_name == "eh_attempt_immutable":'),
    'w4p': ('test_P_W4_a_lost_fence_acknowledgment_after_commit_on_a_live_connection_calls_nothing_more',
            'if not conn.closed and conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:',
            'if not conn.closed:'),
    'w5': ('test_P_W5_the_fence_capability_check_refuses_before_any_lookup',
           '                _fail("store_refused", "The prepared request does not bind its loaded authority.")\n',
           '                pass\n'),
}


def run(*cmd, **kw):
    return subprocess.run(cmd, cwd=WT, capture_output=True, text=True, **kw)


def test(target, log):
    t0 = time.monotonic()
    r = run(sys.executable, '-B', '-m', 'unittest', '-v', target,
            env={**__import__('os').environ, 'SPINE_TEST_WORKER': '4686'})
    (S / 'sigma' / log).write_text(r.stdout + r.stderr)
    tail = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith(('Ran ', 'OK', 'FAILED'))]
    print(f'{log}: rc={r.returncode} wall={time.monotonic() - t0:.0f}s | ' + ' | '.join(tail), flush=True)


def main(name):
    method, old, new = SIGMAS[name]
    (S / 'sigma').mkdir(exist_ok=True)
    path = WT / F
    text = path.read_text()
    assert text.count(old) == 1, (name, text.count(old))
    path.write_text(text.replace(old, new))
    diff = run('git', 'diff', '-U0', '--', F).stdout
    (S / 'sigma' / f'sigma_{name}.diff').write_text(diff)
    print(f'sigma {name}: hunks={sum(1 for l in diff.splitlines() if l.startswith("@@"))}', flush=True)
    try:
        test(CLS + method, f'{name}_witness.log')
        test('packages.spine.tests.test_journey_1_member_reports', f'{name}_journey1.log')
        test('packages.spine.tests.test_living_loop', f'{name}_living_loop.log')
    finally:
        run('git', 'checkout', '--', F)
        print(f'restored {name}: diff_quiet_rc={run("git", "diff", "--quiet", "--", F).returncode}', flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
