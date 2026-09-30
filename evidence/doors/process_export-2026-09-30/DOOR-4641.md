*Landed copy: 5 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# DOOR 4641 — independent ordinary process-witness review

Verdict: **SAFE**, scoped to the new local process integration witness. No blocking finding. This is not a verdict on the held verifier review, not formal E* admission, not SIGNAL/S2, and not a gate/CI or deployment approval.

## Identity, binding and boundaries

Assigned checkout: `~/.codex/worktrees/platform-landing/Libration AI Platform`.
Base: `ac26388c7d8173a6d0942dbbfb351a58ace913b3`.
Original source: `357822db46466816869f3b781f76cf6499c13976`.
Generated map companion: `ef6fd900e23f647b45d5d182ed02e9327a1953e8`.
Final source reviewed and independently run: `dbbe5a2910bf7052ad40ffe2287202649668c6ab`.
Worker: `SPINE_TEST_WORKER=4641`; owned container `spine-intake-test-pg-4641` only.

T0, off-cliff, fictional local campus. I made none of this implementation and edited no source, canon, test assertion, policy, or sealed file. I spawned no agents, ran no remote operation or session status, read no vault, .env, sheets, forbidden lanes, DOSSIER or ANSWERS content, installed no packages, and performed no additional fault injection, security assessment or proof-input probe. The task brief's narrower reading/run boundaries controlled over the generic orientation commands. THE LAWS bind, including maker ≠ checker and the hold-close wall.

I read the maker report in full, including the ordered correction, as claims; read the Card, START_HERE, Codex adapter, relevant HANDOFF walls and laws, doctrine §§1–5 and dated E* admission rules, and capability-ledger header/state law and G-J4-b. I reviewed the full new module diff, db_util, local_tsa, the actual package configuration and CI install stanza, and relevant API, worker and export control paths. Existing Journey 4's header explicitly says its routes use TestClient.

Pin command output, from the assigned checkout:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
```

The grep also returned the expected source references to CARD_SHA256; the constant and Vision digest above match the instructed pins. This is the instructed grep/hash verification, not a full oracle run.

Before and after the behavioral run, absolute `git -C` inspection returned final HEAD above and clean `status --short`. Independent `git diff --numstat BASE HEAD`:

```text
2	1	ARCHITECTURE_MAP.md
248	0	packages/spine/tests/test_process_export.py
```

Two paths: generated map and new witness only. Product/helper bytes are untouched. The map adds the filename and updates the directory's derived counts. I independently asserted final file bytes equal `git show HEAD:packages/spine/tests/test_process_export.py`, parsed its AST, and asserted that removing the unique two-line offline comment/`args.insert(2, "--pull=never")` span from ef6fd900's file produces final bytes exactly. Output:

```text
Final source equals committed HEAD; exact follow-up is removal of two lines only
```

## What the witness actually establishes

The parent binds and listens on a loopback socket, passes the actual descriptor to `python -m uvicorn packages.spine.api.app:app --fd ...`, and retains its copy until healthy real HTTP readiness. It checks child liveness before/after readiness and again after verification. The readiness loop uses a monotonic deadline and an HTTP timeout; there is no release/rebind port reservation gap.

A real HTTP client posts one fictional report, signs in with the migration-seeded fictional operator, reads the admitted report through the queue, and reads durable health before/after worker execution. The queued card is received/not_run. Unconfigured mind and wires stay unconfigured; the observed calendar is also unconfigured because the fixture tenant has no timezone.

The first actual `python -m packages.spine.worker --once` folds the received event without an authority. Its beat reports sealed=1, anchored=0, anchoring=unconfigured. The production export route invokes export_card and maps its no-checkpoint ValueError to flat HTTP 404. That expected refusal is inside a passing test: **configuration control only**, not a product red-first witness, one-hunk sabotage, SIGNAL, or S2.

The authority generator invokes the existing DB-free local_tsa recipe in its own allowlisted child; its OpenSSL subprocesses inherit that allowlist. The second unchanged worker entry receives only the local authority directory and public CA as extra configuration, anchors the prior event, and exits. Observed configured beat: sealed=0, anchored=1, anchoring=on; terminal resolved=0 and returned=0. This proves no resolved incident.

After both worker processes have exited, the test makes its sole direct SQL read: `SELECT head_seq, head_hash FROM spine.chain_state WHERE tenant_id=%s`, with the fictional tenant. The head is therefore producer state, not extracted from the bundle under verification. Setup applies the existing migrations; no extra fixture SQL writes construct the claimed report, beat, export or proof. The API remains live but this test performs only reads after the producer has exited.

The authenticated export response.content is written unchanged once to proof.json. The test asserts byte equality and passes that file directly to a separate process running the published verifier path with the fixture CA and independent head. It neither rebuilds nor repairs JSON. The CA originates in a separately generated local authority, not in a trust field chosen from the export. This is independent provenance for this fixture, not production PKI or a real external authority.

## Isolation, ownership and cleanup review

The API/worker/authority/verifier environment is a fresh explicit mapping of PATH, PYTHONDONTWRITEBYTECODE, PYTHONUNBUFFERED and the local DB/tenant/session configuration. Only the configured worker receives the local TSA settings. It does not inherit arbitrary model/provider/proxy variables. httpx has trust_env=False. This is an environment allowlist, not an OS-level network sandbox; the claim is the unconfigured integration path, not containment against arbitrary subprocess behavior.

The narrowly scoped mock of db_util._run changes exactly the known Docker publish argument from PORT:5432 to 127.0.0.1:PORT:5432; both start and stop contexts restore it on exit. It does not replace any product call. The database's actual HostConfig.PortBindings was checked against the expected loopback binding. Removing --pull=never restores the shared helper's standard cold-image availability behavior; no cold image pull was exercised here.

Database cleanup is registered before start_db. Commands recording is registered first and therefore runs after removal. Each child reap closure is registered before Popen. The socket, client, log streams and private TemporaryDirectory all have unittest context cleanups. LIFO order reaps configured worker/authority before deleting private authority material, reaps the API before database removal, and writes command diagnostics last. Parent log handles close before the corresponding reap callback, but the child owns duplicated descriptors, so this does not prevent it finishing/logging. The code terminates only the child PIDs it created, waits ten seconds, kills only that owned child if needed, then waits another ten seconds.

On the successful run all one-shot children exited zero; API shutdown completed and its recorded return code was -15. No kill fallback was recorded. The cleanup uses `docker rm -f -v` and verifies container absence. I independently inspected only worker 4641 afterward and obtained absence. I did not separately enumerate Docker volumes, so absence of all volume residue is supported by the successful -v removal, not by a separate volume inventory.

Failure-path qualification: cleanup registration/order is statically reviewed and the sandbox-denied setup exercised setup cleanup. Mid-test timeout, SIGKILL of the whole test, failed key generation, kill fallback, removal failure, and descendants surviving an abruptly terminated parent were not injected. Reaping is direct-child scoped, not process-group termination. OpenSSL calls in the helper are bounded, but this run does not establish every catastrophic cleanup path. Retained artifacts contain public CA/proof and diagnostics; the private authority directory is separate and absent.

## Independent behavioral evidence

All run commands used the assigned checkout as workdir and PYTHONDONTWRITEBYTECODE=1.

First attempt, default sandbox:

```text
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4641 python3 -m packages.spine.tests.test_process_export > /private/tmp/process-export-4641-run.log 2>&1
exit 1
```

Complete first stdout/stderr:

```text
process-export artifacts: /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-process-export-fr1pjdi_
EF
======================================================================
ERROR: test_REAL_API_and_WORKER_end_in_the_published_CLIS_pinned_verdict (__main__.ProcessExport.test_REAL_API_and_WORKER_end_in_the_published_CLIS_pinned_verdict)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_process_export.py", line 57, in setUp
    db_util.start_db()
    ~~~~~~~~~~~~~~~~^^
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/db_util.py", line 65, in start_db
    raise RuntimeError(f"container start failed: {r.stderr.decode()}")
RuntimeError: container start failed: permission denied while trying to connect to the docker API at unix:///var/run/docker.sock


======================================================================
FAIL: test_REAL_API_and_WORKER_end_in_the_published_CLIS_pinned_verdict (__main__.ProcessExport.test_REAL_API_and_WORKER_end_in_the_published_CLIS_pinned_verdict)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_process_export.py", line 92, in _stop_db
    self.assertIn("no such", gone.stderr.decode().lower())
    ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'no such' not found in 'permission denied while trying to connect to the docker api at unix:///var/run/docker.sock\n'

----------------------------------------------------------------------
Ran 1 test in 0.154s

FAILED (failures=1, errors=1)
```

This is an environment-permission failure, not product failure. The cleanup's secondary diagnostic assertion also fails because inability to inspect is not absence. Source remained unchanged. Automatic approval permitted the same authorized isolated test with Docker access; no approval rejection occurred.

Second attempt, Docker access approved:

```text
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4641 python3 -m packages.spine.tests.test_process_export > /private/tmp/process-export-4641-run2.log 2>&1
exit 0
```

Complete stdout/stderr:

```text
process-export artifacts: /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-process-export-zqhvebob
configuration control: worker without authority -> HTTP 404
GREEN: 1 anchored card(s); all 1 events covered and verified against your CA bundle(s) (head pinned and reached)
anchored: card 3e600f71-1fe6-452e-bf1f-e1d9492ccb2a at 2026-09-27T22:45:39Z (checkpoint 4a545ac8-736c-4a8a-9466-fd14982e8783)
.
----------------------------------------------------------------------
Ran 1 test in 18.347s

OK
```

packages.spine.tests.test_process_export GREEN

I read complete own stdout/stderr and all child stdout/stderr plus saved receipt, queue, before/after health, refusal and provenance. commands.json records the exact subprocess argv, loopback bindings, successful migrations, readiness, reap and removal. The migration command count generated from that JSON is 125, all exit zero. The first pg_isready status was 2/no response, then 0/accepting connections: normal bounded startup readiness, not a product refusal.

Successful retained directory:
`/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-process-export-zqhvebob`.

Independent hash/length calculation over saved proof.json matched provenance.json exactly:

```json
{
  "source": "GET /api/console/cards/3e600f71-1fe6-452e-bf1f-e1d9492ccb2a/export",
  "head": "1:d14ce295db029e41d671c3343d92786ed72e77cb51079550e6fe15004d82a5e9",
  "bytes": 4897,
  "sha256": "efe7bd97e01125db0f91383b75c12bc055af169778aa594cad6e1ebd3dd6e4fc"
}
```

I independently decoded the saved final event row hash and compared `seq:hash` to the already recorded producer pin: equal. The saved event literal list is `['report.received']`. The independent-pin source is the SQL read above; comparison to the saved event is a consistency check, not a substitute for that source. I did not make a second live SQL query before the fixture's own cleanup; the source-path review and run record are the provenance witness.

Database actual binding: 127.0.0.1:10142. API actual listener: 127.0.0.1:56237, PID 42957. Reaped children: verifier 42970 exit 0; configured worker 42963 exit 0; authority 42959 exit 0; unconfigured worker 42958 exit 0; API 42957 exit -15.

Private directory `/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/process-tsa-1eavh7dm`: independent Path.exists() False. No private keys were opened or printed.

Independent own-database check, approved Docker access:

```text
env DOCKER_HOST=unix:///var/run/docker.sock docker inspect spine-intake-test-pg-4641
exit 1
[]
error: no such object: spine-intake-test-pg-4641
```

## Dependencies and portability qualifications

Actual tracked declaration is `packages/spine/pyproject.toml`, not a root pyproject. It declares Python >=3.12; psycopg[binary] 3.3.4, fastapi 0.141.1, uvicorn 0.52.0, procrastinate 3.9.0, and optional test httpx 0.28.1. The read-only `.github/workflows/ai-code-gates.yml` install stanza installs these exact five pins and selects Python 3.12. No declaration or workflow changed.

Measured local interpreter: 3.14.3 (main, Feb 3 2026, 15:32:20), Clang 17.0.0. OpenSSL 3.6.3 9 Jun 2026 (Library: OpenSSL 3.6.3 9 Jun 2026). importlib.metadata measured psycopg 3.3.4, fastapi 0.141.1, uvicorn 0.52.0, httpx 0.28.1. **No distribution metadata was found for procrastinate.** The actual module run succeeds without exercising a procrastinate dependency; this is not proof that the whole declared runtime is present or a full installation validation. I installed nothing. The first metadata loop raised PackageNotFoundError at procrastinate; its shell command then printed OpenSSL and returned the latter's zero, so I do not treat that combined command as a successful dependency check. I re-read every named package using an explicit per-package missing-metadata branch, preserving the missing result above. This reporting-command issue did not gate or mask any test/check exit.

Could not verify this new module on CI Python 3.12/Ubuntu OpenSSL 3.0.x, native Linux, Windows, cold-image Docker, a non-default Docker socket, or concurrent broad-suite execution. Unix pass_fds and the explicit `/var/run/docker.sock` are deliberate harness assumptions. PATH is inherited. Existing lifted verifier-path hedges in the ledger are history, not a run of this new module on those platforms.

## Deterministic checks

Run on final HEAD, chained only through `&&`:

```text
PYTHONDONTWRITEBYTECODE=1 python3 tools/archmap.py --check
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration

PYTHONDONTWRITEBYTECODE=1 python3 evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head HEAD
check_landing: base ac26388c7d81  head HEAD  3 commit(s)  2 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 3 commit(s), parsed by `git interpret-trailers --parse`
  · dbbe5a2 declares: unattended · rulings 89 99 100 · maker preparation; independent review
  · ef6fd90 declares: unattended · rulings 89 99 100 · maker preparation; independent review
  · 357822d declares: unattended · rulings 89 99 100 · maker preparation; independent review
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 250 added line(s) in 2 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

`git -C '~/.codex/worktrees/platform-landing/Libration AI Platform' diff --check ac26388c7d8173a6d0942dbbfb351a58ace913b3 HEAD`: no output; combined chain exit zero proves all three returned zero.
Final absolute `git -C ... status --short`: no output. Final HEAD unchanged.

No combined Journey 4 run: no product/helper changes, no LivingLoop inheritance/import, lexical restoration of the only helper patch, fresh owned fixture and cleanup, and no identified shared long-lived state concern justified broadening. No full oracle or CI claim.

## Advisories, admission proposal and ledger disposition

A1 — scope/portability qualification, not a blocker: one locally passing Unix process witness is useful, but does not establish CI/native Linux/Windows or cold-image behavior. Keep those could-not-verify statements with any relay. It proves one received-report artifact, not full resolution, standing-worker recovery, provider sends, role-swap safety or deployment.

A2 — harness diagnostic brittleness, not a product failure: `_stop_db` checks the English substring `no such` after nonzero inspect. Docker permission/unavailability or a changed diagnostic produces an additional cleanup failure even when setup already failed, as the sandbox attempt shows. This is fail-closed (it does not silently accept unverified removal), but it can obscure the primary environmental diagnosis if a reporter keeps only the last failure. Preserve full output. No assertion was weakened.

A3 — dependency environment qualification: missing procrastinate metadata prevents claiming complete local declared-runtime availability; all directly used process-witness dependencies resolved and the witness passed. The tracked declaration and CI install command contain the pin. Missing ordinary dependencies are not product failures.

The test is a useful **§2 E* candidate**: public HTTP entry plus actual worker process, ending in a repeatable published-CLI verdict on untouched HTTP export bytes with independent fixture pins. Exact proposed admission name:

`packages/spine/tests/test_process_export.py::ProcessExport::test_REAL_API_and_WORKER_end_in_the_published_CLIS_pinned_verdict`

Proposed mechanism:
`route:POST /api/reports; route:GET /api/console/health; route:GET /api/console/cards/{card_id}/export; packages.spine.worker::main`.

Proposed bounded capability: real loopback uvicorn and one-shot worker processes take one fictional received report through durable operator reads to an untouched route export, verified by the published CLI with separately read producer head and fixture CA. Mind and wires unconfigured. Missing-authority 404 is a configuration control. No full resolved incident or external integration is claimed.

No dated admission was performed and no ledger row changed. Existing E* does not grow because this run passes. At this reviewed tree G-J4-b remains RED as recorded; I did not query main remotely. An eventual landing must explicitly admit the test by dated doctrine append and track this door evidence before claiming it is E*. A narrowly scoped GREEN proposal requires the ledger's own evidence, mechanism and admission conditions and an explicit disposition of the platform could-not-verify residue; if that residue is treated as a standing behavioral hedge or admission remains incomplete, use honest AMBER rather than automatically promoting the row. This report alone is neither admission nor a state transition.

The maker's first failure was uppercase/lowercase cleanup diagnostic mismatch after the CLI already printed GREEN: harness-only. Its later correction removed --pull=never without claiming a behavior rerun; my successful run above is on final dbbe5a2. Neither maker harness failure nor my Docker-denied attempt is product red-first evidence. I make no SIGNAL/S2 or held proof-unit assessment.

## Remaining limits, process record, clocks and stop

No fault injection, proof-input tampering/forgery, security assessment, external provider, real model, SMS/mail send, production migration, broad suite, full oracle, CI, full resolve or maintainer recovery, standing-worker/restart or restricted application-role test was performed. The local database is the fixture postgres superuser; this is not application-role safety evidence. OpenSSL key generation/signing is fixture-only. All saved report data is fictional. No package installation, remote operation, source edit or other worker resource operation occurred.

Default sandbox Docker denial followed by approved same-command retry is the only behavioral run deviation. Generic session status/vault/full orientation was intentionally not executed under the brief's explicit restrictions. Read-only source outputs that were tool-truncated were revisited by exact ranges for the required report/module/law material. No auto-review rejection occurred. The metadata command's masked diagnostic status is disclosed above and was corrected by a fresh read; test and deterministic-check statuses were captured independently.

Exposed clock during review: 2026-09-27 22:44:50 UTC. Exposed clock before report writing: 2026-09-27 22:47:07 UTC (2026-09-28 04:17:07 IST). Those are sampled clocks, not a measured complete task duration. Own test wall times copied from runner output: sandbox attempt 0.154s; approved final-source run 18.347s. Task-start wall time, token usage and dollar cost are unavailable to this child, not zero. Requested identity/reasoning is GPT-6 Astra high per the brief; no independent model/cost meter is exposed here.

Explicit stop: independent ordinary integration review complete. No further work is armed by this child. Parent owns any E* admission, ledger act, remaining review and later landing, with this report copied whole and its qualifications preserved.

Ledger-compatible module path marker for the same final-source run:

packages/spine/tests/test_process_export.py GREEN
