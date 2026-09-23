# Independent run01 outcome audit

2026-09-19 · runtime_preflight_review · saved-evidence audit only. No rerun, database contact, target import or input change.

**RED, preserved.** All fourteen selected methods entered. Thirteen completed cleanly; `test_invalid_latest_published_human_never_exposes_older_or_machine_choice` failed during its second subcase's setup. Unittest recorded one failure, zero errors/skips/expected failures/unexpected successes, in 6.417 seconds. The whitespace-only human-ref verification assertion was never reached. The suite is not qualified by the thirteen clean methods.

## Failure and correction to the earlier static assessment

The traceback is exact: second actor `{'type': 'human', 'ref': '   '}` → `ready_human()` → its first `fold_actual()` → asserted `quarantined == 0`, observed `1`. This is not a failed verification refusal assertion.

The precise source mechanism supports cross-subcase fixture contamination. The first subcase's deliberately structural `publish` helper inserts an event at `max(seq)+1` and sets that raw staging row `folded=true`, but does not advance `chain_state`. Both subcases share the method's tenant. The next `ready_human()` invokes the real publisher, which uses `chain_state.head_seq+1`; the schema has `UNIQUE(tenant_id,seq)`. Thus the manual event occupies the next real sequence, and the new human staging row encounters the publisher's poison/quarantine path. It would be inaccurate to say the previously manually published raw row was itself selected again: the real publisher selects only `folded=false` rows.

The recorded result directly establishes the quarantine count and setup location. The sequence-collision explanation is a source/schema inference; the saved output does not contain the underlying quarantine reason or SQL exception, and the owned database has been removed. No claim of an independently captured `UniqueViolation` is made.

The smallest candidate correction is to prepare both `ready_human()` cards using the actual publisher before either structural adverse publication, then perform the same two actor/refusal assertions. This avoids running a real fold after a deliberately non-chain fixture insert. A separate fresh tenant per subcase is also valid but requires more fixture work. Do not fabricate chain-head repair, alter product semantics, drop a subcase, or weaken the zero-quarantine assertion. The exact successor needs source review and a new run.

My prior `../SOURCE-REVIEW.md` reported no material test defect and did not identify this interaction between its shared tenant and adverse structural publication. This outcome corrects that assessment without rewriting it. The source verdict is not converted into a claim that the unexecuted whitespace-only-ref branch works.

## Evidence and execution boundary

I read the full test log, terminal and both result records, traced the relevant fixture/publisher/schema sources, and independently matched the approved runner/selection identities. All 138 SQL sources match the selected order and hashes; all 138 `psql -X ... ON_ERROR_STOP=1` commands returned zero. Both graph-hardening display results are ordinary SQL output, not failures. The actual sixty-five selected module origins match their expected paths and hashes among 448 recorded origins. I rehashed all 409 observed files without changes. Fourteen hashed native images before subjects remain unchanged afterward; the fifteenth is the selected real Pydantic core. Both admitted host-system image observations retain their explicit host-trust/no-standalone-hash basis. Public CA observations match before/after/final; no TLS claim follows.

Three actual terminal observations name a waiting PID and the expected blocker for source-S-before-verification-X, verification-X-before-source-S, and coverage-X-before-verification-X. Their methods completed successfully. There were no forbidden calls or audit refusals; call guards remained installed through cleanup, test profiles were restored, and no added live threads remained. Input/runtime/startup drift and cache creation are empty/false. Parent elapsed time is 28.3416 seconds and child elapsed time 7.7250 seconds, with no timeout or handled interruption recorded.

The parent records child exit 1 and reaping. Both ownership inspections agree on container `0f4ff81015cd4086d6b0e99c9f384f8b02a5ed9e9d1854e6b79e5fc9b63f4d4a`, name `libration-source-fence-1164580f907d421ba50a2e0e6c701acd`, owner label `1164580f907d421ba50a2e0e6c701acd`, exact cached image and sole `127.0.0.1:9860` binding. The owned-ID `rm -f -v` returned zero; the following exact-name listing is empty. I audited these saved commands rather than contacting Docker again.

## Exact saved artifacts

| Artifact | SHA-256 |
| --- | --- |
| `run01/parent-results.json` | `dea8039f0526dd109ccd5802ba79d46e7236b86ea330c059d82db7724eeb927d` |
| `run01/child-results.json` | `07d283f3b1537033c7a9e29becb6eaf854250de39b905e3ffca37d7c24c077b8` |
| `run01/tests.txt` | `645619ed0e3ce0ed3cafabd716aeeaf4f107aa24e8e4018c9d6293014a4e8c01` |
| `run01/child-terminal.txt` | `dc5644ee536c286aa62ec592580284ca155350ce0c7411b3a706a1835120d7b8` |

Runner remains `ffd4095e8ebdea6f91e66f81f6db335dbc47a38785acd3417b28ae636aa87200`; selection remains `78113563cd45f61259f203aeebdfa78d14f2be8b50b8ca434d6ef382aca07fbe`. All saved output hashes agree with the parent record. No whole-platform, live provider, authenticated HTTP authority, production retention, migration landing or activation acceptance follows from this failed finite rehearsal.
