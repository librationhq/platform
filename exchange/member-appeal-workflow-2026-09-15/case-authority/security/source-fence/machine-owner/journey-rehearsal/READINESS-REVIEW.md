# Independent readiness review — six full-module journeys

2026-09-19. Reviewer `/root/retention_schedule_review`; made none of this launcher, its lifecycle predecessor, runtime, subjects or tests. T0/off-cliff source and binding review only. This report is the sole write. No target import, SQL, tests, Docker, service, installation, Git, private material or parked-package access occurred.

**Instrument decision: APPROVED for one finite root-owned local execution of the exact frozen launcher below.** Root must also read and accept the separately owned full-module/test review under `machine-owner/journey-review-one/` before execution; that review was still in progress when this instrument report was written. This approval does not override any source refusal or approve a landing, gate, provider, deployment, full heartbeat, or complete platform.

## Exact selection

| Artifact | SHA-256 |
|---|---|
| `journey-rehearsal/run_db.py` | `97a1ce88619b9f27ee146def471f9bfc3c0ce860f23939c18d84f33857b9bbe7` |
| `journey-rehearsal/SELECTION.json` | `f1ed8e120fa265554ad440377b0fa8fccc1b48e0bcaca9eaa6a6a182ebceb91a` |
| `journey-rehearsal/README.md` | `f45d4e1303c443825244007931c2ff43730a49d392dd569a097c09f7471e926c` |
| `journey-tests/PREPARATION.json` | `54cd5c0c2b2950fada72fa2ac86740456ae825aed194ff296436c91fef1eef7c` |
| `journey-tests/test_machine_journey.py` | `7874b3eeff0038eb4d5a622324629e6827043b8a04f7b019630fc054e6ac42fd` |
| `journey-tests/fixture.sql` | `94ff886deb41689d48acf5c15d07fc2da2d401daca1a410a1f5b9b0b34a5d7ca` |
| Original `source-fence/driver-rehearsal/run_db.py` | `3a47a6359a49d423d4161c0605310dc4912bfc8b21416a10d1bc63e8adbb88ef` |
| Original `child`, complete lines 132–201 | `deaadfc54571de0bab570dd28db6aec014a0786520e831894d5197045c91c9d0` |
| Original `parent`, complete lines 204–370 | `80df4f4b0211cf2a1fbf6316c852f58bbdce03c8f6ea133ad3438edf761b7872` |
| Runtime `preflight.py` | `4b7d6fafca559e64853066911f1dff4267b03678c73f659aa99658eae3395955` |
| Runtime `RUNTIME.json` | `8160b38841ae8d1a591502d952d1e320e721cb686d1be9bd44473cc2bb10ac4a` |
| Passed runtime preflight parent result | `4f8eaad8cbb1900bf520e3d08cb64a3729a86ed8e8f297c3995196464605040e` |
| Bound runtime preflight child result | `7dd8e099f670f333893a9ba516946843cb7b1c700b050ebda680099dcff59ac9` |

Runtime packet is `exchange/pipeline-runtime-qualification-2026-09-19`; interpreter is `/private/tmp/libration-pipeline-runtime-wvhm0djd/venv/bin/python`, SHA-256 `30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e`. Its 279 manifest files and seven wheels were independently rehashed with no difference. Existing preflight readiness/outcome reports were read; the actual saved parent and child both contain `passed: true` and match their pins. This rechecks saved evidence, not a new preflight execution.

## What was checked mechanically

A standalone `python3 -I -S -B` stdlib-only script read JSON/source bytes, parsed ASTs without importing targets, and checked digests/byte counts. It performed **498 path/hash checks, covering 490 distinct paths** across overlapping preparation, runtime and instrument populations; these are not tests or independent coverage units. Every check passed. A separate check confirmed every preparation input resolves inside this workspace, the exact first 132 SQL entry digests match their separately pinned manifest, and output/cache paths are absent.

- The launcher and selection have the exact hashes above. The preparation's candidate/reference/artifact/module/SQL path-digest pairs match their current bytes.
- Exactly **47 full non-initializer modules plus 11 actual empty initializers** form the subject map, followed by the one test module. Every selected module parses. Actual empty files are checked as empty; no product AST extraction or synthetic package replaces them.
- Only the two lifecycle functions are extracted. Their names, unique AST definitions, undecorated boundaries, complete-line spans and hashes exactly match the original instrument. The wrapper compiles those unchanged nodes with future annotations and supplies explicit reviewed globals; unrelated predecessor top-level code is not executed.
- The SQL list contains exactly **133 files**: the manifest's ordered first 132 plus this suite's fixture. The excluded last case-access fixture cannot be substituted silently. Every SQL byte is rechecked again immediately before application.
- Exactly the six methods below occur in the declared test class, in the prepared declaration order. Runtime discovery must produce exactly that set, run six, and report zero skips, expected failures, unexpected successes, ordinary failures and errors.
- `journey-rehearsal/run01/` and `parent-pycache-absent` were absent. Exclusive output creation prevents silent replay over evidence.

Method IDs all have prefix `machine_journey_contracts.MachineJourneyContracts.`:

1. `test_confident_journey_preserves_claims_drafts_once_and_counts_after_commit`
2. `test_not_campus_journey_keeps_the_card_for_a_human`
3. `test_slow_confident_journey_keeps_the_actual_sticky_human_landing`
4. `test_tail_faults_keep_real_completion_and_recovery_never_replays_or_drafts`
5. `test_prompt_failure_diagnostics_omit_content_and_next_card_still_completes`
6. `test_recovery_commit_refusal_omits_content_without_claiming_recovery`

## Import and runtime boundary

I read the complete launcher and inherited parent/child bodies, and the relevant helper implementation through its import and native-image gates. Runtime bindings are validated before container creation and again in the child. The prerequisite parent pins its child file, helper and runtime manifest. All selected artifacts/tools/runtime files are rehashed at the end as well.

The child is isolated with `-I -S -B`, minimal PATH/TZ/PSYCOPG environment, fresh absent cache path, exact source delivered through stdin and an externally supplied runner SHA. The helper disables optional Pydantic plugins before subject loading, retains real parser/native validation, removes ambient import search, rejects cached bytecode and unknown file origins, and records actual module origins. The wrapper's finder loads complete selected source snapshots, blocks unselected repository namespace imports, and leaves dependency/stdlib imports to the established gate. It requires the real selected Pydantic core image after the enlarged subject import, in addition to the inherited libpq check.

No new dependency installation or packaged native binary is introduced. Newly reached standard-library modules/extensions remain subject to origin hashing and later observation; this review does not claim that the enlarged import closure has already run. The Python audit rejects child processes, off-target Python sockets/hostname resolution and arbitrary `ctypes.dlopen`. It is not a native-network or whole-host sandbox. The independent full-source review must establish that module initialization and the selected test paths do not invoke provider/HTTP/fold operations; this instrument review does not replace that analysis.

I inspected the test's configuration, connection and observation interface. It accepts only explicit same-port loopback PostgreSQL DSNs with the declared fictional credentials and `connect_timeout=3`. Ordinary test connections use 12-second statement and 10-second lock timeouts. Actual worker/walk/pipeline identities are checked; forbidden entry points are observed by code identity, and the model-call seam is explicitly fictional. The complete semantic assertions, module initialization and thread behavior belong to the separate full-source review.

## One-run resource and cleanup limits

Use only cached ARM64 Linux image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a` through `/usr/local/bin/docker`, SHA-256 `e3d9f77f123981d274c1d8d37376ac857b84997a77d40d7d2ec25d99df8b5743`, explicit local socket `unix:///Users/deepankerseth/.docker/run/docker.sock`. The launcher verifies the CLI bytes before every command and the cached image identity/platform before starting; `--pull=never` forbids acquisition.

The owned container has a fresh UUID-derived name/label, no host filesystem mounts, limits of 1 GiB memory, two CPUs and 256 PIDs, and exactly `127.0.0.1:9848` published to PostgreSQL. Atomic Docker binding must succeed; an occupied port is a refusal, not permission to select another existing database. The inspected ID/name/label/image and published binding must agree before use. The empty owned Docker config and minimal command environment avoid ambient account configuration.

Main work has a 360-second deadline; the child has at most 150 seconds within it. Normal Docker commands have at most 30 seconds, readiness probes three seconds within a 30-second readiness window. Cleanup commands have **20 seconds each**, not a claimed 20-second total cleanup budget. Child interruption/deadline handling targets its own process group, gives TERM three seconds, then KILL if necessary, and reaps with a bounded wait. Recorded interruption, drift, timeout, cache creation, failure to reap or ambiguous/failed cleanup cannot yield success.

Removal uses only the re-inspected owned container identity, with its anonymous volumes; mismatched identity refuses removal. Exact-name absence is checked after cleanup. Source/runtime/input drift and output hashes are persisted. Signals are blocked only at the inherited finalization cutoff after work/cleanup observations. On any failed execution, preserve `run01` and its evidence; a fix or changed selection requires reviewed successor evidence rather than overwriting this attempt.

Approved invocation inputs are the exact selected interpreter with `-I -S -B`, `-X pycache_prefix=<absolute journey-rehearsal/parent-pycache-absent>`, this launcher, `--runner-sha 97a1ce88619b9f27ee146def471f9bfc3c0ce860f23939c18d84f33857b9bbe7`, and `--preflight-result-sha 4f8eaad8cbb1900bf520e3d08cb64a3729a86ed8e8f297c3995196464605040e`. No direct child invocation, new port, additional suite, runtime substitution or container reuse is approved by this report.

## Acceptance boundary

A successful future run would establish only these six local understanding-to-draft regressions on this exact historical/prospective SQL and fictional model selection. It would not establish real vendor identity, provider quality, intake HTTP/receipt lineage, full heartbeat/folding/proof, sends/reach, production least privilege, current migration acceptance, landing safety or platform completion. Actual run outputs still require outcome review.

Next action: root reads this report and the independent full-source/test review, resolves any refusal, then may perform this one frozen local run and verify its evidence and cleanup.

INSTRUMENT READY FOR ONE BOUNDED LOCAL RUN, SUBJECT TO SEPARATE SOURCE REVIEW — NO LANDING VERDICT
