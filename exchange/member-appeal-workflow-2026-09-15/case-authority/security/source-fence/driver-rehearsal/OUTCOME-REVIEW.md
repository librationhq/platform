# Independent source-fence driver outcome

2026-09-19. Reviewer: `/root/runtime_preflight_review`, independent of source,
test and runner makers. T0/off-cliff fictional local evidence. This review
performed static reads/hashes only and wrote only this report; no rerun,
dependency import or Docker/database action.

**Confirmed: all 18 exact source-fence methods passed in the actual PostgreSQL
rehearsal. No material outcome inconsistency found.**

| Evidence | Independently verified SHA256 |
| --- | --- |
| Runner | `3a47a6359a49d423d4161c0605310dc4912bfc8b21416a10d1bc63e8adbb88ef` |
| Selection | `a516c6e8c88b21eb15f7dd17482fa90427bdc1cda35edcf6eb8ea6e787350854` |
| Readiness review | `61b022ab712eaed1ef2e306657bd5cf4974edad0f0ecc6587a11598a693e4941` |
| `run01/parent-results.json` | `02f2bf88847d72b2d4f746c0d565664798432e55c07c2e313b4006bb1b311afd` |
| `run01/child-results.json` | `dc2aaf364ed2d0765ce5c5fcc22169d818a63ffb0f4be52661d7bb27caa1e3ec` |
| `run01/tests.txt` | `d21e30af59065fbb0057eac19a2a4af0abd0cbe57235f0079fe81f7619e17d50` |

Read the complete test log and parsed both records. The log contains all 18
selected names, each `ok`, with `Ran 18 tests in 1.791s` and `OK`. The child
inventory matches the frozen selection exactly and records zero failures,
errors, skips, expected failures and unexpected successes.

Against the previously read bodies, this supports the finite tested shared
writer/exclusive admission behavior, observed real lock ordering, rollback and
re-entry, missing/stale context refusal, enabled statement guards, ordinary-role
RLS and key privileges, and captured intake/envelope/route/triage writer paths.
The role assertion runs for every method. Lock evidence consists of the
reviewed assertions against actual blocking PIDs and database state, not an
independent general-purpose SQL trace. The shred case establishes that tested
primitive's content scrub, not protected retention or a proof seal.

The parent import selection exactly matches the frozen legacy imports with
only the declared typed-tenancy substitution. Actual `packages.spine.tenancy`
origin and bytes are the selected `bbd3d8f...a6cc` candidate. All 129 applied SQL
entries match the original order and digests, with 129 successful psql calls.
All 147 selected import/SQL references still match. Three startup readiness
probes returned 2 before the successful probe; no SQL or test failure was
hidden by that expected startup retry.

Both records report no input/runtime/startup drift or created cache. I rehashed
all 307 observed runtime files with zero changes, checked all 342 module-origin
records against selected files or trusted stdlib, and found no bytecode or
outside origin. Every file-bearing module has a matching observation. All 12
packaged native images match their bindings and remain identical before/after.
Both cache paths remain absent. The empty child terminal, test log and child
record hashes match the parent record.

The recorded cached image is the selected Linux ARM64 image. Before use and
cleanup, inspected name, owner label, image and ID agree, with the sole binding
`127.0.0.1:9842`. The owned container
`1b08bd66b4c370697de3621e40a39c6bb6e40463bcf37ad9ab2b927f06638c38`
was removed successfully with `rm -f -v`; the following exact-name query is
empty. The parent records child exit zero and reaping, no interruption, the
completion cutoff and 21.37400033301674 seconds elapsed. Root separately
reported session 62164 consumed with exit zero; that tool observation was not
repeated by this reviewer.

This is new evidence from the fresh driver/runtime; the previous failed run
remains historical evidence. It does not qualify the complete writer
population, protected storage/retention, operator authority, public acceptance,
latency, proof sealing, migration slots, a landing or the whole platform. It
does not open the separate comprehensive adversarial pass.
