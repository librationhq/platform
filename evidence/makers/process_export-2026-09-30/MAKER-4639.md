*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4639 — process export witness

## Pre-code plan (2026-09-28)

T0, off-cliff: fictional seeded campus, isolated worker 4639 database, loopback HTTP, fixture local TSA. No product implementation is proposed; only packages/spine/tests/test_process_export.py and generated ARCHITECTURE_MAP.md. No remote operations. The laws bind, maker is not checker, and formal admission and landing remain owed.

Measured pins:
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md

Exact gap: G-J4-b, "A process-level E* test: uvicorn and the worker as real processes (not TestClient), ending in the CLI's verdict". Current mechanism absent, RED. Existing Journey 4 explicitly excludes the real API process.

Proposed witness name: tests/test_process_export.py::ProcessExport::test_REAL_API_and_WORKER_end_in_the_published_CLIS_pinned_verdict.

Failure modes and witness:
1. A route is only simulated or the child never serves: start python -m uvicorn packages.spine.api.app:app on an inherited, parent-bound loopback socket (--fd), retaining ownership until readiness. Poll actual /healthz for exact healthy response while checking child liveness, bounded by monotonic deadline. No fixed startup sleep, no free-port release/rebind race.
2. HTTP report does not persist or operator cannot read it: member posts fictional report through a real HTTP client; operator signs in with seeded local credentials, reads card/report through real console HTTP, and observes no beat before worker starts.
3. Missing worker authority is silently mistaken for verifiable proof: run unchanged python -m packages.spine.worker --once without SPINE_LOCAL_TSA_DIR. Assert successful boot honestly names absent anchor, HTTP health shows durable beat, route export cannot supply verifiable anchored artifact (expected 409 refusal, to confirm against route contract). This is a configuration red control, not product sabotage or SIGNAL/S2 evidence.
4. Configured worker does not fold/anchor: run the same production worker module, changing only fixture local authority configuration, then assert process exit, empty beat errors, and HTTP worker state. No direct beat or proof construction.
5. Export transport or verification fails: read head_seq/head_hash independently via SQL after worker has exited; fetch route export over HTTP and write response bytes unchanged, then run the published verifier/verify_libration_export.py as its own process with --ca and --head. Assert exit 0, GREEN prefix, head pinned and reached. Retain bundle, CA, command and logs as diagnostic artifacts (never generated private keys).

Fixture scope: use db_util migration-seeded fictional tenant/operator; do not inherit LivingLoop or rerun its suite. If a minimal SQL fixture is required, report exact need. Mind and both wires stay unconfigured: this witnesses received-report proof and process integration, not a resolve journey, external providers, sends, restricted application-role safety or deployment.

Cleanup registered before acquisition: database stop before start; own child termination then bounded wait/kill; socket/client/log streams closed; local signing keys removed after use. Retain diagnostic artifact directory on failure and print its path. Child env is a fresh explicit allowlist (PATH, PYTHONDONTWRITEBYTECODE plus local DB/tenant/session/TSA values), never arbitrary inherited environment or provider secrets. Existing DB harness binds published postgres port broadly; investigate whether invocation can constrain host to loopback without editing shared helper before running.

Proposed ledger mechanism after independent admission: route:POST /api/reports; route:GET /api/console/health; route:GET /api/console/cards/{card_id}/export; packages.spine.worker::main. Capability wording: real loopback uvicorn and worker subprocesses; member report and operator reads; unconfigured mind/wires; local test authority; untouched route export verified by published CLI with separately read head and CA pinned. No ledger or doctrine edit by maker; no GREEN or E* admission claimed until independent door and dated append.

Awaiting parent's engineering reading before implementation.

## Engineering reading and correction (before code)

Parent accepted the plan for implementation. Exact console_card_export contract is flat HTTP 404 for a tenant with no checkpoint, not the tentative 409 above. The control will pin the actual 404 refusal. Parent accepted a narrowly scoped db_util._run fixture wrapper for the exact Docker publish argument, restored after start, with own-container binding inspection. No product bytes change, no product sabotage, no SIGNAL or S2 claim. Shared helper does not mean LivingLoop inheritance; combined Journey 4 is omitted unless actual shared fixture state warrants it.

## Implementation and exact scope

Only one new test module and the generated architecture map changed. The test has no LivingLoop inheritance and imports only the existing db_util helper from the test suite. The authority recipe runs as an env-allowlisted child importing the DB-free local_tsa helper; the published verifier is addressed directly by its on-tree path, without importing its test module. The application and worker subprocesses run unchanged production modules.

The fresh migration fixture supplied the fictional tenant and operator, so no extra SQL fixture writes were needed. The test's only direct SQL read is the producer head, after both --once workers exited. The operator queue read is over real HTTP. Mind and both wires remain unconfigured. The CLI verifies one received event on one anchored card; that is deliberately not a resolved incident.

The scoped db_util._run wrapper narrows only the exact Docker run publish argument, adds --pull=never to make an absent local image fail instead of pulling, and passes a fresh environment with explicit local Unix Docker socket. The wrapper is restored immediately after start_db. Shutdown uses the same scoped wrapper only during stop_db. Each Docker argv, status and output is retained in commands.json. API, worker, generator and verifier environments explicitly carry PATH, PYTHONDONTWRITEBYTECODE, PYTHONUNBUFFERED and local DB/tenant/session settings; only the configured worker gets local TSA settings. No parent provider variables or proxy settings are inherited. HTTP uses trust_env=False.

Resources: database cleanup registered before start; child reap closure registered before Popen; sockets, HTTP client and log streams use unittest context cleanup; owned children terminate then wait at most ten seconds, then kill and wait at most ten seconds. Readiness reads exact healthy HTTP JSON and checks API liveness both before and after, with a monotonic bound. Parent holds the inherited loopback listening socket until readiness, then closes its copy. No release/rebind gap. The local TSA's private directory is separately removed by context cleanup, while the public CA, HTTP bodies, untouched export, and diagnostics remain.

## Run evidence and correction

Every run below used the assigned checkout and SPINE_TEST_WORKER=4639. The task boundary forbade remote operations; none were performed. Git's first ordinary branch creation was denied by filesystem sandbox, then the authorized local branch creation succeeded through automatic approval. There was no approval rejection.

The pre-code missing-authority leg is a CONFIGURATION CONTROL. It is an expected 404 inside an otherwise passing test. It is not a product sabotage, product regression red-first proof, SIGNAL, or S2. No separate product implementation was needed. The first whole-module failure was only a cleanup assertion expecting uppercase Docker text; the actual absence response was lowercase. The correction lowercases that diagnostic comparison. No product bytes changed.

### Run 1

```text
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4639 python3 -m packages.spine.tests.test_process_export > /private/tmp/process-export-4639-run1.log 2>&1
exit 1
process-export artifacts: /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-process-export-xvhv67gh
configuration control: worker without authority -> HTTP 404
GREEN: 1 anchored card(s); all 1 events covered and verified against your CA bundle(s) (head pinned and reached)
anchored: card 8cd9a99d-b84b-46f4-b1cd-a7d5382ddb48 at 2026-09-27T22:37:34Z (checkpoint e5e415aa-d98e-44be-bff0-b397da0d09e8)
F
======================================================================
FAIL: test_REAL_API_and_WORKER_end_in_the_published_CLIS_pinned_verdict (__main__.ProcessExport.test_REAL_API_and_WORKER_end_in_the_published_CLIS_pinned_verdict)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_process_export.py", line 94, in _stop_db
    self.assertIn("No such", gone.stderr.decode())
    ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'No such' not found in 'error: no such object: spine-intake-test-pg-4639\n'

----------------------------------------------------------------------
Ran 1 test in 18.192s

FAILED (failures=1)
```

### Run 2

```text
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4639 python3 -m packages.spine.tests.test_process_export > /private/tmp/process-export-4639-run2.log 2>&1
exit 0
process-export artifacts: /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-process-export-xskd_kvr
configuration control: worker without authority -> HTTP 404
GREEN: 1 anchored card(s); all 1 events covered and verified against your CA bundle(s) (head pinned and reached)
anchored: card 12dbace0-a7e5-47f6-a1b7-52d429c1b523 at 2026-09-27T22:38:24Z (checkpoint d5c2959b-9bc6-4fd6-8c8f-0abe7e6921ce)
.
----------------------------------------------------------------------
Ran 1 test in 16.958s

OK
```

## Artifacts and bytes provenance

Successful run artifact directory:
/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-process-export-xskd_kvr

proof.json is the exact response.content from the authenticated real HTTP GET, written once as bytes, asserted byte-equal to the response and passed directly to the published CLI. It was not parsed and rebuilt, repaired, or forged. The CA comes from the separately generated local fixture authority. The head comes from the independent SQL read, not from the served bundle.

```json
{
  "source": "GET /api/console/cards/12dbace0-a7e5-47f6-a1b7-52d429c1b523/export",
  "head": "1:070e3135d2076143b814cc4629e30bea061923ad1b84481d02e07250d2428608",
  "bytes": 4897,
  "sha256": "e0e73c64ac564ddcaa69c6282bf812419a20307982213cebccd29c40ecd11f73"
}
```

Each child command, readiness record and cleanup result follows; complete Docker setup/cleanup commands and outputs are in commands.json, including every migration invocation. The successful run's authority private directory was inspected after the run and was absent.

```json
[
  {
    "argv": [
      "docker",
      "inspect",
      "--format",
      "{{json .HostConfig.PortBindings}}",
      "spine-intake-test-pg-4639"
    ],
    "exit": 0,
    "stdout": "{\"5432/tcp\":[{\"HostIp\":\"127.0.0.1\",\"HostPort\":\"10140\"}]}\n",
    "stderr": ""
  },
  {
    "name": "api",
    "argv": [
      "/opt/homebrew/opt/python@3.14/bin/python3.14",
      "-m",
      "uvicorn",
      "packages.spine.api.app:app",
      "--fd",
      "3",
      "--no-access-log"
    ]
  },
  {
    "ready": 41726,
    "health": {
      "status": "up"
    },
    "address": "127.0.0.1:56017"
  },
  {
    "name": "unconfigured-worker",
    "argv": [
      "/opt/homebrew/opt/python@3.14/bin/python3.14",
      "-m",
      "packages.spine.worker",
      "--once"
    ]
  },
  {
    "name": "authority",
    "argv": [
      "/opt/homebrew/opt/python@3.14/bin/python3.14",
      "-c",
      "from packages.spine.tests.local_tsa import _generate_local_tsa; import sys; _generate_local_tsa(sys.argv[1])",
      "/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/process-tsa-nx6uam7k"
    ]
  },
  {
    "name": "configured-worker",
    "argv": [
      "/opt/homebrew/opt/python@3.14/bin/python3.14",
      "-m",
      "packages.spine.worker",
      "--once"
    ]
  },
  {
    "name": "verifier",
    "argv": [
      "/opt/homebrew/opt/python@3.14/bin/python3.14",
      "~/.codex/worktrees/platform-landing/Libration AI Platform/verifier/verify_libration_export.py",
      "/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-process-export-xskd_kvr/proof.json",
      "--ca",
      "/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-process-export-xskd_kvr/ca.crt",
      "--head",
      "1:070e3135d2076143b814cc4629e30bea061923ad1b84481d02e07250d2428608"
    ]
  },
  {
    "reaped": "verifier",
    "pid": 41739,
    "exit": 0
  },
  {
    "reaped": "configured-worker",
    "pid": 41732,
    "exit": 0
  },
  {
    "reaped": "authority",
    "pid": 41728,
    "exit": 0
  },
  {
    "reaped": "unconfigured-worker",
    "pid": 41727,
    "exit": 0
  },
  {
    "reaped": "api",
    "pid": 41726,
    "exit": -15
  },
  {
    "argv": [
      "docker",
      "inspect",
      "spine-intake-test-pg-4639"
    ],
    "exit": 1,
    "stdout": "[]\n",
    "stderr": "error: no such object: spine-intake-test-pg-4639\n"
  }
]
```

Successful run child cleanup: both workers, local authority generator and published CLI exited 0; API was terminated by its owned PID and reaped at -15. No kill fallback is recorded. Own database inspect returned 1, "error: no such object: spine-intake-test-pg-4639". The running database binding was inspected as HostIp 127.0.0.1, HostPort 10140. No other container was inspected or manipulated.

## Commits and deterministic checks

Base: ac26388c7d8173a6d0942dbbfb351a58ace913b3.
Branch: codex/process-export-witness.
Source commit: 357822db46466816869f3b781f76cf6499c13976.
Generated map companion: ef6fd900e23f647b45d5d182ed02e9327a1953e8.
Both commits have genuine Codex author and the requested contiguous landing/session/coauthor trailers. No amend, rebase, push, PR, merge or remote lookup.

```text
2	1	ARCHITECTURE_MAP.md
250	0	packages/spine/tests/test_process_export.py
```

After source commit, generated ARCHITECTURE_MAP.md with PYTHONDONTWRITEBYTECODE=1 python3 tools/archmap.py, exit 0, then committed only that generated file. Subsequent commands and complete outputs:

```text
PYTHONDONTWRITEBYTECODE=1 python3 tools/archmap.py --check
exit 0
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```

```text
PYTHONDONTWRITEBYTECODE=1 python3 evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head HEAD
exit 0
check_landing: base ac26388c7d81  head HEAD  2 commit(s)  2 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
  · ef6fd90 declares: unattended · rulings 89 99 100 · maker preparation; independent review
  · 357822d declares: unattended · rulings 89 99 100 · maker preparation; independent review
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 252 added line(s) in 2 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

git diff --check ac26388c7d8173a6d0942dbbfb351a58ace913b3 HEAD exited 0 with no output. Final git status --short had no output (clean).

## Compatibility and untested limits

The new test was run alone. Existing Journey 4 was not rerun: it shares db_util, but that helper is unchanged, the patch is lexical and restored, the database is freshly created and removed within this new TestCase, and no LivingLoop/Journey 4 class is inherited or imported. No shared long-lived fixture state crosses the tests. The source discovery mechanism automatically sweeps test*.py; the regenerated map includes the new module. No gate configuration changed.

Local interpreter: Python 3.14.3, Clang 17.0.0. Local OpenSSL: OpenSSL 3.6.3 9 Jun 2026 (Library: OpenSSL 3.6.3 9 Jun 2026). CI's Python 3.12 / Ubuntu OpenSSL 3.0.x were not run. Unix inherited-fd uvicorn and /var/run/docker.sock are deliberate local/Linux harness assumptions; Windows portability was not exercised. The database is the existing postgres superuser fixture; restricted application-role safety is NOT established.

No full oracle, broad suite, external integration, real model, SMS/mail send, full resolve or maintainer recovery journey, standing-worker/restart, production migration, deployment, security assessment, fault-injection campaign or proof-input/forgery probe was performed. No formal E* admission, SIGNAL, S2, or capability GREEN is claimed by this maker. The CLI's GREEN text is the actual narrow artifact verdict, not a ledger state.

## Proposed admission and ledger wording (not enacted)

Exact proposed E* name:
packages/spine/tests/test_process_export.py::ProcessExport::test_REAL_API_and_WORKER_end_in_the_published_CLIS_pinned_verdict

Proposed G-J4-b mechanism:
route:POST /api/reports; route:GET /api/console/health; route:GET /api/console/cards/{card_id}/export; packages.spine.worker::main

Proposed capability text: A process-level witness: loopback uvicorn and the worker run as real processes; a member submits one fictional report, an operator reads it and the durable worker mark over HTTP, and the untouched route export ends in the published CLI's verdict with an independently read producer head and local fixture CA pinned. The mind and wires remain unconfigured; no full resolve journey or external provider is claimed. The missing-authority 404 is a configuration control, not product SIGNAL.

State remains RED on main until landing. Local preparation is a candidate witness only. After independent door plus dated doctrine append, G-J4-b may be proposed GREEN on that narrow capability if the ledger's own evidence conditions are met; if admission or review is incomplete, use the ledger's honest AMBER preparation wording at its eventual landing. Maker did not edit the ledger, doctrine, existing promises or tests. Formal admission, independent review and landing remain owed to the parent.

## Clocks and cost

Exposed clock read during work: 2026-09-27 22:37:23 UTC. Exposed final clock: 2026-09-27 22:39:59 UTC (2026-09-28 04:09:59 IST). Test runner wall times are copied above: first run 18.192 seconds (cleanup harness failure), second run 16.958 seconds (OK). A complete task wall-clock start was not captured. Token usage and dollar cost are unavailable to this child, not zero. Requested model/reasoning: GPT-6 Astra high, as the brief states; no separate metering is exposed.

Explicit stop: maker preparation complete; no further action or remote step is armed by this child. Parent owns independent review, admission and any later landing.

## Parent portability reading and append-only correction — 2026-09-27 22:42:04 UTC

After the report above, parent identified that my added Docker --pull=never flag widened the narrowly agreed fixture change and would fail on a cold cache. Accepted: an ordinary dependency image pull is not a provider/model/person-data integration call. Removed only that insertion and its adjacent offline comment, preserving the helper's normal image-availability contract and loopback narrowing. This supersedes the earlier implementation paragraph's claim that the final witness adds --pull=never. No image was pulled during these local runs; their command record used the warm local image.

New correction commit: dbbe5a2910bf7052ad40ffe2287202649668c6ab. Final branch tip is this commit, after 357822db46466816869f3b781f76cf6499c13976 and ef6fd900e23f647b45d5d182ed02e9327a1953e8. No history rewrite. All three commits retain the requested attribution trailers. Final combined numstat:

```text
2  1  ARCHITECTURE_MAP.md
248  0  packages/spine/tests/test_process_export.py
```

Exact source and AST check (exit 0): read ef6fd900:packages/spine/tests/test_process_export.py with git show, assert its single exact two-line comment/insert span exists once, assert removing that span equals the final file byte-for-byte, then ast.parse(final). Output:

```text
AST valid; exact source delta is removal of offline comment and --pull=never insertion only
```

No repeat behavior run solely for removing the Docker extra flag on this warm image, per parent's explicit instruction. Thus the recorded behavior run is on source 357822db; final source differs only by permitting standard cold-cache image availability. Cold-cache behavior was not exercised. Full gate/CI still not run and review remains owed. Structural checks were repeated against final tip:

```text
PYTHONDONTWRITEBYTECODE=1 python3 tools/archmap.py --check
exit 0
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```

```text
PYTHONDONTWRITEBYTECODE=1 python3 evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head HEAD
exit 0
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

Final git diff --check base..HEAD exited 0 with no output; git status --short printed nothing. Final clock reading above supersedes the earlier final-clock label. Cost remains unavailable, not zero. Explicit stop: corrected local maker preparation complete; parent owns independent review, admission and landing.
