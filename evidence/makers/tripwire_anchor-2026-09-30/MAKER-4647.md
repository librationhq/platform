*Transformed at landing (door 4708's A4; PR-154 (2)): after copy-report.py made this copy, maker 4715's script copy_all.py prefixed 5 line(s) of the form `<64 hex digits>  <path>` (the digest-claim shape that evals/check_landing.py's check 4 reads as a claim about the landing's own tree) with `[sha256 line, transformed at landing]` followed by one space, and wrote this paragraph; nothing else differs from copy-report.py's output. The original is `exchange/session-prepared-2026-09-25/makers/tripwire-anchor-MAKER-4647.md` on the branch `claude/checkpoint-continuation-20260923` at commit `c7aad0fc922752e78d5b1639df7fa1e2fe44ebb9`, sha256 002df5f71f20f83def7f3c20554bcea109e9dc196d4825f145b1335fab736f87.*

*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# Maker4647 — ruled exact-leading tripwire implementation

2026-09-28. GPT-6 Astra high; no agents spawned. Source-scoped maker preparation, independent door pending. This report proposes a witness candidate; it does not admit evidence, promote a capability, declare source/product SAFE, or authorize a landing.

## Cut, authority and scope

Assigned managed checkout: `~/.codex/worktrees/tripwire-anchor/Libration AI Platform`. Initial status was clean and HEAD detached at `ac26388c7d8173a6d0942dbbfb351a58ace913b3`. Created only local branch `codex/tripwire-exact-anchor` from that HEAD. Final HEAD is `82dce495b6a2b238075d8cdc61611c46000b4da7`; final `git status --short` is empty. No other checkout was edited or used for execution.

Declared before editing: T2, safety-floor-adjacent source engineering. Basis: September2 ruling14, PR-29's narrow interpretation, and ordinary engineering under rulings89/99/100 as instructed in `scratchpad/briefs/tripwire-anchor-MAKER-4647.md`. Both commits explicitly say unattended maker preparation with independent door pending; neither claims a checker signed. Pins read in this checkout:

```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  ~/.codex/worktrees/tripwire-anchor/Libration AI Platform/1_Vision.md
```

The explicit ruling says “loosen the leading anchor for `_EXACT` as `_STEMS` already lacks a trailing one”. Only the `_EXACT` leading boundary was removed. Exact trailing boundary, `_STEMS`, all words, `_fold`, regex flags and every other safety rule remain unchanged. The behavior version is v1.6; existing stored versions were not edited. No schema, corpus JSON, taxonomy, web, sending, admission, ledger, canon or sealed file changed. `ARCHITECTURE_MAP.md` needed no regeneration.

## Commits and change manifest

1. `df20d00c81b126c867439400466d26052e532167` — `test: witness the ruled exact-leading tripwire at intake and deflection`. Committed before product changes; three new tests.
2. `82dce495b6a2b238075d8cdc61611c46000b4da7` — `fix: apply the ruled exact-word leading tripwire boundary`. Matcher/version change and dated historical-scope notes; preserves old measurements and pre-existing executable tests.

Actual range numstat, `git -C <checkout> diff --numstat ac26388 HEAD`:

```
3       0       packages/spine/intake/damper.py
11      2       packages/spine/intake/tripwire.py
70      0       packages/spine/tests/test_api.py
4       0       packages/spine/tests/test_damper.py
20      0       packages/spine/tests/test_intake.py
```

The two product line replacements are the version and EXACT builder. Damper.py adds comments only; test_damper.py adds docstring text only. Tripwire.py's existing numeric Unicode measurements and “fork not taken” history are retained, followed by a dated correction identifying the later ruling and prior-matcher scope. The seed's old two-boundary description is explicitly identified as pre-ruling by the new adjacent version note. No count was recomputed, subtracted, or silently relabeled as a current measurement.

The first test patch also removed a trailing empty line in test_api.py as an editing-tool side effect. The product commit restores it, leaving zero deletions in the final test_api.py range. This was whitespace, not an assertion. A working-tree diff check against the intermediate red commit reported that restored blank line as new-at-EOF; the required final baseline-to-HEAD diff check is clean, as is the final working tree. No history was amended or rewritten.

Final SHA256 for every changed source file:

```
[sha256 line, transformed at landing] 6343f1e52ebc8e9929973ddd06a50111f3615b2be0357fa5c11640433e38eac8  packages/spine/intake/tripwire.py
[sha256 line, transformed at landing] 27ccc8febd7da386d3a5915c40009f9c81243988927bc394c6cd2f7de51f9a7a  packages/spine/intake/damper.py
[sha256 line, transformed at landing] 93afabe5e22d5dc9687c9d70e8e694e507515e836f2dd1bded8b995eaa4c8a84  packages/spine/tests/test_intake.py
[sha256 line, transformed at landing] a7ddb7ffe9532c47364804be86041ae74b8660cd0a74f2bdfdf440af6a785d9e  packages/spine/tests/test_api.py
[sha256 line, transformed at landing] bae874a617ec57454c94454ba000c9fba996b238bdcd9eccf6848ff18235c83a  packages/spine/tests/test_damper.py
```

## What the witnesses establish

`packages/spine/tests/test_intake.py:167`, `test_ruled_exact_leading_anchor_preserves_other_boundaries`, requires the new xgas/9gas/_gas/agas hits with no other triggering term in the carrier. Literal gas and punctuation-prefixed gas stay positive. Gasket and gasoline stay negative, proving retention of the exact trailing boundary; xfire stays negative, proving the stems' leading boundary remains. Fire/weapons/fires remain positive, preserving open-tail stem recall.

`packages/spine/tests/test_api.py:146`, `test_exact_leading_hit_reaches_priority_then_confirmed_deflection`, submits xgas through the real `/api/reports` route and real migration-backed database. It requires admission, the emergency flag, `tripwire_lexicon` priority, engaged overlay, and a staged `report.received` payload carrying `{version: TRIPWIRE_VERSION, hit: true}`. It reads zero deflection seals before acknowledgement, calls `/deflection-rendered`, retries, and requires exactly one deflection seal and `contact_attempted` overlay afterward. Literal gas is a positive control. Gasket remains ordinary priority, no overlay or redirect, and a409 render acknowledgement with zero seals. The test never inserts the expected event itself.

`packages/spine/tests/test_api.py:197`, `test_exact_leading_hit_redirects_while_queued_without_a_card`, fills the existing structural admission window through real API submissions. Queued xgas must redirect immediately; queued fire remains a positive control and queued gasket a negative control. Both card_id and report_id are absent/null: the test does not invent a card or seal for an overflow-only response.

The production change inherits the existing content-key burst exemption for lexicon hits and leaves the structural cap in place. No throttle or priority logic was edited. The actual API fixture is model-free for these requests. TestClient proves a confirmed-render protocol, not that a browser visually rendered or a human saw guidance.

## Actual committed-red and final verification

Runtime measured locally: `/opt/homebrew/opt/python@3.14/bin/python3.14`, Python3.14.3, psycopg3.3.4. Every Python invocation used `PYTHONDONTWRITEBYTECODE=1`; all DB tests used only `SPINE_TEST_WORKER=4647` (container `spine-intake-test-pg-4647`, port10148). No installs were performed.

Captures and local resource wrapper live beside this report, in the absolute scratchpad directory `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/`:

* `tripwire-anchor-red-4647.log` — ran the three named tests at committed red `df20d00c`, before any product change. Actual tail: `Ran 3 tests in 32.704s` / `FAILED (failures=6)`, exit1. Four subtest failures were the new exact-leading fragments; the two API failures were `False != True` for xgas's emergency flag, admitted and queued. No fixture errors, skips, or control failures.
* `tripwire-anchor-focus-4647.log` — identical three tests after the product change: `Ran 3 tests in 32.305s` / `OK`, exit0.
* `tripwire-anchor-affected-4647.log` — all tests in `packages.spine.tests.test_intake`, `test_damper`, `test_api`, and `test_corpus`: `Ran 150 tests in 95.275s` / `OK`, exit0, no skipped summary. This includes `test_the_TRIPWIRE_verdict_each_case_DECLARES_is_the_REAL_one`, which passed without changing any existing corpus expectation. The module's local structural/scripted and cost-estimation fixtures are not live model firing or spending.
* `tripwire-anchor-ast-4647.log` — structural preservation check, actual output reproduced below.
* `tripwire-anchor-archmap-4647.log` — `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit0.
* `tripwire-anchor-landing-4647.log` — all five checks clean over the two commits and five paths, exit0.

The database/API commands used the cleanup wrapper `tripwire-anchor-tests-4647.py`, followed by ordinary dotted unittest names. The red and focus commands used the three full test names above; the affected run used the four whole module names. The wrapper invokes the existing `unittest` loader/runner and existing fixture start/stop behavior. It registers an atexit cleanup **before acquisition**, records volume names from Docker inspection immediately after each real fixture start (also on a failed start), and checks remaining resources on exit. It does not change test selection, test logic, DB migration behavior, route behavior, or expected events. This is resource accounting, not a fault-injection or security harness.

Actual structural proof, comparing the final tree with `ac26388` via AST and discarding docstrings only:

```
EXECUTABLE_AST_IDENTICAL: packages/spine/intake/damper.py
EXECUTABLE_AST_IDENTICAL: packages/spine/tests/test_damper.py
ALL_PREEXISTING_EXECUTABLE_TEST_AST_PRESERVED: packages/spine/tests/test_intake.py additions: 1
ALL_PREEXISTING_EXECUTABLE_TEST_AST_PRESERVED: packages/spine/tests/test_api.py additions: 2
PRODUCT_AST_ONLY_EXACT_LEADING_REMOVAL_AND_VERSION_INCREMENT
```

The preservation script removes only the three explicitly named new methods from the final test AST before comparison. Every previous executable assertion and statement remains identical. The product AST comparison applies exactly the authorized version and exact-leading replacements to the baseline text, then compares the whole AST. Script: `tripwire-anchor-ast-4647.py` beside its capture.

Commands for non-DB checks:

```
PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 <checkout>/tools/archmap.py --check
PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 <checkout>/evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head 82dce495
  (check_landing's working directory was the assigned checkout)
git -C <checkout> diff --check ac26388 HEAD
git -C <checkout> status --short
```

Actual five-check output:

```
check_landing: base ac26388c7d81  head 82dce495  2 commit(s)  5 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
  · 82dce49 declares: unattended · rulings 89/99/100, September 2 ruling 14 and PR-29; maker
  · df20d00 declares: unattended · rulings 89/99/100, September 2 ruling 14 and PR-29; maker
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 108 added line(s) in 5 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

The test runtime printed an existing Starlette/httpx deprecation warning. No dependency was changed to address it. Initial sandbox attempts to write the branch and read the Docker socket were denied by filesystem permissions; the authorized scoped retries using normal escalation succeeded. There was no automatic approval-review rejection. A preliminary source lookup guessed two nonexistent paths (`conftest.py`, root Makefile); it failed read-only and was replaced with the actual db_util and checker sources. None of these operational events changed the product scope or relaxed a guard.

## Resource closure and remaining limits

Every run's captured `RESOURCE_CLOSURE` reports `container_absent: true` and `remaining_owned_volumes: []`. Red acquired2 unique volumes, focus2, affected5. After all runs, a separate read-only Docker check found no worker4647 container and intersected the9 recorded volume names with current Docker volume names:

```
FINAL_OWNED_RESOURCE_CHECK: {"container": "spine-intake-test-pg-4647", "owned_volume_count": 9, "remaining_owned_volumes": []}
```

No oracle worker1–6, maker4648 resource, prior fixture cut, or unrelated container was touched. The owned wrappers and captures remain deliberately as scratchpad evidence; there is no running test process or DB resource to hand over. Source tree is clean.

Candidate for independent verification: the specific G-A14-e exact-leading implementation mismatch has a committed failing witness, minimal behavior cure and passing real-boundary tests at the cited two commits. Parent owns admission, any ledger change, the independent door, and coordinated full-oracle scheduling.

Unverified/unchanged: no full oracle ran; no second-interpreter or new Unicode sweep; no browser/render/accessibility claim; no real send, model call, paid service or model-corpus firing; no hidden-eval or held verifier work. G-A14-c's per-lane false-redirect ceiling remains unmeasured, G-A14-b's language/qualification work remains held, G-A14-d's taxonomy/stems remain separate. Greater false-positive exposure is the explicit ruling, not a waiver of the ceiling. These ordinary controls do not estimate that rate or qualify all AC14 legs. The human-reading-every-hit policy is not operationally proven here. No broad AC14 completion or safety assurance follows from this maker result.

Explicit stop after handback. Independent door remains owed; no landing or push performed.
