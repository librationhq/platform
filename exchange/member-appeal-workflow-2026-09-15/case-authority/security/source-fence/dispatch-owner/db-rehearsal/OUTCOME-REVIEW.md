# Independent dispatch database outcome review

2026-09-19. Reviewer: `/root/runtime_preflight_review`, independent of runner,
candidate and test makers. T0/off-cliff, fictional local evidence. This review
performed only static reads/hashes and changed only this report; no rerun,
dependency import or Docker/database action.

**Confirmed: all six frozen dispatch ownership methods passed in the actual
PostgreSQL rehearsal, with no material outcome inconsistency found.**

| Evidence | Independently verified SHA256 |
| --- | --- |
| Runner | `c264a47e9c80a48a547bf2e317f86aed46b8e07dbb84ecd1f81cda86b481f508` |
| Readiness review | `39ea936599cc14c09a02feb07ad96adb3db8bd8fa0a0821e158c45820487e289` |
| `run01/parent-results.json` | `a8c8ee24d356e003e7c3ac4845e48d7facc36dd2579b8a1388b8fb2a92a69436` |
| `run01/child-results.json` | `61ba84a3b9fa5a4a0583e6e521083b1f7146e3e223382f1cd137c6d20ce8411f` |
| `run01/tests.txt` | `441cafe7d79a0c78f28dc58eb6410b5c6cd603964c718cf624a4341f300052af` |

The complete test log names the exact six methods in the reviewed inventory,
in unittest's sorted order, each `ok`: 6 tests in 6.385 seconds, `OK`. The child
record matches, with zero failures, errors, skips, expected failures or
unexpected successes. These are actual results, not preparation counts.

Against the already read test bodies, these passes establish the specific
assertions for entry and inherited-context refusal; zero-recipient preparation
and adapter entry after real commit/closure; observed PostgreSQL source and
downstream lock ordering plus other-tenant isolation; replacement/duplicate
claim preservation; distinct late-SQL, deferred-COMMIT and injected post-close
durability; and final lease/token refusal after the context body's observed
wait. The ordinary-role and function-identity assertions run in every setUp.
Lock evidence is the reviewed assertions observing real blocking PIDs/queries,
not a claim of a separately retained general database trace.

The applied SQL list exactly equals all 135 manifest-selected schemas followed
by the fixture. All 136 psql invocations succeeded with the reviewed arguments.
All preparation input references still match their hashes. Three initial
`pg_isready` probes returned 2 while PostgreSQL started; the fourth returned 0.
These expected readiness observations did not replace a failed SQL/test result.

Both records report no input/runtime/startup drift or created cache. I rehashed
all 302 observed runtime files: zero changes. All 340 module-origin records
match selected files or the trusted stdlib, with no bytecode or outside origin;
each file-bearing module has a matching observation. The 12 bound native
images are identical before and after tests. Both cache paths remain absent.
The empty child terminal and child/test hashes match the parent record.

The command record establishes the selected cached Linux ARM64 image, one
`127.0.0.1:64876` binding and matching name/owner label/container ID before use
and cleanup. The same owned ID
`dea50bb9de0211723a1134463f6d9412fc2c15aa57f0a312ec2b686725666b74`
was removed successfully with `rm -f -v`; the following exact-name query returned
empty. The parent records child exit zero and reaping, no interruption, the
finalization cutoff, and elapsed time 26.95744037500117 seconds. Root separately
reported exec session 30938 consumed with exit zero; I did not rerun or poll it.

This qualifies the selected ownership contracts and extracted send path under
these structural fictional fixtures. It does not qualify full worker/module
integration, real rendering/signing, correction-origin production, provider
acceptance, natural process death or ambiguous commit, fan-out scale, wire-time
revocation, migration slots, a landing, or the complete platform. Context-level
lease/epoch cases remain context-level evidence. The separate comprehensive
adversarial pass has not been opened by this ordinary verification.
