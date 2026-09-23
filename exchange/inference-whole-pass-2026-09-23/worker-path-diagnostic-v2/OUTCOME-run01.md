# Independent saved-outcome audit — worker-path diagnostic v2, run01

2026-09-23; reviewer `whole_regression_review`, maker of none of the selected product, test, or runner. T0/off-cliff read/hash/JSON/source audit only. No new execution. Verdict: **FAILED, useful diagnostic evidence; no worker-path qualification.**

The single selected, unchanged `WholePassContracts.test_worker_commits_capture_before_provider_and_drafts_exactly_once` ran: one failure, zero errors/skips/expected failures/unexpected successes. Its first tail-state assertion at selected test line 681 expected `understanding` and actually read `triage_review`. The captured pipeline returned `route=continue`, `landed=true`, `current=true`, `source_status=current`, empty degraded/causes/recovery-attempt lists. This run therefore establishes an early landing in this measured execution, rather than failure to reach pipeline completion. It does not establish successful worker drafting, exclusivity of the second worker, or the remaining end-to-end assertions: the first tail-state assertion failed before those checks. The test's `finally` released its scheduling barrier; later cleanup completed.

## Exact saved evidence

| File under run01 | Bytes | SHA-256 |
|---|---:|---|
| parent-results.json | 161414 | `55dde8f85879b66725330fca7a248e4175371455c6149041bab965f5d12420d9` |
| child-results.json | 287385 | `1d27b84457b2e930220e9ac604d3f50401c361f7e37e1daf8e93f3aaacb3f548` |
| tests.txt | 1063 | `fff68e179354ad9d419cf87b95bc2367e3e41b31392b739fedebbe7254724bf8` |
| child-terminal.txt | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

All three parent-recorded output hashes match their saved bytes. The parent's runner hash is `e02906505e4872fb34af8d2ae407c1f806a5a0d2151fd8ddf9311698eb71c9aa`; its selection hash is `341c177e011bdb88f64030f01675fc2f172d483d170b3c97c843f371b859cb54`, as previously reviewed. I rehashed all 274 path/digest references (273 distinct paths) directly in that selection: none differ. The parent's applied SQL list equals the selected 160 entries in order; its 81 imported aliases exactly equal the selected map after absolute-path normalization. Each selected module's child-recorded origin digest agrees. The child test ID list equals the explicit one-ID diagnostic selection. No Q5 attention candidate was selected.

## What the passive observations measured

There are 170 observations, with `diagnostic_overflow=false`, beneath the reviewed 512-event limit. Each of seven dispatch calls and seven durable-stage collections has a recorded return; three round calls have returns. Twenty-eight owned units and 35 connection-open calls have matching counts of returns. Counts do not alone establish their semantic success.

Times below are seconds relative to the actual recorded pass start `862995.949632333`, rounded to six decimals. They describe this instrumented execution, not an uninstrumented performance claim.

| Boundary | Call | Return |
|---|---:|---:|
| U1 round | 0.103443 | 0.987478 |
| U2–U5 round | 1.047364 | 4.114400 |
| U6–U8 round | 4.117511 | 9.139373 |
| `_land_the_card` (returned true) | 4.507242 | 5.378506 |
| `_seal_pipeline` | 9.139768 | 9.594440 |
| `run_pipeline` | approximately 0 | 9.595661 |

Thus the real 4.5-second early-landing boundary was crossed before the last round completed. The observation places the landing call during that round and records its true return. Owned-unit spans include admission, phase and settlement work; the diagnostic does not decompose database lock waits, SQL execution, provider time, scheduling, or observer overhead. It supplies no basis to blame a particular SQL statement or to relax product deadlines. Nor does the test method's name make the unreached exactly-once assertions pass.

## Guard and cleanup evidence

The child reports no forbidden calls, audit refusals, unexpected live threads, startup-module drift, runtime drift, input drift, or cache creation. Both `call_guard_intact_through_cleanup` and `test_profiles_restored` are true; host identity was revalidated after cleanup. The exact outer guard origin remains the reviewed enabled runner, with the selected 24 forbidden code identities. Numeric-loopback network scope remains ports 9878/9890/9891; the native-libpq boundary is the explicit fictional DSNs. Public CA evidence is unchanged and expressly grants no TLS qualification.

The parent reports child exit 1, child reaped, owned container absent, no interrupts, no input drift and no cache creation. These are saved instrument checks, not a new live container inspection. Parent duration was 35.000746750 seconds, child duration 11.899741084 seconds, and unittest reported 10.356 seconds, all below the unchanged 480/600-second finite bounds. The original run and failure are preserved. Source repair, test-design disposition, whole-worker acceptance, remaining F2/Q5 work, and full-platform readiness remain open.

**FAILED — diagnostic evidence accepted; product qualification not established.**
