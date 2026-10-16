# Private save - independent final verbatim below; source 5215/round4/FINAL-TEXT.md.

# Reviewer 5215 round4 — revised-method causal qualification and regressions

**T2, off-cliff. Revised-method causal qualification and the three requested regression modules are GREEN. Sole runtime explicitly released at 2026-10-16 21:56:13.814456 IST / 16:26:13.814456 UTC. Owned container absent. No further runtime is armed.**

The original round2 RED and its raw evidence remain unchanged. Round4 establishes the corrected method’s own baseline red and candidate green; it does not rewrite that history or establish AC5 acceptance or a landing signature.

The complete report is saved at:

```text
/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5215/round4/REPORT.md
SHA256 2cc493028d5362e63324bdde6c4ceabd34ad335bd66dba637cfdba471bd0de90
```

## Identity and source isolation

Registered round4 brief SHA256 matched:

```text
60d57cf9e3ff89fe88d76f4fca23af65684f891ee410542efd68b25ad9b52e91
```

Exact MAIN baseline:

```text
f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4
```

Round3-root candidate identities matched:

```text
MANIFEST.json   36c67702b65196fd94108c05c8cf40caf4988f4d9ff62165ab25af7555f47866
candidate.patch fc6cd9f68695fcf81e4fee1a9b12e52c3944f94e6f90fd03ac48e9fab3d23fce
test_provider.py e8c8556b51d9bb3b49630b60dab545fecd4443ea5f1bbb7701a22c79ea458c62
```

Evidence root, called OWN below:

```text
/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5215/round4
```

A fresh export named only `packages/spine/` and `db/migrations/`. Metadata rejected symlinks and wall names before export; none were present. All 417 regular files matched their pinned Git blobs before mutation. Baseline source changed only the revised test file. Candidate source then replaced only provider, pipeline and contracts with their exact reviewed copies, leaving the test unchanged.

Final checks verified four exact candidate postimages, 413 unchanged baseline files and no extra source files. `final-source.diff` byte-equals the registered full candidate patch. Earlier round2 source, reports and raw logs were preserved.

## Actual causal and regression results

| Invocation | Methods run | Result | Exit |
|---|---:|---|---:|
| Revised sibling method, MAIN product plus revised tests only | 1 | Causal assertion failure | 1 |
| Same revised method, exact candidate product | 1 | PASS | 0 |
| `packages.spine.tests.test_client` | 28 | All PASS | 0 |
| `packages.spine.tests.test_pipeline` | 82 | All PASS | 0 |
| `packages.spine.tests.test_provider_health` | 5 | All PASS | 0 |

The baseline failed at `test_provider.py:700`, with actual native U2 cause `invalid_output` versus expected `refusal`. Setup/import/fixture execution succeeded; this is a causal defect witness.

The same method passed against exact candidate files. It reached and passed native U2 versus forged U3 cause separation, actual usage17/3 and19/5, exact four dispatched calls, U6–U8 `breaker_open` claims/degraded membership/persisted NULL tokens and latency, and preserved U5 structural cause/failure-kind/NULL tokens/latency/non-degraded assertions.

No source/test repairs, production monkeypatches, retries or repeated old passing methods occurred. The 14 adapter and six unchanged pipeline-method successes from round2 remain evidence only at their earlier unchanged scope; they were not relabeled as round4 executions.

## Commands and clocks

Every test used explicit assigned-worker isolation from OWN/source:

```text
env PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5215 \
PYTHONPATH=/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5215/round4/source \
python3 -P -m unittest <target> -v
```

The first two targets were exactly:

```text
packages.spine.tests.test_provider.ProviderTokenFlowTest.test_native_refusal_and_forged_sibling_stay_distinct_through_pipeline
```

The other three invocations each named only its individual module from the table above.

| Invocation | Start IST | Elapsed seconds | Start load1 |
|---|---|---:|---:|
| baseline | 21:50:28.409730 | 16.343 | 4.592 |
| candidate | 21:51:32.374918 | 16.655 | 4.768 |
| client | 21:52:33.496977 | 7.109 | 4.102 |
| pipeline | 21:53:01.039024 | 67.323 | 3.264 |
| health | 21:54:53.463002 | 17.218 | 4.398 |

Each runtime/resource operation had a fresh registered quiet check followed by a separate immediate uptime check. All 12 quiet checks succeeded: no oracle processes and no recent scoped untracked capture. All immediate load1 readings were below8. No load holds or new sandbox/automatic-approval failures occurred. Managed execution followed the previously registered sandbox-failure addendum. Complete UTC and IST timestamps, load, source-phase identity, raw-output hashes and exits are in the operation metadata.

## Resources and cleanup

Fresh qualified inspection confirmed the existing image, without pulling:

```text
pgvector/pgvector:pg18
sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a
```

Only worker5215’s `spine-intake-test-pg-5215`, port10716, was used. Exact-name queries showed it absent before execution and after baseline, candidate and pipeline phases. The health module’s existing fixture has no class teardown, so a separately qualified invocation ran:

```text
env PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5215 \
PYTHONPATH=/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5215/round4/source \
python3 -P -c 'from packages.spine.tests import db_util; db_util.stop_db()'
```

Cleanup exited0. This uses the existing own-container `docker rm -f -v` protocol. The separately qualified final exact-name query was empty. No other container, volume or old resource was inspected, adopted or deleted.

## Preserved complete evidence

Each stem below has complete `.stdout`, `.stderr` and `.json` under OWN/logs:

```text
baseline
candidate
client
pipeline
health
cleanup
image
own-before
own-after-baseline
own-after-candidate
own-after-pipeline
own-final
```

The paired qualification stems are:

```text
q01-image / u01-image
q02-own-before / u02-own-before
q03-baseline / u03-baseline
q04-own-baseline / u04-own-baseline
q05-candidate / u05-candidate
q06-own-candidate / u06-own-candidate
q07-client / u07-client
q08-pipeline / u08-pipeline
q09-own-pipeline / u09-own-pipeline
q10-health / u10-health
q11-cleanup / u11-cleanup
q12-own-final / u12-own-final
```

OWN/raw-log-index.json records every metadata hash, raw stdout/stderr hash and exit. All raw-stream hashes were independently rechecked at completion. Source/release records are:

```text
positive-metadata.json
baseline-export-manifest.json
test-only-manifest.json
candidate-source-manifest.json
final-source.diff
runtime-release.json
```

## Limits and recorded stop

All registered round4 test targets completed. No full oracle, 260-report campaign, individual Q–D timing, operator visibility, priority ordering, emergency reach or population acceptance was run or inferred. First-terminal completion and contradictory/reordered metadata limitations remain unchanged. Real-provider API cost was zero; all provider traffic used fictional loopback fixtures.

No MAIN/H changes, subagents, publication, commits, installation, image pulls or external-provider requests occurred.

**Recorded stop: requested focused/regression qualification complete; original RED retained; own resources absent; sole interval released; no further runtime armed.**
