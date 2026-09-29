"""Door 4690's σ runner (scratch; never committed). Applies ONE exact
replacement to packages/spine/triage/handoff.py in the door's scratch
worktree, proves one hunk, runs the witness, then journey 1 and the living
loop (the E* pair), restores, and proves the tree clean. Usage: sigma.py <name>"""
import pathlib, subprocess, sys
D = pathlib.Path(__file__).resolve().parent
WT, F = D / 'wt', 'packages/spine/triage/handoff.py'
CLS = 'packages.spine.tests.test_governed_handoff_races.GovernedHandoffCutCDrivenPaths.'
M = {1: 'test_P_W1_an_earlier_callback_stage_corrects_a_discovery_only_origin_once_through_the_beat',
     2: 'test_P_W2_an_exception_out_of_accept_before_any_receipt_is_reconciled_and_accepted_once',
     3: 'test_P_W3_an_exception_after_the_fake_committed_is_closed_by_lookup_in_one_commit',
     4: 'test_P_W4_a_lost_fence_acknowledgment_after_commit_on_a_live_connection_calls_nothing_more',
     5: 'test_P_W5_the_fence_capability_check_refuses_before_any_lookup'}
SIGMAS = {
    # ── the maker's six, re-applied from its named hunks ──
    'm1': (1, 'if basis == "discovery_only" and earlier is not None and earlier < origin:',
              'if basis == "discovery_only" and earlier is not None and earlier > origin:'),
    'm2': (2, '        _uncertain(conn, t, attempt, "callback_error")\n', ''),
    'm3': (3, '            cur.execute("UPDATE spine.emergency_handoffs SET recovery_pending=false"\n'
              '                        " WHERE tenant_id=%s AND episode_id=%s", (t, ep))\n', '            pass\n'),
    'm4': (4, 'if refused.diag.constraint_name != "eh_attempt_immutable":',
              'if refused.diag.constraint_name == "eh_attempt_immutable":'),
    'm4p': (4, 'if not conn.closed and conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:',
               'if not conn.closed:'),
    'm5': (5, '                _fail("store_refused", "The prepared request does not bind its loaded authority.")\n',
              '                pass\n'),
    # ── the door's own, one per witness, each a different break of the same path ──
    # W1: S1 written with the wrong first due (origin + 61 s, not + 60 s).
    'd1': (1, "\"first_due_at=%s::timestamptz+interval '60 seconds' WHERE tenant_id=%s AND episode_id=%s\"",
              "\"first_due_at=%s::timestamptz+interval '61 seconds' WHERE tenant_id=%s AND episode_id=%s\""),
    # W1, row-read probe: S1 counted but never written (the count lies).
    'd1x': (1, '''            cur.execute("UPDATE spine.emergency_handoffs SET origin_at=%s,origin_basis='callback_stage',"
                        "first_due_at=%s::timestamptz+interval '60 seconds' WHERE tenant_id=%s AND episode_id=%s",
                        (earlier, earlier, t, ep))
''', '            pass\n'),
    # W2: the callback's exception escapes the organ instead of being classified U1.
    'd2': (2, '                    raise _CallbackError(type(exc).__name__) from exc\n',
              '                    raise\n'),
    # W3: the known outcome and the close of its recovery in TWO commits.
    'd3': (3, '            cur.execute("UPDATE spine.emergency_handoffs SET recovery_pending=false"\n',
              '            cur.execute("COMMIT"); cur.execute("BEGIN")\n'
              '            cur.execute("UPDATE spine.emergency_handoffs SET recovery_pending=false"\n'),
    # W4: the fence's no-sqlstate error on a live connection read as a certain rollback.
    'd4': (4, '        if not body_done or (exc.sqlstate and not conn.closed):\n'
              '            raise  # rolled back; after a call, D reconciles by lookup once the lease expires\n',
              '        if not body_done or not conn.closed:\n'
              '            raise  # rolled back; after a call, D reconciles by lookup once the lease expires\n'),
    # W5: the capability check drops its contact clause.
    'd5': (5, '                    or (request["contact_ref"], request["endpoint"]) != authority.contacts[index]\n', ''),
    # W5, narrowness probe: the capability check drops its artifact clause.
    'd5x': (5, '            if ((request["artifact_id"], request["artifact_sha256"])\n'
               '                    != (authority.artifact_id, authority.artifact_sha256)\n'
               '                    or index >= len(authority.contacts)\n',
               '            if (index >= len(authority.contacts)\n'),
}


def run(*cmd):
    return subprocess.run(cmd, cwd=WT, capture_output=True, text=True)


def main(name, witness_only=False):
    w, old, new = SIGMAS[name]
    path = WT / F
    assert run('git', 'status', '--porcelain').stdout == '', 'scratch tree not clean before σ'
    text = path.read_text()
    assert text.count(old) == 1, (name, text.count(old))
    path.write_text(text.replace(old, new))
    diff = run('git', 'diff', '-U0', '--', F).stdout
    (D / 'sigma' / f'sigma_{name}.diff').write_text(diff)
    print(f'sigma {name} (P-W{w}): hunks={sum(1 for l in diff.splitlines() if l.startswith("@@"))} '
          f'{[l for l in diff.splitlines() if l.startswith("@@")]}', flush=True)
    try:
        for target, log in ((CLS + M[w], f'sigma/{name}_witness.log'),
                            ('packages.spine.tests.test_journey_1_member_reports', f'sigma/{name}_journey1.log'),
                            ('packages.spine.tests.test_living_loop', f'sigma/{name}_living_loop.log')):
            subprocess.run([sys.executable, str(D / 'run.py'), target, log])
            if witness_only:
                break
    finally:
        run('git', 'checkout', '--', F)
        print(f'restored {name}: diff_quiet_rc={run("git", "diff", "--quiet").returncode} '
              f'porcelain_lines={len(run("git", "status", "--porcelain").stdout.splitlines())}', flush=True)


if __name__ == '__main__':
    main(sys.argv[1], witness_only=len(sys.argv) > 2)
