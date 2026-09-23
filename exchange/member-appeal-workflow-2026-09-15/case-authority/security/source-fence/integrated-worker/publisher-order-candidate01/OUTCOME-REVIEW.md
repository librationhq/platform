# Independent audit of paired publisher-order qualification

T0/off-cliff saved-evidence review by `/root/retention_schedule_review`, maker of
neither subjects, tests nor launchers. Only this report is written. No rerun,
target import, SQL, Docker or source edit. Both earlier RED baselines remain
unchanged.

**The candidate passes all eight methods under the same test bytes that produce
a deadlock and wrong current-clock order on the original publisher.** This is
discriminating finite qualification of the narrow cure, not universal lock
safety, complete publisher qualification or a landing verdict.

| Run | Tests | Actual result | Test / child / parent seconds |
| --- | --- | --- | --- |
| publisher-order-baseline-rehearsal/run01 | 8 | first six pass; one error and one failure; exit 1 | 3.431 / 4.458 / 25.103 |
| publisher-order-cure-rehearsal/run01 | 8 | all pass; exit 0 | 2.760 / 3.830 / 22.043 |

Neither run has skips, expected failures or unexpected successes. These finite
durations are not production performance measurements.

| Actual artifact | SHA256 |
| --- | --- |
| baseline parent-results.json | `a7d6bc38e758e7990e2bbd98dd502f74f8213176fa05c2793314dccf6c5bbdc1` |
| baseline child-results.json | `b722e62d78c99b74fbd2e3bc7d27b9bef60db10f93da6f5d187c488cc86a3851` |
| baseline tests.txt | `5e2ca49399df9b5478a8478cf39a41404dadc0e75861de70401a7223b31fc4df` |
| baseline child-terminal.txt | `dcb30ef952e2fce97a478d24529da391ab86193f4b98c245909c174e804c61a0` |
| cure parent-results.json | `1eb2ff72a678e4e2633c8cc2096146dd46407e3a5d0673bea29a508c342e62d0` |
| cure child-results.json | `58693aa97db0bb5eb1668e304d7061c7212f28b14cb397093a50df4ae05745ed` |
| cure tests.txt | `01f5ca0a55d14f44c86388a1c375f608b7d1bcb9b50865c75b30a838b653a640` |
| cure child-terminal.txt | `cb8ac88592900ce502d9de8d1da15be3a4e30253ff7fc879b9ea4bc710645894` |

I read both complete text transcripts and result records, reconstructed their
exact prepared selections and compared actual loaded origins. Both used test
`b6d72743b1216d2bde14e0b9ed09a30c1d91cfe674d01a6c6125fc6b895b3d60`,
the same eight IDs and identical 138 ordered SQL files. The only selected-module
difference is actual fold: baseline
`5fb4da854c874d358a07299a61e9d512944b1479f625bf430344196b2693f8c7`
versus cure `21c59e7467230273aaad0cd31fd1c734b3ac0312fa1ea733b622b924a235675e`.
All 63 selected origins match their actual source paths/hashes. No product
substitution or test relaxation separates the pair.

The baseline seventh test reached the real A holder, pending ratifier and B
probe observations before PostgreSQL chose the **publisher** as deadlock victim.
Its actual server DETAIL records publisher PID 1117 waiting on transaction 1162
held by ratifier 1118, while 1118 waits on transaction 1159 held by 1117; CONTEXT
is locking a tuple in `event_staging`. This is an actual cyclic wait, not a
fixture permission or observer failure. The prior seven-method baseline chose
the ratifier victim instead; both results consistently expose the same opposed
acquisition problem. No seventh-test final success assertions receive credit
for this baseline run.

The baseline eighth test independently observed publication waiting for a real
clock/actor UPDATE. After that transaction committed, publication produced the
old `[A, B]` order instead of the required current `[B, A]`. Its order assertion
failed; subsequent actor and repeat-fold assertions were not reached. The test
therefore distinguishes the stale pre-lock sort, not just deadlock behavior.

The cure's seventh schedule records publisher 1114 waiting on A's holder 1110,
ratifier 1115 waiting on publisher 1114, and probe 1116 in a **tuple** wait behind
ratifier 1115. This is the anticipated soft wait-chain edge, not proof that the
ratifier held B. The probe was canceled/joined before release. The publisher
committed; the original producer attempt gave the exact conservative
classification refusal, made no new source witness, and a separate fresh real
producer act succeeded. The fixture reports `refused_then_fresh_act`, three
sources, no database deadlock and the required `[A, B]` publication order with
valid canonical chain/exact outcomes. This does not turn the initial refusal
into success or establish an automatic retry feature.

The cure's eighth schedule then observes an actual publisher wait on the edit
owner and passes current `[B, A]` order, refreshed human actor, exact chain and
empty repeat fold. The two new success records are present only in the cure's
16-observation transcript; baseline has 14 records. Both runs preserve the six
earlier whole-method passes: actual producer/fold/human-tail behavior, ordinary
role/tenant refusal, poison/machine attribution, both late P0F01 whole-batch
rollback/retry modes, outer rollback/visibility and all four ordinary paired
order/commit/rollback schedules.

All 138 SQL commands succeeded for each run. I independently rehashed all 402
observed files per process, selected source/schema/native bindings and the saved
output hashes. Each records 437 module origins (405 file origins), 63 selected
modules and 12 packaged native images before/13 after. No input/runtime/startup
drift, cache creation or interruption is recorded. The known runtime/native
observation limits remain unchanged.

Saved cleanup evidence is complete for both fresh loopback-9855 databases:
baseline container `ed3474e5a1f17caa34216b32e5b4e0957ad7b9e7703a866154c4b0784caab974`,
label `62b3572077b34174b740c7da0635c18d`; cure container
`6b821863d7e64002f46375e6f54e32eba92e07083dfe81926c5755090b1db926`,
label `1fd016f6635c43009b00299464dd317a`. Both inspections match exact identity,
cached image, loopback binding and resource limits with no host bind mount.
Both children were reaped; each exact-ID removal succeeded and its subsequent
owned-name listing was empty. No fresh inspection or cleanup was run by this
reviewer.

The evidence supports this cure on the exercised READ COMMITTED overlap and
waited current-value schedules. Full receipt regressions, concurrent deletion,
other writer/isolation orders, volume cost, authenticated user authority,
protected retention, recovery/discharge, provider/send, heartbeat, signing,
canonical integration, full oracle and landing remain separate obligations.
No parked package or founder-reserved policy action is advanced here.
