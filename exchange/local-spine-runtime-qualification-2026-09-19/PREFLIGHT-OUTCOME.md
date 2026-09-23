# Independent dependency preflight outcome

2026-09-19. Reviewer: `/root/runtime_preflight_review`; authored neither the
launcher, manifest nor execution records. T0/off-cliff, exchange-only review.

**Confirmed: the selected no-database dependency import preflight passed.**
No material inconsistency was found between the actual records and the reviewed
instrument. I did not rerun the launcher, import dependencies, or access a DB.

| Evidence | Independently verified SHA256 |
| --- | --- |
| Launcher | `f7253636627d0cae444137f83d94ccdfead7955494b50b471ccaed50a97d1d54` |
| Runtime manifest | `76a5cac3cd3f2fefd6f752bb698d4a4570a2048d11ff96818390149c7953784e` |
| Readiness review | `e84d69105de0a5f861fca4cce404a1cdbd11ff284b2d5698d144c76866e8a0b0` |
| `run01/parent-results.json` | `046174106375c8580e75597e6444e7f437baba1d914b596623737442416cbb7f` |
| `run01/child-results.json` | `a71f490c8306899438284e09766840a3fc796a277a32bc473893113b10af0065` |

The parent record reports child spawn, reaping and exit zero, with no timeout or
handled interruption; the explicit finalization cutoff is present. Its elapsed
time is 3.1143492499832064 seconds. Both records report success. Child stdout and
stderr are present and empty, with SHA256
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`;
their hashes and the child-record hash match the parent record. Root separately
reported that exec session 30535 was consumed with exit zero; that tool
observation is root's, not an additional execution performed by this reviewer.

The actual imports select psycopg 3.3.4, psycopg-binary 3.3.4 and
typing_extensions 4.16.0, with psycopg's binary implementation and libpq version
180000. All 12 recorded packaged native images match the manifest, including
the selected bundled libpq. I mechanically cross-checked all 304 recorded
module origins against the allowed bound package/launcher files or the trusted
stdlib, rejecting bytecode origins; no mismatch or outside origin was found.
Every file-bearing module has a matching observed-file entry.

The child reports no startup-module, module-file, observed-runtime-file or
manifest-input drift. The parent reports no input drift. I independently
rehashed all 272 distinct observed runtime files against the child record:
zero changes. Both selected cache directories remain absent. The launcher and
manifest still have the exact reviewed hashes.

This establishes that this fresh pinned dependency selection imported and
reported its expected Python/native identities under the reviewed isolated
instrument. It establishes no application, database, source-fence, dispatch,
worker, provider or full-platform result. The readiness review's trusted-host,
native-code and explicit interruption-cutoff limitations remain. Actual DB
tests still require their own reviewed execution instrument and outcome.
