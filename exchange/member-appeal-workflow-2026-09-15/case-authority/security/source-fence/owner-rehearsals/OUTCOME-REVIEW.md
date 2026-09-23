# Independent expiration and stale-owner outcomes

2026-09-19. Reviewer: `/root/runtime_preflight_review`, independent of source,
test and runner makers. T0/off-cliff fictional local evidence. Only this report
was written. No rerun, target import or Docker/database action was performed;
stale records were read only after root reported that run complete.

**Confirmed: expiration passed all 8 methods; stale passed all 6 methods. No
material inconsistency found in either completed run.** Both exact inventories
match the frozen suite manifest and full test logs, with zero failures, errors,
skips, expected failures or unexpected successes.

| Run/evidence | Independently verified SHA256 |
| --- | --- |
| Expiration parent | `381d9908562e704930d40a63610964ba955d1d9a3093360e2d43c4eb1c7c3f36` |
| Expiration child | `acab12b3c5f441be5eba5166c1987efe79220ddb944f6b0678e7368b307bbaa6` |
| Expiration test log | `4b748af004ce008a95105398694aec336b451a76d6f8beb23c5e36b8b084af19` |
| Stale parent | `cd39e2876528e65f5a76837f65742e549f55baf8a7f775f265bdc5c411ae08fd` |
| Stale child | `7c5e52809377a46c25b9970c09de70ca9073d5077e568c0c9b589e64f75582a5` |
| Stale test log | `5f8e21e558cef992df20addf54c871ef1815e4c322c8077440bbd6c38155a130` |

The wrapper remains `4eeb236c122db3c3573f0a756344bad7bee4a1511c0f8dbbbf119945329f7af3`,
the suite manifest `504fbfea4ca495d66c9e3865545db43948efd94ba8de36dd4390a0cab3aa1764`,
and readiness review `bd4056132889c4633bce8d0713b1ce948406a4659165c7d835f527a2c9ffd0c8`.
Both outcome scopes retain the correct suite, originating driver/spans and
manifest digest. Selected imports and actual origins match their respective
finite source selections, including expiration's extracted `_expire`.

Expiration's log reports 8 tests in 1.075 seconds. Against the read test bodies,
the result supports actual ending/suppression while preserving sending and
discharged rows, exact cutoff exclusions, entry refusal, source/notice lock
ordering with current-row rechecks, durable earlier endings across the
discriminating deferred failure, duplicate-worker idempotence, and caller-owned
batch rollback. Worker cutoff reuse remains source-established rather than a
separately recorded cutoff-comparison measurement.

Stale's log reports 6 tests in 0.985 seconds. Its result supports all three
opening arms, exact task/event/axis payloads and per-opening commits, caller
preservation, source-before-FK ordering, the existing terminal-race refusal,
late/deferred rollback with committed-prefix preservation, duplicate opening
idempotence and direct-helper ownership. Empty contaminated/no-fence sweeps
remain explicitly non-readiness observations. Neither suite makes structural
fixtures into authentic approval/assignment producers.

Each run applied exactly its 132 normalized schema entries plus its own fixture
in order, with 133 successful psql commands. All 143 expiration and 146 stale
prepared references remain stable. Independently rehashed observed files:
294 expiration and 293 stale, zero changes. All 331/330 module origins are
selected sources or trusted stdlib, with matching observations and no bytecode
or outside origins. Each run's 12 packaged native images are bound and unchanged
before/after. All reported input/runtime/startup drift lists are empty, all
three cache paths remain absent, and both child terminals are empty with their
recorded hashes. Parent output hashes match the actual child/test files.

The databases were separate: loopback ports 9843 and 9844, different unique
owner labels, and different container IDs. Both pre-use/cleanup inspections
match their owned identity; successful `rm -f -v` is followed by an empty exact
name query in each run. Both children exited zero and were reaped. No handled
interruption is recorded; finalization cutoffs are present. Parent elapsed
times were 21.075477625010535 and 19.12992270803079 seconds. Initial readiness
probes reported startup before becoming ready; no SQL/test failure was skipped.
Root separately reported sessions 16085 and 39889 consumed with exit zero.

This qualifies the selected local ownership contracts. Full worker/caller
integration, stale-enumeration freshness and human-resolution debt, all-writer
ordering, provider delivery, protected storage, ambiguous network commits,
sealing/proof, migration slots and platform completion remain outside it. No
landing or comprehensive adversarial pass is established by these results.
