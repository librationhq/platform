# Member-action runtime review

T0/off-cliff, prospective exchange-only ordinary independent review. I built none of the implementation or tests. This supplements the preserved source review; it does not rewrite the candidate01 savepoint finding.

**Disposition: approved for the described single owned fictional PostgreSQL rehearsal. No actionable source or instrument blocker found. No candidate, test, Docker, database, API, or browser was executed by this reviewer.**

Exact reviewed bindings:

| Input | SHA-256 |
| --- | --- |
| `run_db.py` | `04d4a53b88e6ec2fdf0ebb66f27b049633410726b7d555311a5eeebacc320c58` |
| `DB-BOUND-FILES.json` | `bb4cac0e48381e0aa2928678b6d59fde7672b22835f5228ce3e15535016dd275` |
| `candidate02/member_session.py` | `ece07409c151c2d9d20947f2682872469455f5e6fd03cc675ab5da6c818a0850` |
| `candidate02/member_session.patch` | `13012f3badbc89073a0447980e5d473c692fe6c45e4684a0ac91758af7c90947` |
| `tests/candidate02/test_member_action_independent.py` | `714a9b818e9f62118d9024d70c99148138abc6250afb75767acf70a508f538ec` |
| Frozen original new test module | `1a4f70470ad380162b21bea4453bd601d7cd58f8b43c4f460dfdfc726376b691` |
| Unchanged prior session test module | `d496ebb525ec74c1041c1cc735e03c018b508c289d5e0057f98492fa32f97500` |

Finite read/hash inspection independently found all 23 manifest entries stable, with 11 explicit imports and five setup SQL files. The original foundation's nine package imports are preserved except the reviewed member-session successor; the other two imports are the unchanged 17-method session suite and 13-method independent action suite. Counts were checked from parsed source without import or execution. The successful-savepoint refinement is exactly the one added inner transaction around admission in the later-revocation test; the frozen predecessor remains bound.

I read both test modules and the complete final runner. New tests check denial states, required transaction ownership, no extra identity authority or hidden commit, earlier/later revoke and disable schedules, independent-member/other-session progress, member-before-session lock ordering, narrow lock privileges, and unchanged nonlocking snapshot reads. Required waits are observed through `pg_blocking_pids`; expiry is observed with PostgreSQL's clock while a demonstrated blocker remains. Successful savepoint release retains the admission lock until outer commit. Containing-savepoint rollback releases it while the tenant owner survives, and fresh admission must then refuse the committed revocation. These are meaningful controlled schedules, not simultaneous stress testing or proof that future callers obey the admission contract.

The five setup SQL inputs are the approved two public migrations, prospective member schema, prior fictional grant fixture, and narrow member-id UPDATE grant needed for SHARE locking. The prior session suite also creates and removes its already-existing disposable deferred-failure trigger/function. There is no appeal persistence or schema expansion. Real key mutation remains trigger-refused; this fixture does not qualify production grants.

Compared with the reviewed card-recovery runner, disposal mechanics are unchanged. Worker 4335 binds only localhost:9836, uses the exact cached image with `--pull=never`, refuses a pre-existing worker, and removes only its matching owned label. The child uses explicit fictional DSNs, a replacement environment, isolated cached Python and bounded repository imports. The parent retains its 360-second main-work bound, child 120-second cap, bounded waits, TERM/KILL/reap, separately guarded final hashes, and onward labelled worker/scratch cleanup. Cancellation is recorded rather than asynchronously raised inside cleanup. Test-owned threads have bounded SQL waits and join/cancel cleanup, with the parent process-group cap as the outer bound.

Approval is limited to this instrument and identity-fence candidate. Actual results, loaded-module closure, drift and disposal still require evidence inspection after execution. It establishes neither a complete appeal service nor current full-migration, production identity/role, provider, browser, landing, or comprehensive adversarial qualification.
